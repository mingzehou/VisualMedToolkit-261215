"""From the toolkit directory: python -B verify.py [asset_id ...]. Writes fresh evidence to checks/."""
from pathlib import Path
import collections
import hashlib
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import time
from types import SimpleNamespace as NS
import jsonschema
import psutil
import numpy as np
from PIL import Image
import SimpleITK as sitk

root = Path(__file__).resolve().parent
out = root/'checks'
out.mkdir(exist_ok=True)
def read(p):return json.loads(p.read_bytes())
def write(p,data):p.write_text(json.dumps(data,ensure_ascii=False,allow_nan=False,indent=2),encoding='utf8')
def check(cond, msg):
    if not cond:raise ValueError(msg)
def content(p,op,g):
    shape=g['shape']
    if p.name=='image.nii.gz':
        if str(p).isascii():
            im=sitk.ReadImage(str(p))
        else:
            with tempfile.NamedTemporaryFile(dir='.',suffix='.nii.gz',delete=False) as tmp:
                tmp_path=Path(tmp.name)
            try:
                shutil.copyfile(p,tmp_path)
                im=sitk.ReadImage(tmp_path.name)
            finally:
                tmp_path.unlink(missing_ok=True)
        ar=sitk.GetArrayViewFromImage(im)
        sp=g['spacing_mm']
        wanted=[round((n-1)*s)+1 for n,s in zip(shape,sp)] if op=='bspline' else shape
        check(list(ar.shape)==wanted and np.isfinite(ar).all() and ar.std()>0,'bad MRI')
        check(np.allclose(im.GetOrigin(),g['origin_lps_mm']) and np.allclose(im.GetDirection(),g['direction_lps']),'affine')
        check(np.allclose(im.GetSpacing()[::-1],[1]*3 if op=='bspline' else sp),'spacing')
        return dict(shape=wanted,mean=float(ar.mean()),std=float(ar.std()))
    if p.name=='mask.png':
        a=np.asarray(Image.open(p))
        check(list(a.shape)==shape and a.dtype==np.uint8 and np.isin(a,[0,1,2]).all(),'labels')
        return dict(histogram=np.bincount(a.ravel(),minlength=3).tolist())
    d=read(p)
    if p.name=='boxes.json':
        h,w=shape
        for b in d['boxes']:
            x,y,X,Y=b['xyxy_px']
            check(0<=x<X<=w and 0<=y<Y<=h and .25<=b['score']<=1 and b['label'],'box')
        check(d['shape_yx']==shape,'box grid')
        return dict(count=len(d['boxes']),classes=[b['label'] for b in d['boxes']])
    if p.name=='landmarks.json':
        a=np.array(d['points_xy_px'])
        check(a.shape==(2,2) and (a>=0).all() and (a<shape[::-1]).all(),'landmarks')
        length=np.linalg.norm(a[0]-a[1])
        check(length>0 and np.isclose(d['distance_px'],length) and np.isclose(d['distance_mm'],np.linalg.norm((a[0]-a[1])*g['spacing_mm'][::-1])),'distance')
        return dict(metric=d['metric'],distance_mm=d['distance_mm'])
    if p.name=='plane.json':
        check(d['plane_id'] in (0,1) and d['clinical_label'] is None,'unverified plane label')
        return d
    if p.name=='points.json':
        a=d['points']
        check(len(a)>=50 and {'AC','PC','RP','LE','RE','VN4'}<=set(a),'constellation')
        for point in a.values():
            lps=np.array(g['origin_lps_mm'])+np.array(g['direction_lps']).reshape(3,3)@(np.array(point['index_zyx'])*g['spacing_mm'])[::-1]
            check(np.allclose(lps,point['lps_mm'],atol=1e-4) and np.allclose(lps*[-1,-1,1],point['ras_mm'],atol=1e-4),'RAS/LPS')
        return dict(count=len(a),outside=[k for k,v in a.items() if not v['inside']],ac_pc_mm=d['ac_pc_mm'])
    raise ValueError('unknown artifact')
