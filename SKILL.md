---
name: douyin-lowfan-pipeline
description: 抖音低粉爆款发现全自动管道：搜索→筛选→飞书Bitable→分析→下载。适用于任何品类的内容灵感发现与爆款公式提取。
category: social-media
triggers:
  - 抖音低粉爆款
  - 抖音爆款发现
  - 抖音素材搜集
  - 低粉爆款管道
  - douyin low fan
  - 找抖音内容灵感
---

# 抖音低粉爆款发现全自动管道

> 🎯 **一句话**：搜关键词 → 自动筛出低粉爆款 → 写入飞书 Bitable → AI 分析爆款公式 → 一键下载素材。
>
> ⚡ **核心脚本**：`python3 scripts/douyin_lowfan_pipeline.py --keywords "品类词" --write`

---

## 管道架构

```
Apify Search → Python 筛选 → 飞书 Bitable → AI 分析 + 素材下载
```

---

## 低粉爆款筛选公式

```python
# 粉丝 < 10,000 且 点赞 > 1,000
low_fan_viral = [
    r for r in results
    if 0 < r['followers'] < 10000 and r['likes'] > 1000
]
# 按互动率排序：(点赞+评论+分享+收藏) / 粉丝数
```

**为什么用互动率不用绝对量**：100万粉 10万赞 ≠ 爆款（仅10%）；3000粉 3万赞 = 真爆款（1000%+）。低粉高互动率 = 内容本身有传播力，可复制性强。

---

## 快速使用

### 方案 A：Apify 搜索 → AI 筛选 → 飞书写入

1. 调用 Apify `douyin-search-scraper` 搜索关键词
2. 获取 dataset 数据（用 `fields` 过滤，只取必要字段）
3. Python 筛选低粉爆款
4. 通过 lark-cli 写入飞书 Bitable

详见 `references/apify-guide.md`。

### 方案 B：Python Pipeline 脚本

```bash
python3 scripts/douyin_lowfan_pipeline.py --keywords "品类词" --write
```

---

## 飞书 Bitable 4 张表

| 表名 | ID | 用途 |
|------|-----|------|
| 爆款视频库 | `tblN3AESeJscYZlJ` | 低粉爆款完整数据（24 列） |
| 爆款公式验证 | `tblsCnmwiFPAshYg` | 跨周期追踪公式验证 |
| 素材音频库 | `tblPC8YKSPZcbdG9` | 音频外链 + CDN 时效 |
| 下载素材库 | `tblNp1QDbdqIcLTO` | 附件实体文件 |

完整字段映射见 `references/bitable-schema.md`。

---

## 关键词策略

覆盖品类入口 + 场景入口 + 长尾精准词，5-8 个一组。详细策略和已验证词组见 `references/keyword-strategy.md`。

---

## 深度分析

管道写入后，按五维模型（视频结构/脚本话术/音乐音效/黄金开头/产品植入）+ 五派账号分类分析。完整工作流见 `references/analysis-workflow.md`。

---

## 核心铁律（Top 5）

1. **Base 必须 `--as bot` 创建**：否则无法 API 分享
2. **Apify dataset 必须用 `fields` 过滤**：否则超 1MB 炸 JSON
3. **lark-cli `--json @file` 必须相对路径**：不能用绝对路径
4. **封面 CDN 需 Referer + 移动端 UA** 才能下载
5. **互动率用 plain number 不用 formula**：formula 在 Bitable 中有格式匹配问题

完整 12 条铁律 + lark-cli 命令速查见 `references/pitfalls.md`。

---

## 已验证案例

### 儿童助眠：虫儿飞三层叠加（5★ 可复制）

```
虫儿飞纯音乐 + 长嘘声 + 流水声白噪音
```

4+ 账号独立验证，粉丝 3K-15K 均获赞 2-12 万。品牌化方向：虫儿飞睡眠工坊。

### 睡姿/头型：萌娃IP展示（互动率 196x）

145 粉获 4894 赞，776 粉获 7.4 万赞。睡圆头 = 最大商业机会（搜索量 64.2 亿次）。深度分析见 `references/sleep-position-analysis.md`。

---

## 依赖

- 环境变量 `APIFY_TOKEN`（Apify API key）
- `lark-cli` 已认证（bot + user）
- Python 3.11+

---

## 参考文件

- `references/bitable-schema.md` — 表结构 SSOT（字段名/ID/类型）
- `references/analysis-model.md` — 五维 AI 分析模型
- `references/analysis-workflow.md` — 深度分析工作流 + 五派分类
- `references/keyword-strategy.md` — 关键词策略 + 已验证词组
- `references/apify-guide.md` — Apify 数据获取 + CDN 陷阱 + 封面下载
- `references/pitfalls.md` — 完整 12 条铁律 + lark-cli 命令速查
- `references/sleep-position-analysis.md` — 睡姿品类深度案例
