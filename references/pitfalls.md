# 完整铁律 & 陷阱

> 从睡姿品类全流程中提炼的 12 条踩坑记录。

## 飞书 Bitable 陷阱

1. **Base 必须 `--as bot` 创建**：bot 创建自动授权团队负责人 full_access。`--as user` 创建无法 API 分享（错误码 1063003）
2. **URL 字段格式**：必须用 `{"link":"URL","text":"显示文字"}` 格式，不能直接写字符串。但要注意：如果字段类型是 text 而非 url，则直接传字符串
3. **datetime 字段**：API 写入需用 Unix 毫秒时间戳，不接受字符串
4. **按钮字段**：无法通过 CLI/API 创建，需在 App 内手动添加
5. **互动率用 plain number**：不用 formula 字段。formula 存在格式匹配问题（"计算结果和字段格式不匹配"），用 Python 预计算后写入 number 字段

## lark-cli 写入模式速查

| 场景 | 命令 | 注意 |
|------|------|------|
| 批量创建（相同 schema） | `+record-batch-create` | `{"fields":["A","B"],"rows":[[1,2]]}` |
| 逐条更新（不同值） | `+record-upsert` | `--record-id rec_xxx --json @file.json`，JSON 是顶层字段 map |
| 批量同值更新 | `+record-batch-update` | 所有记录应用同一个 patch |
| 上传附件 | `+record-upload-attachment` | `--field-id` 不是 `--field`，`--file` 必须相对路径 |
| 删除记录 | `+record-delete --yes` | 必须加 `--yes` 跳过确认 |

## 数据获取陷阱

6. **大输出陷阱**：Apify dataset 不用 `fields` 过滤会超 1MB 炸 JSON，始终指定字段列表
7. **playCount 始终为 0**：抖音不对外返回播放量，用收藏+推荐做代理
8. **中文同音词误匹配**：需在 Bitable 手动标记过滤

## lark-cli 路径陷阱

9. **相对路径**：`--json @file` 必须用相对路径，不能用 `/tmp/xxx.json` 绝对路径。建议 cwd 设在脚本目录
10. **batch-create 封面 URL**：过长或含特殊字符的封面 URL 导致 `invalid_request`。先写基础字段，封面通过 `+record-upload-attachment` 单独上传

## 封面/素材陷阱

11. **封面 CDN**：douyinpic.com 图片需 `Referer: https://www.douyin.com/` + 移动端 UA 才能下载
12. **音频链接过期**：音频 3-7 天过期，视频仅 2-6 小时。下载后立马上传飞书附件
