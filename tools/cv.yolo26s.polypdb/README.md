# PolypDB 训练的白光内镜息肉框

`cv.yolo26s.polypdb@1.0.0`　DRAFT · PENDING_REVIEW　研究验证

## 调研卡

- **来源**　[固定上游](https://huggingface.co/AI-for-Medicine-and-Health/polyp-regime-bench-models/tree/d805183547893545a53d68c917fa613818f5b7f3)，[模型卡](https://huggingface.co/AI-for-Medicine-and-Health/polyp-regime-bench-models/blob/d805183547893545a53d68c917fa613818f5b7f3/README.md)。PolypRegimeBench，PolypDB WLI，pretrained_aug10x，seed88，25 轮。仓库发布多组权重，未将其他架构的最优结果当作本入口指标。 固定该快照，后续维护情况未核实。
- **架构**　按 1 类重建 YOLO26-S，9,948,638 个参数，454 个命名模块一致，708/708 项状态名称及形状一致。strict=True 完整加载，固定输入前向最大绝对差 0。类别数随任务变化。
- **代码**　使用 Ultralytics 8.4.226（AGPL-3.0），本地编写适配器、离线校验及后处理。代码许可不代替权重和影像许可。
- **权重**　权重可公开读取，未确认独立转发权，仅本地研究。引用 Kvasir-SEG（Jha 等，2020）、PolypGen（Ali 等，2023）、PolypDB（Jha 等，2024）。 [下载与摘要](WEIGHTS.md)
- **样例与授权**　验收图为本地生成的合成纹理，不含病例。真实图像测试使用 [CVC-ClinicDB](https://huggingface.co/datasets/berkaytrhn/cvc-clinicdb/tree/07f1aae53befabc313f9435c8b1b9565642a36c8)，Bernal 等，2015。逐帧计算仅限本地研究，未将原始帧和标注图打入交付包。
- **输入**　白光结肠镜单帧 PNG 或 JPEG，8 位 RGB 或灰度转 RGB。无期相或增强要求，无需标定、真值掩膜、提示框和人工关键点。不接受未处理的 EXIF 旋转，不负责视频选帧。窄带、染色和非结肠镜图像未验证。 视图为 `colonoscopy_wli`，样例 shape 为 [288, 384]，顺序为高、宽。
- **预后处理**　使用 Ultralytics 原生 letterbox，imgsz=640，conf=0.25，保留原生检测框，坐标按输入尺寸还原。
- **主输出**　`outputs/boxes.json` 相对病例目录，路径单位 1。shape_yx 为原图高宽，boxes 内 xyxy_px 为原图左、上、右、下边界像素坐标，左上为原点，x 右增、y 下增。score 在 0 到 1 之间，未校准。0 item 表示息肉检测类别。合成样例仅检验运行链路，合成纹理上出现检测框也不能作为有效检出的证据。 无检测框时返回空数组。
- **本地结果**　CVC-ClinicDB 612 个全阳性帧中 IoU≥0.50 命中 519 帧，IoU≥0.75 命中 451 帧。29 组等权命中率 82.07%。相对 PolypGen 新增 38 帧、丢失 19 帧。无法估计阴性特异度，不能排除训练数据重叠。

## 安装与离线运行

Windows 11 x64、CPython 3.11.9、i7-14700F、32 GiB，CPU 四线程。依赖安装后可离线运行，无需 GPU 或 CUDA。直接依赖为 numpy==2.4.6, Pillow==12.2.0, opencv-python==4.13.0.92, torch==2.12.0, torchvision==0.27.0, ultralytics==8.4.226。

在包含 scripts 和 tools 的目录运行。换病例时仿照 case.json 声明图像，另装 jsonschema 后可使用 run_case.py。输入错误抛 ValueError，超出 120 秒或剩余预算抛 TimeoutError。已有同名产物会被成功结果替换。

```powershell
python -m pip install -r tools/cv.yolo26s.polypdb/requirements.txt
python scripts/check_cv_standalone.py tools/cv.yolo26s.polypdb
python scripts/check_cv_standalone.py tools/cv.yolo26s.polypdb --smoke
```

## 样例复现

完整冷启动 5.1908 s，进程树工作集峰值 473.05 MiB。另一次重定位调用耗时 5.016 s。样例实际结果为 {"count": 0, "classes": []}。expected 仅约定产物路径，检查器另行核对图像尺寸、框边界及分数。

```text
$ python scripts/check_cv_standalone.py tools/cv.yolo26s.polypdb
{"asset_id": "cv.yolo26s.polypdb", "basic_check": "ok", "executed": false}
$ python scripts/check_cv_standalone.py tools/cv.yolo26s.polypdb --smoke
{"asset_id": "cv.yolo26s.polypdb", "basic_check": "ok", "executed": true, "value": "outputs/boxes.json", "unit": "1"}
```

## 实现与配置 SHA-256

- config.json　`822ec6cfc172b97103012d481eccec7bb8009777fe1e9ac8cf600052f864b9be`
- common.py　`4cb36a49a1dd8e359d36c6577c98a44e1773163e18e979e1d8aa1e2ede0a344d`
- inference.py　`21320c22357409c27a48b8574a104868252f316677b367ff92094c253bba1c3d`
- backend.py　`2813af47dd60367b66ae1f9eb46b849cd54e0a0d3f2c67ed5636f651671bce93`
- worker.py　`99d5af4c1f3efc87774aecd7714f458b499add0d3968c1a8f60c0d4867682ab8`
- weights/best.pt　`f7c7b4787890a4d9863eae6aba2707fb83382ba570fe5ebf47186f964336446b`
