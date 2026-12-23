from common import read_rgb,save


def build(home):
    import torch
    torch.set_num_threads(4)
    from ultralytics import YOLO
    return YOLO(str(home/'weights/best.pt'), task='detect')


def detect(model,image):
    p=model.predict(image,device='cpu',conf=.25,imgsz=640,verbose=False,save=False)[0]
    boxes=[dict(xyxy_px=b.xyxy[0].tolist(),label=p.names[int(b.cls.item())],
                class_id=int(b.cls.item()),score=float(b.conf.item())) for b in p.boxes]
    return dict(shape_yx=list(p.orig_shape),boxes=boxes,conf_threshold=.25)


def predict(op,jobs,here,out,deadline):
    data=detect(build(here),read_rgb(jobs['image']))
    save(out,data)
    return dict(count=len(data['boxes']),shape_yx=data['shape_yx'])
