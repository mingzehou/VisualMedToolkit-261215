# 心脏短轴 MRI 全心和左室检测框

`cv.yolo26s.cardiac@1.0.0`　DRAFT · PENDING_REVIEW　研究验证

## 调研卡

- **来源**　[固定上游](https://huggingface.co/JerryX/cardiac_toolkit/tree/9ced79555b1472ac989f283fd69ab2ec8158354b)，[作者检测说明](https://huggingface.co/JerryX/cardiac_toolkit/blob/9ced79555b1472ac989f283fd69ab2ec8158354b/detection/models/whole_heart_yolov26/README.md)。JerryX 全心及左心室检测，Small 版。上游 2,379 张训练、672 张验证，包含长短轴和 cine、LGE。未见该权重独立的可比精度表。当前仅验证短轴 cine。 固定该快照，后续维护情况未核实。
- **架构**　按 2 类重建 YOLO26-S，9,949,412 个参数，454 个命名模块一致，708/708 项状态名称及形状一致。strict=True 完整加载，固定输入前向最大绝对差 0。类别数随任务变化。
- **代码**　使用 Ultralytics 8.4.226（AGPL-3.0），本地编写适配器、离线校验及后处理。代码许可不代替权重和影像许可。
- **权重**　公开可下载。仓库快照未提供明确的权重再分发条款。只在本地科研核验，不随意转发。 [下载与摘要](WEIGHTS.md)
- **样例与授权**　[ACDC 镜像](https://huggingface.co/datasets/MedOtter/ACDC/tree/be883405f1bcab80b6469d9aeb68d0dda9801f73)，CC BY-NC-SA 4.0。O. Bernard, A. Lalande, C. Zotti, F. Cervenansky 等，IEEE TMI 37(11), 2514–2525 (2018)，[DOI](https://doi.org/10.1109/TMI.2018.2837502)。样例来自公开测试编号 101，frame01，原数组 z=5，逐层强度归一化后导出灰度 PNG，无病例字段和掩膜。衍生样例沿用 CC BY-NC-SA 4.0。
- **输入**　心脏短轴 cine MRI 单层，已选帧，8 位灰度 PNG。保留原始切片朝向和纵横比。可分别给舒张末期或收缩末期，不按期相过滤。此入口不读 3D、4D 或 DICOM，不需要标定、人工框、关键点或真值。长轴、增强扫描和其他序列未做本地测试。 视图为 `cardiac_sax`，样例 shape 为 [256, 232]，顺序为高、宽。
- **预后处理**　逐层按最小最大值映射到 0–255，复制为三通道，Ultralytics 等比缩放补边至 imgsz=640，置信阈值 0.50，IoU 参数 0.45，每类只保留最高分。常量图拒绝执行。
- **主输出**　`outputs/boxes.json` 相对病例目录，路径单位 1。shape_yx 为原图高宽，boxes 内 xyxy_px 为原图左、上、右、下边界像素坐标，左上为原点，x 右增、y 下增。score 在 0 到 1 之间，未校准。0 whole_heart 全心、1 left_ventricle 左心室。只返回二维目标框，不用于心腔体积或功能测量。 无检测框时返回空数组。
- **本地结果**　ACDC 官方 testing 划分 50 例、100 个时相体积、1,076 层。1,052 层返回全心框，1,022 层返回左室框。与 977 层左室腔外接框的平均 IoU 为 0.3362，与 989 层左室腔及心肌并集外接框为 0.6612。无全心框真值。两种参照都不能代替原作者的标注定义。

## 安装与离线运行

Windows 11 x64、CPython 3.11.9、i7-14700F、32 GiB，CPU 四线程。依赖安装后可离线运行，无需 GPU 或 CUDA。直接依赖为 numpy==2.4.6, Pillow==12.2.0, opencv-python==4.13.0.92, torch==2.12.0, torchvision==0.27.0, ultralytics==8.4.226。

在包含 scripts 和 tools 的目录运行。换病例时仿照 case.json 声明图像，另装 jsonschema 后可使用 run_case.py。输入错误抛 ValueError，超出 120 秒或剩余预算抛 TimeoutError。已有同名产物会被成功结果替换。

```powershell
python -m pip install -r tools/cv.yolo26s.cardiac/requirements.txt
python scripts/check_cv_standalone.py tools/cv.yolo26s.cardiac
python scripts/check_cv_standalone.py tools/cv.yolo26s.cardiac --smoke
```

## 样例复现

完整冷启动 3.9122 s，进程树工作集峰值 478.0 MiB。另一次重定位调用耗时 4.188 s。样例实际结果为 {"count": 2, "classes": ["whole_heart", "left_ventricle"]}。expected 仅约定产物路径，检查器另行核对图像尺寸、框边界及分数。

```text
$ python scripts/check_cv_standalone.py tools/cv.yolo26s.cardiac
{"asset_id": "cv.yolo26s.cardiac", "basic_check": "ok", "executed": false}
$ python scripts/check_cv_standalone.py tools/cv.yolo26s.cardiac --smoke
{"asset_id": "cv.yolo26s.cardiac", "basic_check": "ok", "executed": true, "value": "outputs/boxes.json", "unit": "1"}
```

## 实现与配置 SHA-256

- config.json　`a1f0aaaa11bb621bb33e3964bbee0a664ec5e2d384f66b5f54cea538186a9121`
- common.py　`4cb36a49a1dd8e359d36c6577c98a44e1773163e18e979e1d8aa1e2ede0a344d`
- inference.py　`228723be830f7cab8bee73efb205fe187c5c3db12fb08647e7e0d93cbe50b69f`
- backend.py　`2813af47dd60367b66ae1f9eb46b849cd54e0a0d3f2c67ed5636f651671bce93`
- worker.py　`99d5af4c1f3efc87774aecd7714f458b499add0d3968c1a8f60c0d4867682ab8`
- weights/best.pt　`8ab1fdd0c0079fc871cf4fac389edc48d93f96028d53d84904513eb18bb1d534`
