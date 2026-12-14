#!/usr/bin/env bash
# s01 冒烟测试：走一遍真实 agent loop，验证 tool_call 配对没写错
set -euo pipefail
cd "$(dirname "$0")"
set -a; source .env; set +a
printf '只查看 s01 目录，列出其中的 .py 文件（不要递归查 .venv）\n' | uv run s01/agent.py
