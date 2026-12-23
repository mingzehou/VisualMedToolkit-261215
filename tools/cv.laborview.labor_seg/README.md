# LaborView 产时耻骨联合与胎头掩膜

`cv.laborview.labor_seg@1.0.0`　DRAFT · PENDING_REVIEW　研究验证

## 调研卡

RGB bicubic 缩至 256²，除 255 再 ImageNet 标准化。输入 pixel_values；导出图只返回 seg_probs 和 plane_pred，均无直接 AoP/HSD 数值。

- **来源**　[固定上游](https://huggingface.co/samwell/laborview-ultrasound)　`d89e495e0f224b06250fed66da9913785bf5b874`。LaborView 固定 ONNX 发布物，模型卡示例与文件输出存在差异。 本地核对日期为 2026-12-17。以下结论限固定修订，不推断后续维护或临床表现。
- **证据**　[模型卡](https://huggingface.co/samwell/laborview-ultrasound/blob/d89e495e0f224b06250fed66da9913785bf5b874/README.md)
- **代码**　ONNX Runtime MIT。仅使用导出图。
- **权重**　samwell 模型卡 Apache-2.0，无需申请。转发需保留许可和适用声明。 [逐文件下载与摘要](WEIGHTS.md)
- **样例与授权**　Lu 等，[PSFHS](https://doi.org/10.1038/s41597-024-03266-4)，[MedOtter 镜像](https://huggingface.co/datasets/MedOtter/ps-fh-aop-2023/tree/09f790fd1351ccfb2dd3c2e163d632b599b55209)，CC BY 4.0。03752 原图提取为 PNG，未附标注。按署名条款使用。
- **输入**　单帧 8 位灰度或 RGB 的 PNG / JPEG，解码为 H×W×3，geometry.shape 仅填 [H,W]。已校正旋转，无 EXIF 转向、透明层、动画或 DICOM 强度转换。像素坐标原点在左上，x 向右、y 向下，数组按 [y,x] 访问。 产时经会阴正中矢状切面，评测按 PSFHS 单帧；未使用像素标定。 当前槽 US / image_2d，view 为 `intrapartum_midsagittal`，示例空间形状 [256, 256]。不按期相筛选。
- **输出**　mask.png 为原图大小单通道 uint8。0 背景、1 耻骨联合、2 胎头。类别 argmax 后以最近邻恢复原图，不做形态学修补。 主结果是病例目录下的 `outputs/mask.png`，契约单位 1 仅指路径。
- **前提与限制**　输入为预先选定的单帧标准切面，无须人工框、外部真值或点。无法用本接口从视频自动挑帧。 不从掩膜直接给出 AoP、HSD 或产程判断。
- **公开证据**　模型卡精度表为 TBD。图的分类头只有 2 行权重，与卡片 6 类不一致。
- **本地结果**　按模型卡标签映射，同帧 1,350 张 Dice 为 0.1403、0.00029。494 帧未预测胎头。不建议默认启用。

## 安装和离线运行

Windows 11 x64、CPython 3.11.9、i7-14700F、32 GiB。适配器用 CPU，无须 CUDA。直接依赖固定为 numpy==2.4.6, Pillow==12.2.0, onnxruntime==1.26.0。安装依赖后推理全程离线。以包含 tools 和 scripts 的目录为工作目录。单独取用时保留本工具文件树，验收另取原版 scripts 目录。

```powershell
python -m pip install -r tools/cv.laborview.labor_seg/requirements.txt
python scripts/check_cv_standalone.py tools/cv.laborview.labor_seg
python scripts/check_cv_standalone.py tools/cv.laborview.labor_seg --smoke
```

换病例时按 case.json 填写真实媒体信息，文件相对新病例目录。安装 jsonschema 后可用 `python run_case.py cv.laborview.labor_seg 路径/case.json`。同一目录里的同名产物在成功后被替换。新病例无需 expected.json。输入不匹配抛 ValueError，超出 120 秒或剩余预算抛 TimeoutError。

## 样例验收记录

冷启含解释器、校验和推理 0.526 s，采样进程树 RSS 峰值 137.9 MiB。另一次独立病例调用 0.406 s（此实现每次启动工作进程）。输出内容抽查 `{"histogram": [52381, 13063, 92]}`。expected 只约定产物 URI，未向模型提供目标值。额外检查见根目录 verify.py 和 checks。

```text
$ python scripts/check_cv_standalone.py tools/cv.laborview.labor_seg
{"asset_id": "cv.laborview.labor_seg", "basic_check": "ok", "executed": false}
$ python scripts/check_cv_standalone.py tools/cv.laborview.labor_seg --smoke
{"asset_id": "cv.laborview.labor_seg", "basic_check": "ok", "executed": true, "value": "outputs/mask.png", "unit": "1"}
```

## 固定配置

以下 SHA-256 分别覆盖参数及模型清单、通用解码、含前后处理的算法入口、运行适配器。模型或上游代码明细见 config.json。

- config.json　`7d7584422e7a99c5120617d6d683ea56e4b8cdf21809973c982f9ef57f156e7a`
- common.py　`4cb36a49a1dd8e359d36c6577c98a44e1773163e18e979e1d8aa1e2ede0a344d`
- inference.py　`30398a7e742f0f1f129a80842e76d8458e3537e16aaca93947763080fad33262`
- backend.py　`2813af47dd60367b66ae1f9eb46b849cd54e0a0d3f2c67ed5636f651671bce93`
- weights/laborview_mobilevit.onnx　`8ca2d767d35b435ad95bb073302db739c9d30a722660b16302a3347a4ae52742`
