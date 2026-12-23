# 白光内镜息肉检测框

`cv.yolo26s.polyp@1.0.0`　DRAFT · PENDING_REVIEW　研究验证

## 调研卡

PolypRegimeBench，PolypGen WLI，pretrained_aug10x，seed88。Ultralytics CPU 原生 letterbox，imgsz=640、conf=0.25，自动还原原图坐标，唯一目标为息肉。

- **来源**　[固定上游](https://huggingface.co/AI-for-Medicine-and-Health/polyp-regime-bench-models)　`d805183547893545a53d68c917fa613818f5b7f3`。固定 Hugging Face 发布快照。使用 Ultralytics 8.4.226（af210dc17b1dc2cc2238611c56b4029d5e3ce3e3）加载上轮权重。 本地核对日期为 2026-12-17。以下结论限固定修订，不推断后续维护或临床表现。
- **证据**　[固定模型卡](https://huggingface.co/AI-for-Medicine-and-Health/polyp-regime-bench-models/blob/d805183547893545a53d68c917fa613818f5b7f3/README.md)；[上游框架](https://github.com/ultralytics/ultralytics/tree/v8.4.226)
- **代码**　Ultralytics AGPL-3.0，代码另见项目许可。只加载哈希已锁定且来源可信的 PyTorch 检查点。
- **权重**　可直接下载。遵循 PolypRegimeBench 研究/教育及引用限制，商业和再分发另行核实。 [逐文件下载与摘要](WEIGHTS.md)
- **样例与授权**　本目录图像为自建合成纹理，无病例。CVC-ClinicDB（Bernal 等，2015）仅本地科研验证，未随包分发帧和掩膜。
- **输入**　单帧 8 位灰度或 RGB 的 PNG / JPEG，解码为 H×W×3，geometry.shape 仅填 [H,W]。已校正旋转，无 EXIF 转向、透明层、动画或 DICOM 强度转换。像素坐标原点在左上，x 向右、y 向下，数组按 [y,x] 访问。 结肠镜白光帧。 当前槽 ENDO / image_2d，view 为 `colonoscopy_wli`，示例空间形状 [288, 384]。不按期相筛选。
- **输出**　boxes.json 记录原图 shape_yx 和 boxes。xyxy_px=[左,上,右,下] 为原图边界坐标，class_id 和 label 对应模型类别，score∈[0,1] 未校准。没有检测框时返回空数组，不表示疾病阴性。 主结果是病例目录下的 `outputs/boxes.json`，契约单位 1 仅指路径。
- **前提与限制**　单一解剖任务，不做自动路由。先选择适配部位和视图，无需真值框或标定。仅供研究复核。
- **公开证据**　模型卡的多模型融合与单权重不是同一评测口径。
- **本地结果**　CVC-ClinicDB 全阳性 612 帧，最高框 IoU≥0.5 命中 500，无法估计阴性误报率。合成图上的检测结果不作性能证据。

## 安装和离线运行

Windows 11 x64、CPython 3.11.9、i7-14700F、32 GiB。适配器用 CPU，无须 CUDA。直接依赖固定为 numpy==2.4.6, Pillow==12.2.0, opencv-python==4.13.0.92, torch==2.12.0, torchvision==0.27.0, ultralytics==8.4.226。安装依赖后推理全程离线。以包含 tools 和 scripts 的目录为工作目录。单独取用时保留本工具文件树，验收另取原版 scripts 目录。

```powershell
python -m pip install -r tools/cv.yolo26s.polyp/requirements.txt
python scripts/check_cv_standalone.py tools/cv.yolo26s.polyp
python scripts/check_cv_standalone.py tools/cv.yolo26s.polyp --smoke
```

换病例时按 case.json 填写真实媒体信息，文件相对新病例目录。安装 jsonschema 后可用 `python run_case.py cv.yolo26s.polyp 路径/case.json`。同一目录里的同名产物在成功后被替换。新病例无需 expected.json。输入不匹配抛 ValueError，超出 120 秒或剩余预算抛 TimeoutError。

## 样例验收记录

冷启含解释器、校验和推理 3.732 s，采样进程树 RSS 峰值 467.9 MiB。另一次独立病例调用 3.437 s（此实现每次启动工作进程）。输出内容抽查 `{"count": 1, "classes": ["item"]}`。expected 只约定产物 URI，未向模型提供目标值。额外检查见根目录 verify.py 和 checks。

```text
$ python scripts/check_cv_standalone.py tools/cv.yolo26s.polyp
{"asset_id": "cv.yolo26s.polyp", "basic_check": "ok", "executed": false}
$ python scripts/check_cv_standalone.py tools/cv.yolo26s.polyp --smoke
{"asset_id": "cv.yolo26s.polyp", "basic_check": "ok", "executed": true, "value": "outputs/boxes.json", "unit": "1"}
```

## 固定配置

以下 SHA-256 分别覆盖参数及模型清单、通用解码、含前后处理的算法入口、运行适配器。模型或上游代码明细见 config.json。

- config.json　`a04668320a63e07c3cc0e5e99b9f8285bc423f5944b18427efb2b46ce7cfeb3e`
- common.py　`4cb36a49a1dd8e359d36c6577c98a44e1773163e18e979e1d8aa1e2ede0a344d`
- inference.py　`21320c22357409c27a48b8574a104868252f316677b367ff92094c253bba1c3d`
- backend.py　`2813af47dd60367b66ae1f9eb46b849cd54e0a0d3f2c67ed5636f651671bce93`
- weights/best.pt　`1862e9829cc88a241cdfc9d8c0f5058361b0b5f526504e67dc4798e40e1da368`
