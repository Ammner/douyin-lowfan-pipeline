#!/bin/bash
# ============================================================
# 抖音低粉爆款管道 — Mac 一键安装
# Created by 虹森 · Apache-2.0
# ============================================================
# 双击 .command 文件即可运行
# ============================================================

set -e

RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; CYAN='\033[0;36m'; NC='\033[0m'
PASS="[${GREEN}✓${NC}]"; FAIL="[${RED}✗${NC}]"; WARN="[${YELLOW}○${NC}]"

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
INSTALL_DIR="$HOME/.agent-toolkit/douyin-lowfan-pipeline"

echo ""
echo -e "${CYAN}════════════════════════════════════════${NC}"
echo -e "${CYAN}  抖音低粉爆款管道 — 安装程序${NC}"
echo -e "${CYAN}  v1.0.0 · 虹森 · Apache-2.0${NC}"
echo -e "${CYAN}════════════════════════════════════════${NC}"
echo ""

# ── Step 1: 环境检测 ────────────────────────────────
echo -e "${CYAN}[1/5] 检测环境...${NC}"

if command -v python3 &>/dev/null; then
    echo -e "  $PASS Python: $(python3 --version)"
else
    echo -e "  $FAIL Python 3.11+ 未安装"
    echo "  请先安装: https://www.python.org/downloads/"
    exit 1
fi

if command -v pip3 &>/dev/null; then
    echo -e "  $PASS pip3: $(pip3 --version | cut -d' ' -f2)"
else
    echo -e "  $WARN pip3 未检测到"
fi

# ── Step 2: 安装依赖 ────────────────────────────────
echo -e "${CYAN}[2/5] 安装 Python 依赖...${NC}"
pip3 install --user requests python-dotenv 2>/dev/null && echo -e "  $PASS 依赖已安装" || echo -e "  $WARN 请手动 pip3 install requests python-dotenv"

# ── Step 3: 部署文件 ────────────────────────────────
echo -e "${CYAN}[3/5] 部署文件...${NC}"
mkdir -p "$INSTALL_DIR/scripts" "$INSTALL_DIR/references"
cp "$SCRIPT_DIR/scripts/douyin_lowfan_pipeline.py" "$INSTALL_DIR/scripts/"
cp "$SCRIPT_DIR/SKILL.md" "$INSTALL_DIR/"
cp "$SCRIPT_DIR/references/"*.md "$INSTALL_DIR/references/"
echo -e "  $PASS 已部署到 $INSTALL_DIR"

# ── Step 4: 配置 API Key ────────────────────────────
echo -e "${CYAN}[4/5] 配置 API Key...${NC}"
if [ -n "$APIFY_TOKEN" ]; then
    echo -e "  $PASS APIFY_TOKEN 已设置"
else
    echo -e "  $WARN 请设置环境变量: export APIFY_TOKEN=your-apify-key"
    echo -e "  $WARN lark-cli 需要认证: lark-cli auth login"
fi

# ── Step 5: 验证 ────────────────────────────────────
echo -e "${CYAN}[5/5] 验证部署...${NC}"

DIAG=0; TOTAL=3
[ -f "$INSTALL_DIR/scripts/douyin_lowfan_pipeline.py" ] && ((DIAG++)) && echo -e "  $PASS 脚本已部署" || echo -e "  $FAIL 脚本缺失"
[ -f "$INSTALL_DIR/SKILL.md" ] && ((DIAG++)) && echo -e "  $PASS SKILL.md 已部署" || echo -e "  $FAIL SKILL.md 缺失"
[ -d "$INSTALL_DIR/references" ] && [ "$(ls -A "$INSTALL_DIR/references" 2>/dev/null)" ] && ((DIAG++)) && echo -e "  $PASS references/ 已部署" || echo -e "  $FAIL references/ 缺失"

echo ""
echo -e "${CYAN}════════════════════════════════════════${NC}"
echo -e "  安装完成: ${GREEN}${DIAG}/${TOTAL}${NC} 项通过"
echo -e "  安装目录: ${CYAN}$INSTALL_DIR${NC}"
echo -e "${CYAN}════════════════════════════════════════${NC}"
echo ""
echo "使用方法:"
echo "  python3 $INSTALL_DIR/scripts/douyin_lowfan_pipeline.py --keywords '品类词' --write"
echo ""
echo "或直接在 AI agent 对话中说:"
echo "  \"帮我找抖音上「睡姿纠正」品类的低粉爆款\""
echo ""

exit 0
