# 全景牙片四类检测框

`cv.yolo26s.dental@1.0.0`　DRAFT · PENDING_REVIEW　研究验证

## 调研卡

以最长边缩放到 640，居中补 114 灰边，RGB/255、NCHW。读 xywh 及每类分数，以 0.25 过滤，按类 NMS IoU=0.70，去补边并除缩放比，最多 300 框。

- **来源**　[固定上游](https://huggingface.co/kenantabak/yolo26s-dental-xray-pathology-detection-tr)　`ee12fa52d8b4600845df765eca0af6a19b348374`。固定 Hugging Face 发布快照。作者标为 YOLO26s。ONNX 也声明 YOLO26s，导出器元数据却标 8.3.0。另核对同仓库原生 best.pt，589 项状态中仅 510 项与标准 26s 对应，reg_max=16，缺少一对一分支。本工具使用该仓库发布的 ONNX 文件推理。 本地核对日期为 2026-12-17。以下结论限固定修订，不推断后续维护或临床表现。
- **证据**　[固定模型卡](https://huggingface.co/kenantabak/yolo26s-dental-xray-pathology-detection-tr/blob/ee12fa52d8b4600845df765eca0af6a19b348374/README.md)；[上游框架](https://github.com/ultralytics/ultralytics/tree/v8.4.226)
- **代码**　适配器独立使用 ONNX Runtime（MIT）和 OpenCV（Apache-2.0）。保留上游 Ultralytics 许可。
- **权重**　公开下载，卡片为 CC BY 4.0，ONNX 元数据另载 AGPL-3.0。作者 kenantabak。许可关系待核实，不据此允许转发。 [逐文件下载与摘要](WEIGHTS.md)
- **样例与授权**　[DAnglili / dental-panoramic-xray-yolo](https://huggingface.co/datasets/DAnglili/dental-panoramic-xray-yolo/tree/cd9fb93007ff8dc3b6827cb2d4fd4f0665fafb89)，验证集 val_0.png，原图改名。镜像 CC BY-NC 4.0，标注来自 DENTEX，仅供非商业研究。
- **输入**　单帧 8 位灰度或 RGB 的 PNG / JPEG，解码为 H×W×3，geometry.shape 仅填 [H,W]。已校正旋转，无 EXIF 转向、透明层、动画或 DICOM 强度转换。像素坐标原点在左上，x 向右、y 向下，数组按 [y,x] 访问。 全景牙片。标签 0 龋、1 充填、2 阻生牙、3 种植体。 当前槽 XR / image_2d，view 为 `dental_panoramic`，示例空间形状 [1504, 2872]。不按期相筛选。
- **输出**　boxes.json 记录原图 shape_yx 和 boxes。xyxy_px=[左,上,右,下] 为原图边界坐标，class_id 和 label 对应模型类别，score∈[0,1] 未校准。没有检测框时返回空数组，不表示疾病阴性。 主结果是病例目录下的 `outputs/boxes.json`，契约单位 1 仅指路径。
- **前提与限制**　单一解剖任务，不做自动路由。先选择适配部位和视图，无需真值框或标定。仅供研究复核。
- **公开证据**　作者验证 mAP50 79.80%，mAP50–95 51.15%。
- **本地结果**　外部 46 张仅对齐龋和阻生牙，分别一对一匹配 4/133、1/40（IoU≥0.5）。数据域和标签不同，当前不建议默认路由。

## 安装和离线运行

Windows 11 x64、CPython 3.11.9、i7-14700F、32 GiB。适配器用 CPU，无须 CUDA。直接依赖固定为 numpy==2.4.6, Pillow==12.2.0, opencv-python==4.13.0.92, onnxruntime==1.26.0。安装依赖后推理全程离线。以包含 tools 和 scripts 的目录为工作目录。单独取用时保留本工具文件树，验收另取原版 scripts 目录。

```powershell
python -m pip install -r tools/cv.yolo26s.dental/requirements.txt
python scripts/check_cv_standalone.py tools/cv.yolo26s.dental
python scripts/check_cv_standalone.py tools/cv.yolo26s.dental --smoke
```

换病例时按 case.json 填写真实媒体信息，文件相对新病例目录。安装 jsonschema 后可用 `python run_case.py cv.yolo26s.dental 路径/case.json`。同一目录里的同名产物在成功后被替换。新病例无需 expected.json。输入不匹配抛 ValueError，超出 120 秒或剩余预算抛 TimeoutError。

## 样例验收记录

冷启含解释器、校验和推理 0.736 s，采样进程树 RSS 峰值 196.2 MiB。另一次独立病例调用 0.594 s（此实现每次启动工作进程）。输出内容抽查 `{"count": 3, "classes": ["Fillings", "Fillings", "Fillings"]}`。expected 只约定产物 URI，未向模型提供目标值。额外检查见根目录 verify.py 和 checks。

```text
$ python scripts/check_cv_standalone.py tools/cv.yolo26s.dental
{"asset_id": "cv.yolo26s.dental", "basic_check": "ok", "executed": false}
$ python scripts/check_cv_standalone.py tools/cv.yolo26s.dental --smoke
{"asset_id": "cv.yolo26s.dental", "basic_check": "ok", "executed": true, "value": "outputs/boxes.json", "unit": "1"}
```

## 固定配置

以下 SHA-256 分别覆盖参数及模型清单、通用解码、含前后处理的算法入口、运行适配器。模型或上游代码明细见 config.json。

- config.json　`84afff5a4e69ceec50faa31a916bfa17c15ab8664828ffbcbaf68df6cda1c28e`
- common.py　`4cb36a49a1dd8e359d36c6577c98a44e1773163e18e979e1d8aa1e2ede0a344d`
- inference.py　`e5a436898462d33fa14b22ea122355798486e12b2ac98ee0fda01c23599f148c`
- backend.py　`2813af47dd60367b66ae1f9eb46b849cd54e0a0d3f2c67ed5636f651671bce93`
- weights/best.onnx　`ecb21fab8b366b0331211cf3640f951890c21901aec5e015793c9bb47f39fcd4`
