# AoP-SAM 三种模型规模（ViT-B / ViT-L / ViT-H）补测说明

本目录用于独立复验 AoP-SAM 三种编码器规模在产时超声双结构分割上的精度与开销对比。18 项工具中默认入口采用 ViT-B；本补测脚本逐项校验源码与权重 SHA-256，严格加载原始参数，全程离线运行。

## 资源准备

1. 按 [资源获取.md](../资源获取.md) 准备 ViT-B 权重与源码。
2. 从[同一固定源码快照](https://github.com/maskoffs/AoP-SAM/archive/1b7c30d01b4e92ec6c52e0521a7128e6317b605b.zip)提取 `vit-l` 与 `vit-h` 目录放入当前目录。
3. 下载下表 ViT-L / ViT-H 官方权重（[Zenodo 15509422](https://doi.org/10.5281/zenodo.15509422)，CC BY 4.0）并置于 `weights/` 子目录，源码逐文件校验值见 [models.json](models.json)。

| 模型规模 | 输入尺寸 | 目标路径 | 权重 SHA-256 |
|---|---:|---|---|
| [ViT-B](https://zenodo.org/api/records/15509422/files/aopsam_vit_b.pth/content) | 256×256 | `../tools/cv.aopsam.aop_seg/weights/aopsam_vit_b.pth` | `f161e1d385e02124fb6173374c66b2b6e294c1f5a6fce7b19a9a8d634517383c` |
| [ViT-L](https://zenodo.org/api/records/15509422/files/aopsam_vit_l.pth/content) | 512×512 | `weights/aopsam_vit_l.pth` | `d52f973af71bb9608ce6f2a96d50b8d4b530295ca76d2af3e1af7f443204ae9c` |
| [ViT-H](https://zenodo.org/api/records/15509422/files/aopsam_vit_h.pth/content) | 512×512 | `weights/aopsam_vit_h.pth` | `4643f9a35e57b507da87c5eeabe7ef2e2e0a6f8e5168b4d2945d70242c43e151` |

## 单图复验命令

在项目交付根目录运行（默认 CPU，支持追加 `--device cuda`）：

```powershell
python -m pip install -r tools/cv.aopsam.aop_seg/requirements.txt
python -B aop_comparison/compare_one.py b
python -B aop_comparison/compare_one.py l
python -B aop_comparison/compare_one.py h
```

结果输出至 `aop_comparison/outputs/`（标签 0=背景、1=耻骨联合、2=胎头，最近邻还原至原图尺寸）。可通过 `--image` 与 `--out` 指定新图像与输出路径。

随附 PSFHS 03752 样例的 CPU 实测像素统计（背景 / 耻骨联合 / 胎头）：

```json
{"variant": "b", "shape": [256, 256], "labels": [43306, 2936, 19294]}
{"variant": "l", "shape": [256, 256], "labels": [42691, 3124, 19721]}
{"variant": "h", "shape": [256, 256], "labels": [43210, 2860, 19466]}
```

135 帧批量抽样对比（PSFHS 固定镜像索引 8, 18, …, 1348）的逐帧量化数据见 [evidence/aop_scaling.json](../evidence/aop_scaling.json)。
