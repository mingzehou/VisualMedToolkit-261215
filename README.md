# 261215 医学视觉工具标准化接入、复现与产时超声对比

**侯铭泽** · 2026 年 12 月 23 日 · VisualMedToolkit（18 项独立工具）

> **核心入口**：[完整图文报告（含 19 幅数据图表）](20261223-hmz-医学视觉工具接入复现与产时超声对比.md) · [261215 验收对应表](验收对应表.md) · [上游权重获取指南](资源获取.md) · [AoP-SAM 三规模补测](aop_comparison/README.md)

---

## 一、交付概览

本目录为 261215 阶段任务的标准化项目交付包，适用于 GitHub 托管或飞书分享，面向课题组非商业科研复核。共交付 **6 大工具系列、18 个独立可运行工具目录**，全部按《外部开源 CV 工具接入格式说明》§1–§6 封装（初始状态均为 `DRAFT` / `PENDING_REVIEW`），包含调研卡、接口契约、Python 适配器、脱敏样例、期望输出、依赖清单与本地实测记录。

- **开箱即验（5 项）**：3 项 SimpleITK（无需权重）与 2 项 LaborView（已随包附带 ONNX 权重及许可），安装依赖后可直接运行复验。
- **按哈希导入复验（13 项）**：其余 13 项工具的上游固定版本权重与 AoP-SAM 源码下载地址及 SHA-256 见 [资源获取.md](资源获取.md)，导入脚本按摘要本地匹配，推理全程离线。
- **量化证据留存**：`evidence/` 保存全部外部公开数据集的逐例评测记录，包括 [YOLO26-S 结构核验](evidence/architecture26.json)、[内镜三权重配对统计](evidence/paired26.json)、[内镜命中组合](evidence/polyp_agreement.json)、[心脏 MRI 汇总](evidence/cardiac26_summary.json)、[AoP-SAM 三规模 135 帧补测](evidence/aop_scaling.json)及[中文路径复验记录](evidence/folder_run.json)。

---

## 二、快速安装与复验

复验环境为 Windows x64、CPython 3.11.9（CPU 模式）。在当前目录打开 PowerShell 执行：

```powershell
py -3.11 -m venv .venv
$py = '.\.venv\Scripts\python.exe'
& $py -B verify_integrity.py
& $py -m pip install -r requirements.txt
& $py -B prepare_resources.py
& $py -B verify.py cv.simpleitk.bspline cv.simpleitk.diffusion cv.simpleitk.n4 cv.laborview.labor_plane cv.laborview.labor_seg
```

按 [资源获取.md](资源获取.md) 补齐上游权重后，执行全量 18 项复验：

```powershell
& $py -B verify.py
```

单病例独立调用示例（直接读取目标病例目录，不依赖 `expected.json`）：

```powershell
& $py -B run_case.py cv.biometrynet.ucl_bpd tools/cv.biometrynet.ucl_bpd/case.json
```

> **输出隔离说明**：输出产物统一写入病例目录下的 `outputs/` 子目录。同类工具（如同一胎头图分别测 BPD/OFD）输出文件名相同，多方法对比时请为每次调用分配独立病例目录。主项目集成时可直接导入各工具 `backend.py` 中的 `Backend(case, root)`。

---

## 三、18 项独立工具目录索引

