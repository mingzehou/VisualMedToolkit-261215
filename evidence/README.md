# 评测数据字典

- paired.json 汇总同一批 1,350 帧。aop_ps.json 与 labor_ps.json 各行的 id 一一对应；ps / fh 为耻骨联合 / 胎头，area 为像素数，seconds 为已加载后推理及预后处理耗时。两文件的批量测试设备不同，速度对照使用 cpu.json。
- calibration.json 和 labor_calibration.json 按归一化方式列前 8 帧平均 Dice。每组依次为 PS、FH、交换预测标签后的 PS、FH。graphs.json 直接读取 ONNX 的输入输出形状、元数据及初始化张量元素数。
- biometry.json 为 UCL 汇总，bio_*.json 有逐图真值、预测、默认裁剪和作者裁剪对照。fr10 是 NME 超过 0.10 的帧数。hc18_*.json 是 UCL 模型在 HC18 的跨域结果。
- brain1.json 至 brain3.json 包含上游 TrainingCase 逐点欧氏误差，单位 mm。phantom.json 是 SimpleITK 合成体模前景 RMSE。
- cvc.json 为 612 帧预测框、标注外接框及最大 IoU。dental.json 为 46 帧的预测和该数据集原始类别框，dental_counts.json 依次记录参考框、检测框、一对一匹配数。只对齐 0 龋与 2 阻生牙，不对齐类别 1。
- extra_tests.json 是补充失败用例。原检查器两次输出及重定位测试见 ../checks。评测和图表生成脚本在本机工作目录 work。

## YOLO26-S 补查

- architecture26.json 记录可核查的原生权重摘要、训练快照、参考网络与结构差异。one2one 与 one2many 表示分支存在，end2end 表示当前运行库加载后的推理开关。S 版按同类别数、reg_max、两支路、全量状态与命名模块、严格加载和固定输入前向比对共同确认。
- y26_kvasir.json、y26_polypdb.json 与 cvc.json 的 id、gt 和 group 一一对应。paired26.json 记录三个阈值和 29 组配对，以及 0.5 下相对原权重新增和丢失的命中。
- y26_cardiac.json 为 50 例两时相共 1,076 层的原图像素框。lv_iou 以左室腔为参照，outer_iou 以腔和心肌并集为参照，空参照记 null，漏检记 0。cardiac26_summary.json 依 ED、ES 分组。全心只统计输出，未评估其准确度。ACDC 署名见 [原始引用](../tools/cv.yolo26s.cardiac/LICENSES/ACDC-CITATION.md)。

## 补充结果

- [三套权重组合](polyp_agreement.json) 中的三位编码依次代表 PolypGen、Kvasir-SEG 和 PolypDB。1 表示 IoU 至少为 0.50，0 表示未达到该条件。
- [AoP-SAM 同帧补测](aop_scaling.json) 列出 ViT-B、L、H 的输入边长、模型摘要、耗时、显存及 135 帧得分。与全量对照分开统计。
- [文件夹复验](folder_run.json) 记录中文路径下逐项实际调用的秒数和输出 SHA-256。基准耗时沿用初测数据。
