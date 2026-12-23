# AoP-SAM 产时耻骨联合与胎头掩膜

`cv.aopsam.aop_seg@1.0.0`　DRAFT · PENDING_REVIEW　研究验证

## 调研卡

RGB 双线性缩至 256²，单帧全通道减均值除标准差，ViT-B 严格加载 153,072,176 参数，输入不带人工提示。原网络把低分辨率 logits 双线性插值至 256²。

- **来源**　[固定上游](https://github.com/maskoffs/AoP-SAM)　`1b7c30d01b4e92ec6c52e0521a7128e6317b605b`。AoP-SAM 原仓库 ViT-B 版本，固定源码与 Zenodo 权重。 本地核对日期为 2026-12-17。以下结论限固定修订，不推断后续维护或临床表现。
- **证据**　[论文](https://doi.org/10.1016/j.eswa.2024.125699)；[Zhou 等权重](https://doi.org/10.5281/zenodo.15509422)
- **代码**　上游源码未见项目整体 LICENSE，部分文件含 Meta SAM 版权说明，附原 SAM 许可供核对。仅本地研究，不转发该源码。
- **权重**　Zenodo 标注 CC BY 4.0，无需申请。权重可按署名要求使用；代码许可独立判断。 [逐文件下载与摘要](WEIGHTS.md)
- **样例与授权**　Lu 等，[PSFHS](https://doi.org/10.1038/s41597-024-03266-4)，[MedOtter 镜像](https://huggingface.co/datasets/MedOtter/ps-fh-aop-2023/tree/09f790fd1351ccfb2dd3c2e163d632b599b55209)，CC BY 4.0。03752 原图提取为 PNG，未附标注。按署名条款使用。
- **输入**　单帧 8 位灰度或 RGB 的 PNG / JPEG，解码为 H×W×3，geometry.shape 仅填 [H,W]。已校正旋转，无 EXIF 转向、透明层、动画或 DICOM 强度转换。像素坐标原点在左上，x 向右、y 向下，数组按 [y,x] 访问。 产时经会阴正中矢状切面，评测按 PSFHS 单帧；未使用像素标定。 当前槽 US / image_2d，view 为 `intrapartum_midsagittal`，示例空间形状 [256, 256]。不按期相筛选。
- **输出**　mask.png 为原图大小单通道 uint8。0 背景、1 耻骨联合、2 胎头。类别 argmax 后以最近邻恢复原图，不做形态学修补。 主结果是病例目录下的 `outputs/mask.png`，契约单位 1 仅指路径。
- **前提与限制**　输入为预先选定的单帧标准切面，无须人工框、外部真值或点。无法用本接口从视频自动挑帧。 不从掩膜直接给出 AoP、HSD 或产程判断。
- **公开证据**　作者报告 PSFHS 挑战结果；未把论文几何后处理计入分割网络的直接输出。
- **本地结果**　前 8 帧选标准化；另外 1,350 帧两类 Dice 为 0.8928 与 0.9452。

**规模补测**　同一批 135 帧上另测 ViT-L 与 ViT-H。三种规模的权重与分割结果见[逐帧明细](../../evidence/aop_scaling.json)。本工具仍以 ViT-B 运行。参见[三个规模的单例复验](../../aop_comparison/README.md)。

## 安装和离线运行

Windows 11 x64、CPython 3.11.9、i7-14700F、32 GiB。适配器用 CPU，无须 CUDA。直接依赖固定为 numpy==2.4.6, Pillow==12.2.0, torch==2.12.0, torchvision==0.27.0, einops==0.8.2。安装依赖后推理全程离线。以包含 tools 和 scripts 的目录为工作目录。单独取用时保留本工具文件树，验收另取原版 scripts 目录。

```powershell
python -m pip install -r tools/cv.aopsam.aop_seg/requirements.txt
python scripts/check_cv_standalone.py tools/cv.aopsam.aop_seg
python scripts/check_cv_standalone.py tools/cv.aopsam.aop_seg --smoke
```

换病例时按 case.json 填写真实媒体信息，文件相对新病例目录。安装 jsonschema 后可用 `python run_case.py cv.aopsam.aop_seg 路径/case.json`。同一目录里的同名产物在成功后被替换。新病例无需 expected.json。输入不匹配抛 ValueError，超出 180 秒或剩余预算抛 TimeoutError。

## 样例验收记录

冷启含解释器、校验和推理 7.106 s，采样进程树 RSS 峰值 1516.0 MiB。另一次独立病例调用 5.766 s（此实现每次启动工作进程）。输出内容抽查 `{"histogram": [43306, 2936, 19294]}`。expected 只约定产物 URI，未向模型提供目标值。额外检查见根目录 verify.py 和 checks。

```text
$ python scripts/check_cv_standalone.py tools/cv.aopsam.aop_seg
{"asset_id": "cv.aopsam.aop_seg", "basic_check": "ok", "executed": false}
$ python scripts/check_cv_standalone.py tools/cv.aopsam.aop_seg --smoke
{"asset_id": "cv.aopsam.aop_seg", "basic_check": "ok", "executed": true, "value": "outputs/mask.png", "unit": "1"}
```

## 固定配置

以下 SHA-256 分别覆盖参数及模型清单、通用解码、含前后处理的算法入口、运行适配器。模型或上游代码明细见 config.json。

- config.json　`db827c9b9661cd9e7e2cf806b6ef099e9fa773e5734879bc053d86f6db3fccc8`
- common.py　`4cb36a49a1dd8e359d36c6577c98a44e1773163e18e979e1d8aa1e2ede0a344d`
- inference.py　`411b55d692cc2dbcf251170b531f20662828d06a5165a3f4602f3bde038bee05`
- backend.py　`2813af47dd60367b66ae1f9eb46b849cd54e0a0d3f2c67ed5636f651671bce93`
- weights/aopsam_vit_b.pth　`f161e1d385e02124fb6173374c66b2b6e294c1f5a6fce7b19a9a8d634517383c`
