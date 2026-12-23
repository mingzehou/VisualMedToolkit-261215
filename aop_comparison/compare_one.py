"""Run one fixed AoP-SAM checkpoint on an image. This helper never downloads resources."""
import argparse, hashlib, json, sys
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from PIL import Image
import torch
base=Path(__file__).resolve().parent
home=base.parent/'tools/cv.aopsam.aop_seg'
args=argparse.ArgumentParser(description=__doc__)
args.add_argument('variant',choices=['b','l','h'])
args.add_argument('--image',type=Path,default=home/'inputs/image.png')
args.add_argument('--device',choices=['cpu','cuda'],default='cpu')
args.add_argument('--out',type=Path)
q=args.parse_args()
key=q.variant
info=json.loads((base/'models.json').read_bytes())[key]
for rel,sha in info['files'].items():
    p=base/rel
    if not p.is_file():
        raise FileNotFoundError('Prepare resource using README.md: '+rel)
    with p.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=sha:
            raise ValueError('Unexpected file digest: '+rel)
sys.path.insert(0,str(base/info['code']))
from models.segment_anything_aopsam.build_aopsam import build_aopsam
torch.set_num_threads(4)
size=info['side']
with torch.inference_mode():
    net=build_aopsam(SimpleNamespace(encoder_input_size=size))
    state=torch.load(base/info['weights'],weights_only=True,map_location='cpu')
    state=state.get('state_dict',state)
    net.load_state_dict({k.removeprefix('module.'):v for k,v in state.items()},strict=True)
    del state
    net=net.eval().to(q.device)
    with Image.open(q.image) as f:
        if f.format not in ('JPEG','PNG') or f.mode not in ('L','RGB') or getattr(f,'n_frames',1)!=1:
            raise ValueError('Single-frame gray or RGB JPEG/PNG required')
        original=f.size
        x=np.asarray(f.convert('RGB').resize((size,size),Image.Resampling.BILINEAR),dtype=np.float32)
    x=(x-x.mean())/max(1e-6,x.std())
    xx=torch.from_numpy(np.ascontiguousarray(x.transpose(2,0,1)))[None].to(q.device)
    logits=net(xx)['masks'].cpu()
    if logits.shape[1]!=3 or not torch.isfinite(logits).all():raise ValueError('Invalid logits')
    mask=Image.fromarray(logits.argmax(1)[0].numpy().astype('uint8')).resize(original,Image.Resampling.NEAREST)
    dest=q.out or base/'outputs'/('vit_'+key+'.png')
    if dest.resolve()==q.image.resolve() or dest.suffix.lower()!='.png':raise ValueError('Use a separate PNG output file')
    dest.parent.mkdir(exist_ok=True,parents=True)
    mask.save(dest)
    print(json.dumps(dict(variant=key,shape=list(original[::-1]),labels=np.bincount(np.array(mask).ravel(),minlength=3).tolist())))

