# 抖音低粉爆款发现全自动管道 v1.0.0

> 🎯 搜关键词 → 自动筛出低粉爆款 → 写入飞书 Bitable → AI 分析爆款公式 → 一键下载素材

## 一句话

你出关键词，它出结构化爆款素材库。适合内容创作者、电商运营、品牌团队找抖音爆款灵感。

## 为什么是「低粉爆款」？

- 100 万粉账号 10 万赞 = 粉丝基数效应
- 3000 粉账号 3 万赞 = **真正爆款**（互动率 1000%+）
- 低粉高互动 = 内容本身有传播力，你也能复制

## 快速开始

1. 阅读 [`上手指南.md`](./上手指南.md)（5 分钟）
2. 阅读 [`完整指南.html`](./完整指南.html)（浏览器打开）
3. Mac 双击 `setup.command` / Windows 右键运行 `setup.ps1`
4. 告诉 AI 你的品类关键词 → 自动开始

## 包内容

```
douyin-lowfan-pipeline/
├── SKILL.md                    ← 完整工作流 + 架构 + 筛选公式
├── 上手指南.md                 ← 5 分钟快速入门
├── 完整指南.html               ← 自包含浏览器指南
├── README.md                   ← 本文件
├── CHANGELOG.md                ← 版本记录
├── setup.command               ← Mac 一键安装
├── setup.ps1                   ← Windows 一键安装
├── references/
│   ├── bitable-schema.md       ← 飞书表结构（字段名/ID/类型映射）
│   ├── analysis-model.md       ← 五维分析模型 + 账号分类
│   ├── analysis-workflow.md    ← 深度分析工作流 + 五派分类
│   ├── keyword-strategy.md     ← 关键词策略 + 已验证词组
│   ├── apify-guide.md          ← Apify 数据获取 + CDN 陷阱 + 下载指南
│   ├── pitfalls.md             ← 完整 12 条铁律 + 命令速查
│   └── sleep-position-analysis.md ← 睡姿品类深度分析案例
└── scripts/
    └── douyin_lowfan_pipeline.py ← Python 管道脚本
```

## 已验证品类

| 品类 | 入库数 | 最强公式 | 互动率天花板 |
|------|--------|----------|-------------|
| 儿童助眠 | 20 条 | 虫儿飞三层叠加 | 228x |
| 睡姿/头型 | 8 条 | 萌娃IP展示 | 196x |

## 依赖

- Apify 账号（免费 10 次/月）
- 飞书多维表格
- Python 3.11+

## 许可

Apache-2.0 © 虹森
