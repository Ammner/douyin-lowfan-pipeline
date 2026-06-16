#!/usr/bin/env python3
"""
抖音低粉爆款发现 → 飞书 Bitable 全自动管道

用法：
  # 完整管道（搜索 → 筛选 → 写入 Bitable）
  python3 douyin_lowfan_pipeline.py --keywords "宝宝哄睡音乐,婴儿白噪音" --write

  # 仅搜索 + 预览（不写入）
  python3 douyin_lowfan_pipeline.py --keywords "儿童助眠音乐,母婴哄睡"

  # 从已有 dataset ID 写入
  python3 douyin_lowfan_pipeline.py --dataset-id abc123 --write

依赖：
  - 环境变量 APIFY_TOKEN
  - lark-cli 已认证
"""

import os, sys, json, time, argparse, hashlib
from datetime import datetime, timezone, timedelta
from collections import Counter
import subprocess

TZ = timezone(timedelta(hours=8))  # UTC+8

# ── Bitable 配置 ──
BASE_TOKEN = "YOUR_BASE_TOKEN_HERE"
TABLE_VIDEOS = "tblN3AESeJscYZlJ"   # 爆款视频库
TABLE_FORMULAS = "tblsCnmwiFPAshYg"  # 爆款公式验证

# 爆款视频库 字段映射（field_id → field_name）
VIDEO_FIELDS = {
    "fldiZGLEHf": "作者",
    "fldzGUNMNB": "粉丝数",
    "fldAE3CmPN": "点赞",
    "fldSr7OXKX": "评论",
    "fldgxsYvmd": "分享",
    "fldQEAEqBJ": "收藏",
    "fldQr1rThj": "音乐风格",
    "fldBWXA0dt": "核心公式",
    "fldDezTeVg": "视频链接",
    "fldfDEeOuf": "内容简介",
    "fldOKQO46t": "搜索关键词",
    "fldtcs84VX": "抓取日期",
}

APIFY_BASE = "https://api.apify.com/v2"
ACTOR_SEARCH = "zen-studio/douyin-search-scraper"

# ── 低粉爆款筛选参数 ──
MAX_FOLLOWERS = 10_000   # 粉丝上限
MIN_LIKES = 1_000        # 点赞下限


def apify_headers():
    token = os.environ.get("APIFY_TOKEN", "")
    if not token:
        sys.exit("❌ APIFY_TOKEN 环境变量未设置")
    return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}


def call_apify_api(method, path, data=None, params=None):
    """通用 Apify API 调用"""
    import urllib.request, urllib.error

    url = f"{APIFY_BASE}{path}"
    headers = apify_headers()

    if data is not None:
        body = json.dumps(data).encode()
    else:
        body = None

    if params:
        qs = "&".join(f"{k}={v}" for k, v in params.items())
        url += f"?{qs}"

    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode() if e.fp else ""
        sys.exit(f"❌ Apify API 错误 {e.code}: {body}")


def start_search(keywords, max_results=200, publish_time="half_year"):
    """启动 Apify 搜索 Actor，返回 run_id"""
    print(f"🔍 开始搜索: {keywords}")

    payload = {
        "keywords": [k.strip() for k in keywords.split(",") if k.strip()],
        "maxResultsPerQuery": max_results,
        "sort": "most_liked",
        "publishTime": publish_time,
    }

    result = call_apify_api("POST", f"/acts/{ACTOR_SEARCH}/runs", data=payload)
    run_id = result["data"]["id"]
    dataset_id = result["data"]["defaultDatasetId"]
    print(f"✅ Actor 已启动: run_id={run_id} dataset={dataset_id}")
    return run_id, dataset_id


def wait_for_run(run_id, poll_interval=30, max_wait=600):
    """等待 Apify run 完成"""
    print(f"⏳ 等待 run 完成 (最多 {max_wait}s)...")
    start = time.time()
    while time.time() - start < max_wait:
        result = call_apify_api("GET", f"/acts/{ACTOR_SEARCH}/runs/{run_id}")
        status = result["data"]["status"]
        print(f"   状态: {status} ({int(time.time() - start)}s)")
        if status == "SUCCEEDED":
            print("✅ Run 完成")
            return True
        if status in ("FAILED", "ABORTED", "TIMED-OUT"):
            sys.exit(f"❌ Run 失败: {status}")
        time.sleep(poll_interval)
    sys.exit("❌ 超时，Run 未在时限内完成")


def fetch_dataset(dataset_id, limit=500):
    """获取 dataset 数据（只取必要字段）"""
    fields = "id,searchKeyword,authorMeta.name,authorMeta.followersCount," \
             "statistics.diggCount,statistics.commentCount,statistics.shareCount," \
             "statistics.collectCount,text,url,createDate,hashtags,musicMeta.title"
    url = f"{APIFY_BASE}/datasets/{dataset_id}/items?format=json&limit={limit}&clean=true&fields={fields}"
    result = call_apify_api("GET", f"/datasets/{dataset_id}/items", params={
        "format": "json", "limit": str(limit), "clean": "true", "fields": fields
    })
    # Apify API returns array directly for /items endpoint
    import urllib.request
    headers = apify_headers()
    full_url = f"{url}"
    req = urllib.request.Request(full_url, headers=headers)
    with urllib.request.urlopen(req, timeout=120) as resp:
        items = json.loads(resp.read().decode())
    return items


