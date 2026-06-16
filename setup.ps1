#Requires -Version 5.1
<#
.SYNOPSIS
    抖音低粉爆款管道 — Windows 一键安装
.DESCRIPTION
    右键 "使用 PowerShell 运行" 即可安装。
.NOTES
    Created by 虹森 · Apache-2.0
    v1.0.0
#>

$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [Text.Encoding]::UTF8

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$InstallDir = "$env:USERPROFILE\.agent-toolkit\douyin-lowfan-pipeline"

Write-Host ""
Write-Host "════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "  抖音低粉爆款管道 — 安装程序" -ForegroundColor Cyan
Write-Host "  v1.0.0 · 虹森 · Apache-2.0" -ForegroundColor Cyan
Write-Host "════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""

# ── Step 1: 环境检测 ────────────────────────────────
Write-Host "[1/5] 检测环境..." -ForegroundColor Cyan

$pythonPath = Get-Command python -ErrorAction SilentlyContinue
if ($pythonPath) {
    $pyVer = python --version
    Write-Host "  [✓] Python: $pyVer"
} else {
    Write-Host "  [✗] Python 3.11+ 未安装"
    Write-Host "  请先安装: https://www.python.org/downloads/"
    exit 1
}

# ── Step 2: 安装依赖 ────────────────────────────────
Write-Host "[2/5] 安装 Python 依赖..." -ForegroundColor Cyan
pip install --user requests python-dotenv 2>$null
Write-Host "  [✓] 依赖已安装"

# ── Step 3: 部署文件 ────────────────────────────────
Write-Host "[3/5] 部署文件..." -ForegroundColor Cyan
New-Item -ItemType Directory -Force -Path "$InstallDir\scripts" | Out-Null
New-Item -ItemType Directory -Force -Path "$InstallDir\references" | Out-Null
Copy-Item "$ScriptDir\scripts\douyin_lowfan_pipeline.py" "$InstallDir\scripts\" -Force
Copy-Item "$ScriptDir\SKILL.md" "$InstallDir\" -Force
Copy-Item "$ScriptDir\references\*.md" "$InstallDir\references\" -Force
Write-Host "  [✓] 已部署到 $InstallDir"

# ── Step 4: 配置 API Key ────────────────────────────
Write-Host "[4/5] 配置 API Key..." -ForegroundColor Cyan
if ($env:APIFY_TOKEN) {
    Write-Host "  [✓] APIFY_TOKEN 已设置"
} else {
    Write-Host "  [○] 请设置环境变量: `$env:APIFY_TOKEN = 'your-key'"
    Write-Host "  [○] lark-cli 需要认证: lark-cli auth login"
}

# ── Step 5: 验证 ────────────────────────────────────
Write-Host "[5/5] 验证部署..." -ForegroundColor Cyan

$diag = 0; $total = 3
if (Test-Path "$InstallDir\scripts\douyin_lowfan_pipeline.py") { $diag++; Write-Host "  [✓] 脚本已部署" } else { Write-Host "  [✗] 脚本缺失" }
if (Test-Path "$InstallDir\SKILL.md") { $diag++; Write-Host "  [✓] SKILL.md 已部署" } else { Write-Host "  [✗] SKILL.md 缺失" }
if ((Get-ChildItem "$InstallDir\references" -Filter *.md | Measure-Object).Count -gt 0) { $diag++; Write-Host "  [✓] references/ 已部署" } else { Write-Host "  [✗] references/ 缺失" }

Write-Host ""
Write-Host "════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "  安装完成: $diag/$total 项通过" -ForegroundColor Green
Write-Host "  安装目录: $InstallDir" -ForegroundColor Cyan
Write-Host "════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""
Write-Host "使用方法:"
Write-Host "  python $InstallDir\scripts\douyin_lowfan_pipeline.py --keywords '品类词' --write"
Write-Host ""

exit 0
