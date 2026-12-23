# MRI 三次 B 样条等距重采样图

`cv.simpleitk.bspline@1.0.0`　DRAFT · PENDING_REVIEW　研究验证

## 调研卡

采用三次 B 样条重采样至 1 mm 各向同性。逐轴尺寸 round((n−1)×spacing_mm)+1，首体素中心、方向保持不变，外部填零。

- **来源**　[固定上游](https://github.com/SimpleITK/SimpleITK)　`ff80980f841953582b1f6f2815a1879ddfa62783`。SimpleITK 2.5.8 正式发布版，复用 261130 的图像处理参数。 本地核对日期为 2026-12-17。以下结论限固定修订，不推断后续维护或临床表现。
- **证据**　[SimpleITK 过滤器目录](https://simpleitk.org/doxygen/latest/html/namespaceitk_1_1simple.html)
- **代码**　SimpleITK Apache-2.0。未改第三方库，另写文件校验和调用逻辑。
- **权重**　确定性算法，无权重、无需申请。 [逐文件下载与摘要](WEIGHTS.md)
- **样例与授权**　261130 本地生成的双组织合成体模，无病人影像。样例仅需保留来源及处理说明。 样例为 mr_clean。
- **输入**　单文件 NIfTI（.nii / .nii.gz），三维标量 MRI。数组 z,y,x，spacing_mm 同序；ITK 物理坐标为 LPS 毫米，origin_lps_mm 及方向矩阵按 x,y,z。头信息须正确，若同时提供几何则校验一致性。输入强度为相对信号，无需跨序列配准。 当前槽 MRI / volume_3d，view 为 `structural`，示例空间形状 [40, 48, 48]。不按期相筛选。
- **输出**　float32 NIfTI，相对强度，不做截断或量表映射。保持原点及方向，末端范围存在取整差异。 主结果是病例目录下的 `outputs/image.nii.gz`，契约单位 1 仅指路径。
- **前提与限制**　不需要掩膜或其他序列。只处理连续强度，不能用于离散标签。重采样不会恢复原本缺失的组织细节；限制目标网格为 1.28 亿体素。
- **公开证据**　上游提供算法和 API，不存在跨数据集通用分数。
- **本地结果**　样例原网格 [40,48,48]，目标 [79,62,53]。以相同插值回采样后前景 RMSE 为 2.04。

## 安装和离线运行

Windows 11 x64、CPython 3.11.9、i7-14700F、32 GiB。适配器用 CPU，无须 CUDA。直接依赖固定为 numpy==2.4.6, SimpleITK==2.5.8。安装依赖后推理全程离线。以包含 tools 和 scripts 的目录为工作目录。单独取用时保留本工具文件树，验收另取原版 scripts 目录。

```powershell
python -m pip install -r tools/cv.simpleitk.bspline/requirements.txt
python scripts/check_cv_standalone.py tools/cv.simpleitk.bspline
python scripts/check_cv_standalone.py tools/cv.simpleitk.bspline --smoke
```

换病例时按 case.json 填写真实媒体信息，文件相对新病例目录。安装 jsonschema 后可用 `python run_case.py cv.simpleitk.bspline 路径/case.json`。同一目录里的同名产物在成功后被替换。新病例无需 expected.json。输入不匹配抛 ValueError，超出 120 秒或剩余预算抛 TimeoutError。

## 样例验收记录

冷启含解释器、校验和推理 0.378 s，采样进程树 RSS 峰值 82.5 MiB。另一次独立病例调用 0.250 s（此实现每次启动工作进程）。输出内容抽查 `{"shape": [79, 62, 53], "mean": 31.921241760253906, "std": 45.612876892089844}`。expected 只约定产物 URI，未向模型提供目标值。额外检查见根目录 verify.py 和 checks。

```text
$ python scripts/check_cv_standalone.py tools/cv.simpleitk.bspline
{"asset_id": "cv.simpleitk.bspline", "basic_check": "ok", "executed": false}
$ python scripts/check_cv_standalone.py tools/cv.simpleitk.bspline --smoke
{"asset_id": "cv.simpleitk.bspline", "basic_check": "ok", "executed": true, "value": "outputs/image.nii.gz", "unit": "1"}
```

输入路径含中文时，工作进程在本次病例的独立临时目录中以 ASCII 文件名读取 NIfTI，处理完即清理。影像内容、标定与空间信息不变。

## 固定配置

以下 SHA-256 分别覆盖参数及模型清单、通用解码、含前后处理的算法入口、运行适配器。模型或上游代码明细见 config.json。

- config.json　`d583f6287bbd04128f6b35847f01f0bfc650ddf9b93952e80356524e911b239f`
- common.py　`3fafdefef0c5665329df4fa6ee07a7fd2a2eedaf4cf88eef08b25798bf690811`
- inference.py　`73184788551377b912db90d242a39fb500a889346efeca6ad7d4ba591db4b185`
- backend.py　`2813af47dd60367b66ae1f9eb46b849cd54e0a0d3f2c67ed5636f651671bce93`
