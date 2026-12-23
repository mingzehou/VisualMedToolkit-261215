from common import read_rgb,save
import numpy as np

def build(home):
    import torch
    from ultralytics import YOLO
    torch.set_num_threads(4)
    model=YOLO(str(home/'weights/best.pt'),task='detect')
    if model.names != {0:'whole_heart',1:'left_ventricle'}:
        raise ValueError('Unexpected label set')
    return model

def detect(model,gray):
    x=np.asarray(gray,dtype=np.float32)
    if x.ndim!=2 or not np.isfinite(x).all() or x.max()<=x.min():
        raise ValueError('Expected one nonconstant, finite MR slice')
    u=((x-x.min())/(x.max()-x.min()+1e-8)*255).astype(np.uint8)
    pred=model.predict(source=[np.repeat(u[:,:,None],3,axis=2)],device='cpu',imgsz=640,conf=.5,iou=.45,max_det=300,save=False,verbose=False)[0]
    boxes=[]
    for idx in (0,1):
        choices=[q for q in pred.boxes if int(q.cls.item())==idx]
        if not choices:continue
        q=max(choices,key=lambda b:b.conf.item())
        boxes.append(dict(xyxy_px=q.xyxy[0].tolist(),class_id=idx,label=model.names[idx],score=q.conf.item()))
    return dict(shape_yx=list(x.shape),boxes=boxes,conf_threshold=.5,one_per_class=True)

def predict(op,jobs,here,out,deadline):
    frame=np.asarray(read_rgb(jobs['image']))
    if not np.array_equal(frame[:,:,0],frame[:,:,1]) or not np.array_equal(frame[:,:,1],frame[:,:,2]):
        raise ValueError('Expected grayscale cardiac MR')
    data=detect(build(here),frame[:,:,0])
    save(out,data)
    return dict(count=len(data['boxes']),shape_yx=data['shape_yx'],labels=[b['label'] for b in data['boxes']])
