import numpy as np
import onnxruntime as ort
from PIL import Image
from common import read_rgb, save


def build(home):
    opt=ort.SessionOptions()
    opt.intra_op_num_threads=4
    session=ort.InferenceSession(str(home/'weights/laborview_mobilevit.onnx'), opt, providers=['CPUExecutionProvider'])
    if [x.name for x in session.get_outputs()] != ['seg_probs','plane_pred']:
        raise ValueError('Unexpected LaborView graph')
    return session


def segment(session, image):
    arr=np.asarray(image.resize((256,256), Image.Resampling.BICUBIC), dtype=np.float32)/255.
    x=((arr-[.485,.456,.406])/[.229,.224,.225]).astype(np.float32).transpose(2,0,1)[None]
    probs, code=session.run(None, {'pixel_values':x})
    if probs.shape != (1,3,256,256) or not np.isfinite(probs).all() or not np.allclose(probs.sum(1),1,atol=1e-4):
        raise ValueError('Invalid segmentation probabilities')
    mask=Image.fromarray(probs[0].argmax(0).astype('uint8')).resize(image.size,Image.Resampling.NEAREST)
    return mask,int(code.item())


def predict(op,jobs,here,out,deadline):
    mask,code=segment(build(here),read_rgb(jobs['image']))

    if not 0 <= code < 2:
        raise ValueError('Unknown plane')
    meta=dict(plane_id=code,clinical_label=None)
    if op=='labor_plane':
        save(out,meta)
    else:
        mask.save(out)
        meta.update(counts=np.bincount(np.asarray(mask).ravel(),minlength=3).tolist())
    return meta

