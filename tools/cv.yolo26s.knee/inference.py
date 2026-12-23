"""Offline detection for a specific radiograph model."""
import ast
import numpy as np
import cv2
import onnxruntime as ort
from common import read_rgb,save


def build(home):
    opts=ort.SessionOptions()
    opts.intra_op_num_threads=4
    model=ort.InferenceSession(str(home/'weights/best.onnx'),opts,providers=['CPUExecutionProvider'])
    classes=ast.literal_eval(model.get_modelmeta().custom_metadata_map['names'])
    return model,classes


def detect(net,image):
    model,classes=net
    w,h=image.size
    ratio=640/max(w,h)
    nw,nh=round(w*ratio),round(h*ratio)
    left,top=(640-nw)//2,(640-nh)//2
    canvas=np.full((640,640,3),114,dtype=np.uint8)
    canvas[top:top+nh,left:left+nw]=cv2.resize(np.asarray(image),(nw,nh),interpolation=cv2.INTER_LINEAR)
    x=canvas.transpose(2,0,1)[None].astype('float32')/255.
    raw=model.run(None,{'images':x})[0]
    if raw.shape!=(1,4+len(classes),8400) or not np.isfinite(raw).all():
        raise ValueError('Invalid raw prediction tensor')
    arr=raw[0].T
    scores=arr[:,4:].max(1)
    ids=arr[:,4:].argmax(1)
    selected=np.where(scores>=.25)[0]
    b=arr[selected,:4].copy()
    b[:,:2]-=b[:,2:]/2
    kept=cv2.dnn.NMSBoxesBatched(b.tolist(),scores[selected].tolist(),ids[selected].tolist(),.25,.7) if len(b) else []
    boxes=[]
    for i in np.array(kept).ravel()[:300]:
        idx=selected[i]
        x0,y0,bw,bh=b[i]
        corners=((np.array([x0,y0,x0+bw,y0+bh])-[left,top,left,top])/ratio).clip(0,[w,h,w,h])
        if (corners[2:]>corners[:2]).all():
            c=int(ids[idx])
            boxes.append(dict(xyxy_px=corners.tolist(),class_id=c,label=classes[c],score=float(scores[idx])))
    return dict(shape_yx=[h,w],boxes=boxes,conf_threshold=.25,nms_iou=.7)


def predict(op,jobs,here,out,deadline):
    result=detect(build(here),read_rgb(jobs['image']))
    save(out,result)
    return dict(count=len(result['boxes']),shape_yx=result['shape_yx'])
