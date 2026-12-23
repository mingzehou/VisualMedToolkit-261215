# 三维 T1 头颅 MRI 解剖关键点

`cv.brains.bcd@1.0.0`　DRAFT · PENDING_REVIEW　研究验证

## 调研卡

使用原生 BRAINSConstellationDetectorPrimary::Compute，按默认 T1 路径做眼球定位、正中矢状面对齐、模板相关与线性模型搜索。保留输入空间结果。

- **来源**　[固定上游](https://github.com/BRAINSia/BRAINSTools)　`53c8ab292a19f5648865d3f269c68a3e98f13343`。BRAINSTools 源码版，模型格式 version=2.0。Windows x64 本地精简 CLI 基于 ITK 5.4.5。 本地核对日期为 2026-12-17。以下结论限固定修订，不推断后续维护或临床表现。
- **证据**　[上游说明](https://github.com/BRAINSia/BRAINSTools/tree/53c8ab292a19f5648865d3f269c68a3e98f13343/BRAINSConstellationDetector)；[模板索引](https://github.com/BRAINSia/BRAINSTools/tree/53c8ab292a19f5648865d3f269c68a3e98f13343/ReferenceAtlas/20141004_BCD)
- **代码**　BRAINSTools 和 ITK 为 Apache-2.0，另保留运行库许可。修改记录与编译入口见 build/README.md。
- **权重**　上游 ExternalData 公开读取，无需申请。独立模型再分发许可未单列，不作转授权。 [逐文件下载与摘要](WEIGHTS.md)
- **样例与授权**　[IXI](https://brain-development.org/ixi-dataset/) sub002 T1，CC BY-SA 3.0，来自 261130 已有 NIfTI。署名 IXI / EPSRC GR/S21533/02，按相同方式共享。上游 TrainingCase 仅作本地对照，不打包其影像。
- **输入**　单文件 NIfTI（.nii / .nii.gz），三维标量 MRI。数组 z,y,x，spacing_mm 同序；ITK 物理坐标为 LPS 毫米，origin_lps_mm 及方向矩阵按 x,y,z。头信息须正确，若同时提供几何则校验一致性。输入强度为相对信号，无需跨序列配准。 预先选好完整头颅 3D T1 加权非增强序列，保留双眼和颅底。每轴覆盖至少 120 mm，最大间距 3 mm。 当前槽 MRI / volume_3d，view 为 `whole_head_t1w`，示例空间形状 [150, 256, 256]。不按期相筛选。
- **输出**　points.json 以解剖标签为键。AC/PC 为前后连合，LE/RE 为左右眼，RP、VN4 等保留上游名称，CM 为附加中心点。由 FCSV 的 RAS mm 将 x、y 反号得到 LPS mm，再经图像仿射逆变换得到零基连续 index_zyx。inside 记录边界，ac_pc_mm 为两点间距。无置信分数。 主结果是病例目录下的 `outputs/points.json`，契约单位 1 仅指路径。
- **前提与限制**　无需人工起点。严重形变、缺眼、裁剪或翻转可能导致定位失败。只用 T1 默认参数，不启用外部图谱精修、DICOM 序列读取、手工强制点或其他模态。
- **公开证据**　上游提供训练样例和对应标点，不作为独立测试指标。
- **本地结果**　IXI 输出 51 点，AC–PC 约 26.24 mm。另在 3 个 TrainingCase 中各匹配 30 个标签，欧氏距离中位数 1.79、2.45、3.81 mm。

## 安装和离线运行

Windows 11 x64、CPython 3.11.9、i7-14700F、32 GiB。适配器用 CPU，无须 CUDA。直接依赖固定为 numpy==2.4.6, SimpleITK==2.5.8。安装依赖后推理全程离线。以包含 tools 和 scripts 的目录为工作目录。单独取用时保留本工具文件树，验收另取原版 scripts 目录。

```powershell
python -m pip install -r tools/cv.brains.bcd/requirements.txt
python scripts/check_cv_standalone.py tools/cv.brains.bcd
python scripts/check_cv_standalone.py tools/cv.brains.bcd --smoke
```

换病例时按 case.json 填写真实媒体信息，文件相对新病例目录。安装 jsonschema 后可用 `python run_case.py cv.brains.bcd 路径/case.json`。同一目录里的同名产物在成功后被替换。新病例无需 expected.json。输入不匹配抛 ValueError，超出 180 秒或剩余预算抛 TimeoutError。

## 样例验收记录

冷启含解释器、校验和推理 39.370 s，采样进程树 RSS 峰值 611.2 MiB。另一次独立病例调用 31.438 s（此实现每次启动工作进程）。输出内容抽查 `{"count": 51, "outside": [], "ac_pc_mm": 26.238019082184156}`。expected 只约定产物 URI，未向模型提供目标值。额外检查见根目录 verify.py 和 checks。

```text
$ python scripts/check_cv_standalone.py tools/cv.brains.bcd
{"asset_id": "cv.brains.bcd", "basic_check": "ok", "executed": false}
$ python scripts/check_cv_standalone.py tools/cv.brains.bcd --smoke
{"asset_id": "cv.brains.bcd", "basic_check": "ok", "executed": true, "value": "outputs/points.json", "unit": "1"}
```

输入路径含中文时，工作进程在本次病例的独立临时目录中以 ASCII 文件名读取 NIfTI，处理完即清理。影像内容、标定与空间信息不变。

Windows 版 BCD 会把中间点表文件名扩展为完整路径。病例路径含中文时，后端在系统临时目录下创建独立工作区，再把最终点表写回病例目录。若系统临时目录也含中文且无可用短路径，请将 TEMP 指向有写权限的纯英文目录。

## 固定配置

以下 SHA-256 分别覆盖参数及模型清单、通用解码、含前后处理的算法入口、运行适配器。模型或上游代码明细见 config.json。

- config.json　`ad42cb350670e4f1f2e747edad951796090362c546050c7a1a396c603496b72c`
- common.py　`3fafdefef0c5665329df4fa6ee07a7fd2a2eedaf4cf88eef08b25798bf690811`
- inference.py　`d0a4c10e9c6a8ee12c0e9b6100e05d25441565e23098c862bd1dbe1a3002736c`
- backend.py　`04f7470fdd7c847dd06bbdc5a888a4a095ff4d8de57d733ac68566ae14545c75`
- weights/LLSModel_50Lmks.h5　`71b679ecefc79d53650c9132f6a3e511cfd6b1d7bcc34dd986fa890c9c092ea9`
- weights/T1_50Lmks.mdl　`2f8d2f7403e593f4fbd72452ce607f8696ccda16cd4cd4cf744cdf60b4ed067b`
