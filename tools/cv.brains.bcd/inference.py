import csv
import os
from pathlib import Path
import subprocess
import time
import numpy as np
import SimpleITK as sitk
from common import volume, save


def parse(fcsv,img):
    lines=Path(fcsv).read_text(encoding='utf-8-sig').splitlines()
    if not any(s.strip() in ('# CoordinateSystem = 0','# CoordinateSystem = RAS') for s in lines):
        raise ValueError('Expected Slicer RAS fiducials')
    pts={}
    for row in csv.reader(x for x in lines if x.strip() and not x.startswith('#')):
        label=row[11]
        ras=np.array(row[1:4],float)
        lps=ras*[-1,-1,1]
        xyz=img.TransformPhysicalPointToContinuousIndex(lps.tolist())
        if not label or label in pts or not np.isfinite(xyz).all():
            raise ValueError('Invalid point: '+label)
        pts[label]=dict(ras_mm=ras.tolist(),lps_mm=lps.tolist(),index_zyx=list(xyz[::-1]),
                        inside=bool(np.all(np.array(xyz)>=-.5) and np.all(np.array(xyz)<np.array(img.GetSize())-.5)))
    if not all(k in pts and pts[k]['inside'] for k in ('AC','PC','LE','RE','RP','VN4')):
        raise ValueError('Incomplete or invalid constellation')
    return pts


def predict(op,jobs,here,out,deadline):
    img=volume(jobs['image'])
    if min(np.array(img.GetSize())*img.GetSpacing())<120 or max(img.GetSpacing())>3:
        raise ValueError('Use a full-head T1 with adequate spatial coverage')
    # Use ASCII names in the detector work directory. Preserve physical geometry.
    sitk.WriteImage(img,'input.nii.gz')
    import shutil
    for k in ('T1_50Lmks.mdl','LLSModel_50Lmks.h5'):
        shutil.copyfile(here/'weights'/k,k)
    args=[str(here/'bin/BCD.exe'),'input.nii.gz','T1_50Lmks.mdl','LLSModel_50Lmks.h5','detected.fcsv']
    try:
        result=subprocess.run(args,capture_output=True,timeout=max(.001,deadline-time.monotonic()-1.5))
    except subprocess.TimeoutExpired as exc:
        raise TimeoutError('BCD timeout') from exc
    if result.returncode or not Path('detected.fcsv').is_file():
        raise ValueError('BCD failed: '+(result.stdout+result.stderr).decode('utf8','replace')[-400:])
    pts=parse('detected.fcsv',img)
    length=float(np.linalg.norm(np.subtract(pts['AC']['lps_mm'],pts['PC']['lps_mm'])))
    if length<=0:
        raise ValueError('Coincident landmarks')
    save(out,dict(points=pts,shape_zyx=img.GetSize()[::-1],spacing_zyx_mm=img.GetSpacing()[::-1],
                  origin_lps_mm=img.GetOrigin(),direction_lps=img.GetDirection(),ac_pc_mm=length))
    return dict(count=len(pts),outside=[k for k,p in pts.items() if not p['inside']],ac_pc_mm=length)