| 工具入口与调研卡 | 核心任务 | 冷启耗时（s） | 进程树峰值（MiB） | 权重大小（MB） | 实测记录 |
|---|---|---:|---:|---:|---|
| [cv.simpleitk.n4](tools/cv.simpleitk.n4/README.md) | MRI N4 偏置场校正 | 1.17 | 85.0 | 0.00 | [通过](checks/cv.simpleitk.n4.json) |
| [cv.simpleitk.bspline](tools/cv.simpleitk.bspline/README.md) | MRI 三次 B 样条等距重采样 | 0.38 | 82.5 | 0.00 | [通过](checks/cv.simpleitk.bspline.json) |
| [cv.simpleitk.diffusion](tools/cv.simpleitk.diffusion/README.md) | MRI 曲率各向异性扩散去噪 | 0.36 | 80.6 | 0.00 | [通过](checks/cv.simpleitk.diffusion.json) |
| [cv.yolo26s.polyp](tools/cv.yolo26s.polyp/README.md) | 白光结肠镜息肉检测（PolypGen） | 3.73 | 467.9 | 20.34 | [通过](checks/cv.yolo26s.polyp.json) |
| [cv.yolo26s.kvasir](tools/cv.yolo26s.kvasir/README.md) | 白光结肠镜息肉检测（Kvasir-SEG） | 4.58 | 468.4 | 20.35 | [通过](checks/cv.yolo26s.kvasir.json) |
| [cv.yolo26s.polypdb](tools/cv.yolo26s.polypdb/README.md) | 白光结肠镜息肉检测（PolypDB） | 5.19 | 473.1 | 20.34 | [通过](checks/cv.yolo26s.polypdb.json) |
| [cv.yolo26s.cardiac](tools/cv.yolo26s.cardiac/README.md) | 心脏短轴 MRI 全心与左室检测 | 3.91 | 478.0 | 20.32 | [通过](checks/cv.yolo26s.cardiac.json) |
| [cv.yolo26s.dental](tools/cv.yolo26s.dental/README.md) | 牙科全景片四类病灶检测（ONNX） | 0.74 | 196.2 | 38.06 | [通过](checks/cv.yolo26s.dental.json) |
| [cv.yolo26s.knee](tools/cv.yolo26s.knee/README.md) | 膝关节正位片 ACL 区域检测（ONNX） | 0.76 | 198.2 | 38.05 | [通过](checks/cv.yolo26s.knee.json) |
| [cv.brains.bcd](tools/cv.brains.bcd/README.md) | 三维完整头颅 T1 MRI 51 点定位 | 39.37 | 611.2 | 5.56 | [通过](checks/cv.brains.bcd.json) |
| [cv.biometrynet.ucl_bpd](tools/cv.biometrynet.ucl_bpd/README.md) | 胎儿超声双顶径（BPD）测量 | 2.18 | 336.6 | 39.31 | [通过](checks/cv.biometrynet.ucl_bpd.json) |
| [cv.biometrynet.ucl_ofd](tools/cv.biometrynet.ucl_ofd/README.md) | 胎儿超声枕额径（OFD）测量 | 2.16 | 336.1 | 39.31 | [通过](checks/cv.biometrynet.ucl_ofd.json) |
| [cv.biometrynet.ucl_tad](tools/cv.biometrynet.ucl_tad/README.md) | 胎儿超声腹横径（TAD）测量 | 2.15 | 335.4 | 39.31 | [通过](checks/cv.biometrynet.ucl_tad.json) |
| [cv.biometrynet.ucl_apad](tools/cv.biometrynet.ucl_apad/README.md) | 胎儿超声腹前后径（APAD）测量 | 2.21 | 335.3 | 39.31 | [通过](checks/cv.biometrynet.ucl_apad.json) |
| [cv.biometrynet.ucl_fl](tools/cv.biometrynet.ucl_fl/README.md) | 胎儿超声股骨长（FL）测量 | 2.20 | 336.1 | 39.31 | [通过](checks/cv.biometrynet.ucl_fl.json) |
| [cv.aopsam.aop_seg](tools/cv.aopsam.aop_seg/README.md) | 产时超声耻骨联合与胎头分割（ViT-B） | 7.11 | 1,516.0 | 612.43 | [通过](checks/cv.aopsam.aop_seg.json) |
| [cv.laborview.labor_seg](tools/cv.laborview.labor_seg/README.md) | 产时超声双结构分割对照（ONNX） | 0.53 | 137.9 | 21.93 | [通过](checks/cv.laborview.labor_seg.json) |
| [cv.laborview.labor_plane](tools/cv.laborview.labor_plane/README.md) | 产时超声切面原始编号（ONNX） | 0.54 | 111.5 | 21.93 | [通过](checks/cv.laborview.labor_plane.json) |

*注：冷启耗时为原版 `check_cv_standalone.py --smoke` 完整子进程墙钟时间；进程树峰值按 25 ms 采样累加工作集（CPU 内存，非显存）；权重大小按十进制 MB 计。*

---

## 四、目录结构说明

```text
.
├── 20261223-hmz-医学视觉工具接入复现与产时超声对比.md   # 完整图文技术报告（19 幅代码绘制图表）
├── README.md                                            # 项目说明与快速复验入口
├── 验收对应表.md                                         # 261215 原始要求逐项对照
├── 资源获取.md                                           # 上游固定版本权重下载及导入指南
├── hmz_figures/                                         # 19 幅正文图表（全部基于本地真实数据代码绘制）
├── tools/                                               # 18 个独立可运行工具目录
├── aop_comparison/                                      # AoP-SAM ViT-B/L/H 规模补测脚本与说明
├── scripts/ & schemas/                                  # 任务原版自检脚本与官方 JSON Schema
├── checks/ & evidence/                                  # 18 项实测记录与外部公开集逐例统计
├── catalog.json / resources.json / requirements.txt     # 工具机器目录、资源哈希清单与锁定依赖
├── prepare_resources.py / run_case.py / verify*.py      # 资源导入、单病例调用与完整性/全量验收脚本
└── SHA256SUMS                                           # 固定交付文件 SHA-256 校验清单
```
