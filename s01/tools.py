"""s01 工具层：只有一个 bash。

注意 TOOLS 的写法：官方用 Anthropic 的 input_schema，这里用 OpenAI 的
function.parameters —— 形状不同，语义一一对应：

    官方  {"name": ..., "description": ..., "input_schema": {...}}
    这里  {"type": "function", "function": {"name":..., "description":..., "parameters": {...}}}

刻意不写 dispatch 表 —— 那是 s02 才出现的机制。
s01 就该是「一个工具、一个函数」，让你先感受到「只有 bash 有多丑」。
"""
from __future__ import annotations

import os
import subprocess
from typing import Any

TIMEOUT_SECONDS = 120

# 官方 s01 的粗暴黑名单：纯字符串匹配，只是教学 demo 的兜底。
# s03 会用真正的权限系统替换它 —— 现在别花时间改进这个列表。
DANGEROUS = ["rm -rf /", "sudo", "shutdown", "reboot", "> /dev/"]

TOOLS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "bash",
            "description": "Run a shell command.",
            "parameters": {
                "type": "object",
                "properties": {"command": {"type": "string"}},
                "required": ["command"],
            },
        },
    }
]


def run_bash(command: str) -> str:
    if any(d in command for d in DANGEROUS):
        return "Error: Dangerous command blocked"
    try:
        r = subprocess.run(
            command,
            shell=True,
            cwd=os.getcwd(),
            capture_output=True,
            text=True,
            errors="replace",
            timeout=TIMEOUT_SECONDS,
        )
        out = (r.stdout + r.stderr).strip()
        return out[:50000] if out else "(no output)"
    except subprocess.TimeoutExpired:
        return f"Error: Timeout ({TIMEOUT_SECONDS}s)"
    except (FileNotFoundError, OSError) as e:
        return f"Error: {e}"
