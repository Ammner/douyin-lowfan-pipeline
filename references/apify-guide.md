# Apify 数据获取指南

## Actor 速查

| Actor | 用途 | 免费额度 |
|-------|------|---------|
| `zen-studio/douyin-search-scraper` | 关键词搜索 → 低粉筛选 | 10次/月 |
| `zen-studio/douyin-video-scraper` | 深度详情（56字段含 audioUrl/coverUrl/评论） | 按量计费 |

## 字段速查（douyin-search-scraper 输出）

- `authorMeta.name/followersCount`
- `statistics.diggCount/commentCount/shareCount/collectCount`
- `createTime/createDate`
- `text/url/hashtags/videoTags`
- `musicMeta.title`
- `videoMeta.cover` — 封面图 URL

**douyin-video-scraper 补充**：`audioUrl`（mp3 直链）、`coverUrl`（缩略图）、精确 `commentCount`

## CDN 时效陷阱

- `douyinvod.com` 视频链接：**2-6 小时**过期
- `douyinstatic.com` 音频/封面链接：**3-7 天**稳定
- 抓取后立即下载，不可存储 videoUrl 留待后用
- 过期后重新调用 Apify 获取新链接

## 下载封面图片

```bash
# 用完整浏览器头绕过 CDN
curl -sLo cover.webp \
  -H "User-Agent: Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15" \
  -H "Referer: https://www.douyin.com/" \
  -H "Accept: image/webp,image/*" \
  "$coverUrl"
```

## 上传到 Bitable 附件

```bash
lark-cli base +record-upload-attachment \
  --base-token YOUR_BASE_TOKEN --table-id tblN3AESeJscYZlJ \
  --record-id <rid> --field-id fldJ5wxuUe \
  --file cover.webp --as bot
```

## Cron 自动执行

```bash
# 每周一 9am CST 自动跑（UTC 1am）
0 1 * * 1 cd ~/agent-toolkit/scripts && python3 douyin_lowfan_pipeline.py \
  --keywords '品类关键词逗号分隔' --write >> /tmp/douyin_lowfan_cron.log 2>&1
```