def invoke(folder,smoke):
    cmd=[sys.executable,'-B','scripts/check_cv_standalone.py','tools/'+folder.name]+(['--smoke'] if smoke else [])
    t=time.perf_counter()
    p=subprocess.Popen(cmd,cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    peak=0
    while p.poll() is None:
        try:
            proc=psutil.Process(p.pid)
            peak=max(peak,sum(q.memory_info().rss for q in [proc]+proc.children(recursive=True)))
        except psutil.Error:pass
        time.sleep(.025)
    stdout,stderr=p.communicate()
    if p.returncode:raise ValueError(stderr.decode('utf8','replace')[-1200:])
    raw=stdout.decode('utf8').strip()
    r=json.loads(raw)
    check(r['basic_check']=='ok' and r['executed']==smoke and r['asset_id']==folder.name,'checker result')
    return dict(command='python '+' '.join(cmd[2:]),stdout=raw,seconds=round(time.perf_counter()-t,4),tree_rss_mib=round(peak/2**20,2))
def verify(folder):
    spec=read(folder/'tool.json');case=read(folder/'case.json')
    for k,d in [('case',case),('tool',spec)]:jsonschema.validate(d,read(root/'schemas'/(k+'.schema.json')))
    check(any(a in case['question'] for a in spec['aliases']),'alias')
    a=invoke(folder,False);b=invoke(folder,True)
    target=read(folder/'expected.json')['value']
    g=case['media'][0]['geometry']
    result=content(folder/target,spec['entrypoint'],g)
    loader=importlib.util.spec_from_file_location('offline',folder/'backend.py')
    mod=importlib.util.module_from_spec(loader);loader.loader.exec_module(mod)
    with tempfile.TemporaryDirectory() as tmp:
        paths={};m=[]
        for item,slot in zip(case['media'],spec['inputs']):
            rel='unseen_'+Path(item['uri']).name
            shutil.copyfile(folder/item['uri'],Path(tmp)/rel)
            m.append(NS(**{**item,'uri':rel}));paths[slot['name']]=rel
        engine=mod.Backend(NS(media=m),Path(tmp));tool=NS(**spec)
        def fails(args,budget,typ):
            try:engine(tool,args,budget)
            except typ:return
            raise ValueError('Expected rejection: '+str(args))
        fails(paths,0,TimeoutError);fails({**paths,'image':'unknown.png'},20,ValueError)
        prev=m[0].uri
        m[0].uri='../outside.png'
        fails({**paths,'image':m[0].uri},20,ValueError)
        m[0].uri=prev
        m.append(m[0]);fails(paths,20,ValueError);m.pop()
        if tool.entrypoint=='n4':fails({'image':prev},20,ValueError)
        value,audit,used=engine(tool,paths,tool.timeout_seconds)
        check(used==paths and value==target and audit['uri']==target,'contract')
        check(content(Path(tmp)/value,tool.entrypoint,g)==result,'relocated output mismatch')
        if tool.entrypoint.startswith('ucl_'):
            del m[0].geometry['spacing_mm']
            engine(tool,paths,tool.timeout_seconds)
            check(read(Path(tmp)/target)['distance_mm'] is None,'scale required for mm')
    data=dict(asset_id=folder.name,schema='tool+case ok',basic=a,smoke=b,output=result,relocated_audit=audit,
              invalid_inputs='timeout, undeclared, traversal, duplicate rejected')
    write(out/(folder.name+'.json'),data)
    print(folder.name,b['seconds'],b['tree_rss_mib'],flush=True)
if __name__=='__main__':
    ids=set(sys.argv[1:])
    all_dirs=sorted((root/'tools').glob('cv.*'))
    check(ids<={d.name for d in all_dirs},'unknown asset')
    for field in ('asset_id','metric','aliases'):
        names=[]
        for folder in all_dirs:
            v=read(folder/'tool.json')[field];names.extend(v if isinstance(v,list) else [v])
        check(len(names)==len(set(s.casefold() for s in names)),field+' collision')
    errors={}
    for f in all_dirs:
        if ids and f.name not in ids:continue
        try:verify(f)
        except Exception as e:errors[f.name]=str(e);print(f.name,'FAILED',str(e)[-350:],flush=True)
    if errors:write(out/'failures.json',errors);sys.exit(1)