def filter_lowfan(items, max_followers=MAX_FOLLOWERS, min_likes=MIN_LIKES):
    """低粉爆款筛选"""
    results = []
    for item in items:
        author = item.get("authorMeta", {}) or {}
        stats = item.get("statistics", {}) or {}

        followers = author.get("followersCount", 0) or 0
        likes = stats.get("diggCount", 0) or 0

        if 0 < followers <= max_followers and likes >= min_likes:
            total_engage = likes + (stats.get("commentCount", 0) or 0) + \
                          (stats.get("shareCount", 0) or 0) + (stats.get("collectCount", 0) or 0)
            eng_rate = round(total_engage / followers * 100, 1) if followers > 0 else 0

            results.append({
                "author": author.get("name", "") or "",
                "followers": followers,
                "likes": likes,
                "comments": stats.get("commentCount", 0) or 0,
                "shares": stats.get("shareCount", 0) or 0,
                "collects": stats.get("collectCount", 0) or 0,
                "eng_rate": eng_rate,
                "text": item.get("text", "") or "",
                "url": item.get("url", "") or "",
                "search_keyword": item.get("searchKeyword", "") or "",
                "hashtags": [h.get("name", "") for h in (item.get("hashtags", []) or [])],
                "music_title": (item.get("musicMeta", {}) or {}).get("title", ""),
                "create_date": item.get("createDate", "") or "",
            })

    # 按互动率排序
    results.sort(key=lambda x: x["eng_rate"], reverse=True)
    return results


def extract_formula(items):
    """从 hashtags + text 提取核心公式关键词"""
    formulas = []
    for h in items.get("hashtags", []) or []:
        name = h.get("name", "")
        if len(name) >= 4:
            formulas.append(name)
    text = items.get("text", "") or ""
    if "合集" in text:
        formulas.append("合集模式")
    if "白噪音" in text:
        formulas.append("白噪音")
    if "纯音乐" in text:
        formulas.append("纯音乐")
    return "、".join(formulas[:4]) if formulas else ""


def extract_style(items):
    """提取音乐风格"""
    text = (items.get("text", "") or "").lower()
    music = ((items.get("musicMeta", {}) or {}).get("title", "") or "").lower()
    combined = text + " " + music

    style_hints = []
    if any(w in combined for w in ["白噪音", "白噪声"]):
        style_hints.append("白噪音")
    if any(w in combined for w in ["摇篮曲", "lullaby"]):
        style_hints.append("摇篮曲")
    if any(w in combined for w in ["儿歌"]):
        style_hints.append("儿歌")
    if any(w in combined for w in ["钢琴"]):
        style_hints.append("钢琴")
    if any(w in combined for w in ["流水", "溪水", "山间", "瀑布"]):
        style_hints.append("自然流水")
    if any(w in combined for w in ["暴雨", "雨声", "雨夜", "下雨"]):
        style_hints.append("雨声")
    if any(w in combined for w in ["嘘声", "shush"]):
        style_hints.append("嘘声")
    if any(w in combined for w in ["心跳"]):
        style_hints.append("心跳")
    if any(w in combined for w in ["佛歌", "大悲咒", "佛经"]):
        style_hints.append("佛系另类")
    if any(w in combined for w in ["虫儿飞"]):
        style_hints.append("虫儿飞公式")
    if any(w in combined for w in ["合集", "首"]):
        style_hints.append("合集盘点")

    return "、".join(style_hints[:3]) if style_hints else "其他"


def build_batch_records(results, today_str):
    """构建 Bitable 批量写入的 rows"""
    # fields 顺序与 VIDEO_FIELDS 一致
    field_names = [
        "作者", "粉丝数", "点赞", "评论", "分享", "收藏",
        "音乐风格", "核心公式", "视频链接", "内容简介", "搜索关键词", "抓取日期"
    ]

    rows = []
    for i, r in enumerate(results, 1):
        # 构建核心公式字符串
        formula_text = ""
        if any(w in r["text"] for w in ["虫儿飞"]):
            formula_text += "虫儿飞公式"
        if any(w in r["text"] for w in ["嘘声", "嘶嘶"]):
            formula_text += "+嘘声" if formula_text else "嘘声"
        if any(w in r["text"] for w in ["流水", "白噪音", "雨声"]):
            formula_text += "+白噪音"
        if any(w in r["text"] for w in ["合集", "首全网", "首公认"]):
            formula_text = "合集模式" if not formula_text else formula_text + "+合集"
        if not formula_text:
            # 从 hashtags 提取
            tags = [h for h in r["hashtags"] if len(h) >= 3]
            formula_text = "、".join(tags[:2]) if tags else "未分类"

        row = [
            r["author"],               # 作者
            r["followers"],            # 粉丝数
            r["likes"],                # 点赞
            r["comments"],             # 评论
            r["shares"],               # 分享
            r["collects"],             # 收藏
            extract_style(r),          # 音乐风格
            formula_text,              # 核心公式
            r["url"],                  # 视频链接
            r["text"][:200],           # 内容简介（截断）
            r["search_keyword"],       # 搜索关键词
            today_str,                 # 抓取日期
        ]
        rows.append(row)

    return field_names, rows


