# cv.aopsam.aop_seg 资源

**项目交付版需另取资源。** 请先核对本工具 LICENSES 和上游使用条件。

Zenodo 标注 CC BY 4.0，无需申请。权重可按署名要求使用；代码许可独立判断。

Zenodo 原始 MD5 c409b969107bac8ee90b94618c47a983 已核验。下载[固定版本源码](https://github.com/maskoffs/AoP-SAM/archive/1b7c30d01b4e92ec6c52e0521a7128e6317b605b.zip)并解压。导入程序只取 vit-b 目录中摘要匹配的 15 个文件，放入 vendor/。无须另取基础 SAM。
- [下载 aopsam_vit_b.pth](https://zenodo.org/api/records/15509422/files/aopsam_vit_b.pth/content) → weights/aopsam_vit_b.pth，612,429,450 字节，SHA-256 `f161e1d385e02124fb6173374c66b2b6e294c1f5a6fce7b19a9a8d634517383c`。

按上述来源获取文件后，用项目根目录的 prepare_resources.py 校验和导入。推理过程不联网。
