"""BiometryNet UCL inference. The image alone determines the crop."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace
import math
import numpy as np
import torch
import yaml
from yacs.config import CfgNode
from common import read_rgb, save


def build(home):
    torch.set_num_threads(4)
    from vendor import hrnet
    config = yaml.safe_load((home/'vendor/model.yaml').read_bytes())['MODEL']
    config['INIT_WEIGHTS'] = False
    net = hrnet.HighResolutionNet(SimpleNamespace(MODEL=CfgNode(config)))
    safe = [np.dtype, np.ndarray, np.dtypes.Float32DType, np.dtypes.Float64DType,
            (np._core.multiarray.scalar, 'numpy.core.multiarray.scalar'),
            (np._core.multiarray._reconstruct, 'numpy.core.multiarray._reconstruct')]
    with torch.serialization.safe_globals(safe):
        payload = torch.load(home/'weights/final_state.pth', map_location='cpu', weights_only=True)
    state = {k.removeprefix('module.'): t for k,t in payload['state_dict'].items()}
    net.load_state_dict(state, strict=True)
    return net.eval()


@torch.inference_mode()
def measure(net, image, metric, spacing=None, crop_spec=None):
    from vendor.utils.transforms import crop
    from vendor.core.evaluation import decode_preds
    w, h = image.size
    cx, cy, side = crop_spec or (w/2, h/2, w*200/256)
    center = torch.tensor([cx,cy], dtype=torch.float32)
    arr = crop(np.asarray(image, dtype=np.float32), center, side/200, [256,256], rot=0)
    arr = (arr/255. - np.array([.485,.456,.406],np.float32))/np.array([.229,.224,.225],np.float32)
    heat = net(torch.from_numpy(arr.transpose(2,0,1).copy())[None])
    peaks = heat.amax(dim=(2,3))[0]
    if heat.shape != (1,2,64,64) or not torch.isfinite(heat).all() or (peaks <= 0).any():
        raise ValueError('No valid pair of heatmap peaks')
    pts = decode_preds(heat, center[None], torch.tensor([side/200]), [64,64])[0].numpy() - 1
    if np.any(pts < 0) or np.any(pts >= [w,h]) or np.array_equal(*pts):
        raise ValueError('Out-of-frame or coincident landmarks')
    delta = pts[1]-pts[0]
    return dict(metric=metric, shape_yx=[h,w], crop_cx_cy_side_px=[cx,cy,side],
                points_xy_px=pts.tolist(), peaks=peaks.tolist(), distance_px=float(np.linalg.norm(delta)),
                spacing_yx_mm=spacing, distance_mm=None if spacing is None else float(np.linalg.norm(delta*spacing[::-1])))


def predict(op, jobs, here, out, deadline):
    job = jobs['image']
    data = measure(build(here), read_rgb(job), op.split('_')[-1].upper(), job['geometry'].get('spacing_mm'))
    save(out, data)
    return data