def write_to_bitable(field_names, rows, table_id=TABLE_VIDEOS):
    """通过 lark-cli base +record-batch-create 写入飞书"""
    if not rows:
        print("⚠️  无数据可写入")
        return False

    # 分批，每批最多 200 条
    batch_size = 200
    total_written = 0

    for i in range(0, len(rows), batch_size):
        batch = rows[i:i + batch_size]
        batch_json = json.dumps({"fields": field_names, "rows": batch}, ensure_ascii=False)

        # 写入临时文件避免命令行长度限制
        tmpfile = f"/tmp/douyin_batch_{i}.json"
        with open(tmpfile, "w") as f:
            f.write(batch_json)

        cmd = [
            "lark-cli", "base", "+record-batch-create",
            "--base-token", BASE_TOKEN,
            "--table-id", table_id,
            "--json", f"@{tmpfile}",
            "--as", "user"
        ]

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if result.returncode != 0:
            print(f"❌ 写入批次 {i} 失败: {result.stderr[:300]}")
            return False

        resp = json.loads(result.stdout) if result.stdout.strip() else {}
        if resp.get("ok"):
            count = len(resp.get("data", {}).get("record_id_list", []))
            total_written += count
            print(f"   批次 {i // batch_size + 1}: ✅ 写入 {count} 条")

        os.remove(tmpfile)

    print(f"✅ 共写入 {total_written} 条记录到飞书 Bitable")
    return True


def print_preview(results, top_n=20):
    """终端预览输出"""
    print(f"\n{'='*70}")
    print(f"  低粉爆款 TOP {min(top_n, len(results))} 预览")
    print(f"{'='*70}")
    print(f"{'#':>3} {'互动率':>7} {'作者':<12} {'粉丝':>7} {'点赞':>8} {'核心公式'}")
    print(f"{'-'*70}")

    for i, r in enumerate(results[:top_n], 1):
        formula = ""
        if "虫儿飞" in r["text"]:
            formula = "虫儿飞公式"
        elif "合集" in r["text"]:
            formula = "合集模式"
        elif "白噪音" in r["text"]:
            formula = "白噪音"
        else:
            tags = [h for h in r["hashtags"] if len(h) >= 3]
            formula = tags[0] if tags else ""

        print(f"{i:>3} {r['eng_rate']:>6.0f}% {r['author']:<12} {r['followers']:>7,} {r['likes']:>8,} {formula}")

    print(f"\n 共 {len(results)} 条低粉爆款")


def main():
    parser = argparse.ArgumentParser(description="抖音低粉爆款发现 → 飞书 Bitable")
    parser.add_argument("--keywords", help="搜索关键词（逗号分隔）")
    parser.add_argument("--dataset-id", help="使用已有 Apify dataset ID（跳过搜索）")
    parser.add_argument("--write", action="store_true", help="写入飞书 Bitable")
    parser.add_argument("--max-results", type=int, default=200, help="每关键词最大结果数")
    parser.add_argument("--publish-time", default="half_year",
                       choices=["one_day", "one_week", "half_year", "unlimited"])
    parser.add_argument("--followers-max", type=int, default=MAX_FOLLOWERS)
    parser.add_argument("--likes-min", type=int, default=MIN_LIKES)
    args = parser.parse_args()

    max_followers = args.followers_max
    min_likes = args.likes_min

    today_str = datetime.now(TZ).strftime("%Y-%m-%d")

    # 步骤 1: 获取数据
    if args.dataset_id:
        print(f"📂 使用已有 dataset: {args.dataset_id}")
        items = fetch_dataset(args.dataset_id, limit=args.max_results * 10)
    elif args.keywords:
        run_id, dataset_id = start_search(args.keywords, args.max_results, args.publish_time)
        wait_for_run(run_id)
        items = fetch_dataset(dataset_id, limit=args.max_results * 10)
    else:
        sys.exit("❌ 需要 --keywords 或 --dataset-id")

    print(f"📊 搜索返回 {len(items)} 条")

    # 步骤 2: 低粉爆款筛选
    results = filter_lowfan(items, max_followers, min_likes)
    print(f"🎯 低粉爆款筛选后: {len(results)} 条 (粉丝<{max_followers}, 赞≥{min_likes})")

    # 步骤 3: 预览
    print_preview(results)

    # 步骤 4: 写入 Bitable
    if args.write and results:
        field_names, rows = build_batch_records(results, today_str)
        write_to_bitable(field_names, rows)
        print(f"\n📎 飞书 Base: https://my.feishu.cn/base/{BASE_TOKEN}")

    # 步骤 5: 输出 JSON（供下游消费）
    output_path = f"/tmp/douyin_lowfan_{today_str}.json"
    with open(output_path, "w") as f:
        json.dump(results, f, ensure_ascii=False, indent=1)
    print(f"📄 完整数据: {output_path}")


if __name__ == "__main__":
    main()
