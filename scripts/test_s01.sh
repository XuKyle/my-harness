#!/usr/bin/env bash
# s01 冒烟测试：走一遍真实 agent loop，验证 tool_call 配对没写错
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
set -a; source .env; set +a
printf '只查看 chapters/s01 目录，列出其中的 .py 文件（不要递归查 .venv）\n' \
  | uv run chapters/s01/agent.py
