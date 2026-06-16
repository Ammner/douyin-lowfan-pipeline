# Bitable 表结构 SSOT

## Base: YOUR_BASE_TOKEN_HERE

### 表1：爆款视频库 (tblN3AESeJscYZlJ)

| 字段名 | 类型 | 字段ID | 说明 |
|--------|------|--------|------|
| 标题 | text | fldi1N0DoZ | 主键，从内容简介截取 |
| 作者 | text | fldUluGwDk | 抖音作者名 |
| 粉丝数 | number | fldbwEOxJ7 | precision:0, thousands |
| 点赞 | number | fldT4zWYot | precision:0, thousands |
| 评论 | number | fld3MpvBV1 | precision:0, thousands |
| 分享 | number | fldl13GA9B | precision:0, thousands |
| 收藏 | number | fldIhIb9on | precision:0, thousands |
| 互动率 | number | fldGBgW7AA | precision:1, pipeline计算 |
| 音乐风格 | text | fldvNlKbGC | 自动分类 |
| 核心公式 | text | fld3iMkbnN | 爆款公式标签 |
| 视频链接 | text(url) | fldeNzaqti | 抖音原视频 |
| 内容简介 | text | flderDpDlv | 原文案 |
| 搜索关键词 | text | fldv716RS7 | 搜索用词 |
| 发布时间 | datetime | fldGBsKm2b | yyyy-MM-dd HH:mm |
| 封面图片 | attachment | fldJ5wxuUe | WebP缩略图 |
| 下载音频 | text(url) | fldyH041hW | mp3直链 |
| 下载视频 | text(url) | fldLxzoH1u | 抖音页面 |
| 视频结构分析 | text | fld5zlbUP9 | AI分析 |
| 脚本话术 | text | fldkziw17j | AI分析 |
| 音乐音效 | text | fldckeqrLL | AI分析 |
| 黄金开头 | text | fldeS4CMsu | AI分析 |
| 产品植入建议 | text | fldf8O1Mni | AI分析 |
| 商业洞察 | text | fldf2VlOee | AI分析 |

### 表2：爆款公式验证 (tblsCnmwiFPAshYg)

| 字段名 | 类型 | 字段ID |
|--------|------|--------|
| ID | auto_number | flduFJey07 |
| 公式名称 | text | fldaDUrSGi |
| 验证账号数 | number | fldfgtjMV5 |
| 验证视频数 | number | flde1i58Ni |
| 最早验证日期 | datetime | flda7uYfHx |
| 最新验证日期 | datetime | fld8lFhch4 |
| 累计点赞 | number | fldJjAkRYf |
| 可复制性评分 | number(rating) | fld660Q1E5 |
| 备注 | text | fldQPNeJHC |

### 表3：素材音频库 (tblPC8YKSPZcbdG9)

| 字段名 | 类型 | 字段ID |
|--------|------|--------|
| ID | auto_number | fldqv0Iv3N |
| 文件名 | text | fld3kapBVn |
| 关联视频链接 | text(url) | fldqxYbomk |
| 音频外链 | text(url) | fldraxuqKd |
| 下载状态 | select | fldHOqKj9y |
| CDN过期时间 | datetime | fldkfqlFZF |
| 下载日期 | datetime | fldq8xnj53 |

### 表4：下载素材库 (tblNp1QDbdqIcLTO)

| 字段名 | 类型 | 字段ID |
|--------|------|--------|
| ID | auto_number | fldBR0ulv3 |
| 素材名称 | text | fldFwwj7gy |
| 关联视频链接 | text(url) | fldHQLUiyz |
| 素材类型 | select | fldc9osKxu |
| 文件 | attachment | fld8ah0jQL |
| 下载日期 | datetime | fldoz3Ueam |
| 备注 | text | fldRAV7U2G |
