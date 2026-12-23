# 胎儿腹前后径端点与长度

`cv.biometrynet.ucl_apad@1.0.0`　DRAFT · PENDING_REVIEW　研究验证

## 调研卡

定位腹前后径（APAD）两端，先按图像中心和宽度的 200/256 作正方形裁剪、边缘补零、双线性至 256²、ImageNet 标准化。64² 热图峰值经邻点 ±0.25 微调，上游逆变换后从 1 基转 0 基。严格加载 state_dict；DOD 方向用于训练标注重排，推理不读答案。

- **来源**　[固定上游](https://github.com/surgical-vision/Multicentre-Fetal-Biometry)　`c1237b5ec10ba1e2939abfbee064aba1c8d31bd9`。BiometryNet 多中心基准 v1.0 发布权重，UCL 训练分支，HRNet-W18。 本地核对日期为 2026-12-17。以下结论限固定修订，不推断后续维护或临床表现。
- **证据**　[MICCAI 2022](https://arxiv.org/abs/2206.14678)；[v1.0 模型发布](https://github.com/surgical-vision/Multicentre-Fetal-Biometry/releases/tag/v1.0)
- **代码**　UCL 基准 MIT，保留微软 HRNet 源头注释。提取网络、裁剪与解码函数，np.math.floor 改为 math.floor 兼容 NumPy 2。
- **权重**　v1.0 发布附件可直接取得，无需申请。权重转发条款未独立列明，未推定沿用代码 MIT。 [逐文件下载与摘要](WEIGHTS.md)
- **样例与授权**　Di Vece 等，[多中心胎儿超声数据集](https://doi.org/10.5522/04/30819911)，CC BY-NC-SA 4.0，限署名、非商业、相同方式共享。 选用 UCL/Abdomen/009_AC.jpeg，仅改名。间距取同帧 CSV 的 px_to_mm_rate，未将标点传给后端。
- **输入**　单帧 8 位灰度或 RGB 的 PNG / JPEG，解码为 H×W×3，geometry.shape 仅填 [H,W]。已校正旋转，无 EXIF 转向、透明层、动画或 DICOM 强度转换。像素坐标原点在左上，x 向右、y 向下，数组按 [y,x] 访问。 灰阶胎儿超声，标准胎腹横切面。需要毫米长度时提供正数 spacing_mm=[行间距,列间距]。 当前槽 US / image_2d，view 为 `fetal_abdomen`，示例空间形状 [720, 960]。不按期相筛选。
- **输出**　landmarks.json 存 points_xy_px、峰值（未校准）、distance_px 及 distance_mm。长度按两端欧氏距离给出，毫米值分别乘列距、行距再合成，缺标定时为 null。峰值无效、点重合或越界时报错。 主结果是病例目录下的 `outputs/landmarks.json`，契约单位 1 仅指路径。
- **前提与限制**　输入为预先选定的单帧标准切面，无须人工框、外部真值或点。无法用本接口从视频自动挑帧。 只适用于已居中且完整可见的标准切面。全量测试包含带机器测量标记或读数的原图，可能使误差偏乐观；目录样例已人工检查可见叠字。不能由其他切面直接推断。
- **公开证据**　作者 UCL→UCL 平均归一化端点误差 NME 为 0.08。
- **本地结果**　UCL 测试 36 帧，默认裁剪 NME 0.0709，长度 MAE 16.12 px。22 帧可标定，MAE 2.73 mm。作者裁剪口径复核 NME 0.0765。

## 安装和离线运行

Windows 11 x64、CPython 3.11.9、i7-14700F、32 GiB。适配器用 CPU，无须 CUDA。直接依赖固定为 numpy==2.4.6, Pillow==12.2.0, opencv-python==4.13.0.92, torch==2.12.0, yacs==0.1.8, PyYAML==6.0.3。安装依赖后推理全程离线。以包含 tools 和 scripts 的目录为工作目录。单独取用时保留本工具文件树，验收另取原版 scripts 目录。

```powershell
python -m pip install -r tools/cv.biometrynet.ucl_apad/requirements.txt
python scripts/check_cv_standalone.py tools/cv.biometrynet.ucl_apad
python scripts/check_cv_standalone.py tools/cv.biometrynet.ucl_apad --smoke
```

换病例时按 case.json 填写真实媒体信息，文件相对新病例目录。安装 jsonschema 后可用 `python run_case.py cv.biometrynet.ucl_apad 路径/case.json`。同一目录里的同名产物在成功后被替换。新病例无需 expected.json。输入不匹配抛 ValueError，超出 120 秒或剩余预算抛 TimeoutError。

## 样例验收记录

冷启含解释器、校验和推理 2.211 s，采样进程树 RSS 峰值 335.3 MiB。另一次独立病例调用 2.062 s（此实现每次启动工作进程）。输出内容抽查 `{"metric": "APAD", "distance_mm": 50.715227679540064}`。expected 只约定产物 URI，未向模型提供目标值。额外检查见根目录 verify.py 和 checks。

```text
$ python scripts/check_cv_standalone.py tools/cv.biometrynet.ucl_apad
{"asset_id": "cv.biometrynet.ucl_apad", "basic_check": "ok", "executed": false}
$ python scripts/check_cv_standalone.py tools/cv.biometrynet.ucl_apad --smoke
{"asset_id": "cv.biometrynet.ucl_apad", "basic_check": "ok", "executed": true, "value": "outputs/landmarks.json", "unit": "1"}
```

## 固定配置

以下 SHA-256 分别覆盖参数及模型清单、通用解码、含前后处理的算法入口、运行适配器。模型或上游代码明细见 config.json。

- config.json　`ce26ca56ef61ab4cf581be6e4f5116c2ca5f70a112a3c3000220d2900b695cb7`
- common.py　`4cb36a49a1dd8e359d36c6577c98a44e1773163e18e979e1d8aa1e2ede0a344d`
- inference.py　`39725afff7de31d8c18864b9f36e6694c17ece77dbcbfa09dd31126485f21084`
- backend.py　`2813af47dd60367b66ae1f9eb46b849cd54e0a0d3f2c67ed5636f651671bce93`
- weights/final_state.pth　`359e3340da8fa76a311e150eed973ed66f29718d22e8c41495b5efe121a38048`
