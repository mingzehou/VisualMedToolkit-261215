import sys
from types import SimpleNamespace
import numpy as np
import torch
from PIL import Image
from common import read_rgb


def build(home):
    sys.path.insert(0, str((home/'vendor').resolve()))
    from models.segment_anything_aopsam.build_aopsam import build_aopsam_vit_b
    torch.set_num_threads(4)
    model=build_aopsam_vit_b(SimpleNamespace(encoder_input_size=256))
    data=torch.load(home/'weights/aopsam_vit_b.pth', map_location='cpu', weights_only=True)
    if 'state_dict' in data:
        data=data['state_dict']
    state={k.removeprefix('module.'):v for k,v in data.items()}
    model.load_state_dict(state,strict=True)
    return model.eval()


@torch.inference_mode()
def segment(net,image,mode='std'):
    x=np.asarray(image.resize((256,256),Image.Resampling.BILINEAR),dtype=np.float32)
    if mode=='unit':
        x=x/255.
    elif mode=='std':
        x=(x-x.mean())/max(1e-6,x.std())
    elif mode=='imagenet':
        x=(x/255.-[.485,.456,.406])/[.229,.224,.225]
    elif mode=='symmetric':
        x=x/127.5-1.
    elif mode!='raw':
        raise ValueError('Unknown intensity mode')
    tensor=torch.from_numpy(np.ascontiguousarray(x.transpose(2,0,1),dtype=np.float32))[None]
    scores=net(tensor.to(next(net.parameters()).device))['masks'].cpu()
    if tuple(scores.shape)!=(1,3,256,256) or not torch.isfinite(scores).all():
        raise ValueError('Invalid segmentation logits')
    return Image.fromarray(scores.argmax(1)[0].numpy().astype('uint8')).resize(image.size, Image.Resampling.NEAREST)


def predict(op,jobs,here,out,deadline):
    mask=segment(build(here),read_rgb(jobs['image']))
    mask.save(out)
    return dict(counts=np.bincount(np.asarray(mask).ravel(),minlength=3).tolist())

