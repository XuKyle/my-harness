"""轻量日志器：模仿 log4j 的输出格式，自动带「文件:行号」。

格式：
    17:58:23.451 DEBUG  agent.py:88           发出的请求携带 2 条 message

开关：
    TRACE=0       关闭全部日志
    LOG_LEVEL=INFO 只看 INFO 及以上（DEBUG/INFO/WARN/ERROR）
"""
from __future__ import annotations

import inspect
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

ENABLED = os.getenv("TRACE", "1") != "0"
DEFAULT_LEVEL = os.getenv("LOG_LEVEL", "DEBUG").upper()
PREVIEW = 300

_LEVELS = {"DEBUG": 10, "INFO": 20, "WARN": 30, "ERROR": 40}
_SELF = Path(__file__).name
_WIDTH = 22  # 「文件:行号」列的宽度，对齐用


def _caller() -> str:
    """往上翻调用栈，跳过本文件的帧，返回第一个外部调用者的 file.py:line。"""
    frame = inspect.currentframe()
    frame = frame.f_back if frame else None
    while frame is not None:
        if Path(frame.f_code.co_filename).name != _SELF:
            return f"{Path(frame.f_code.co_filename).name}:{frame.f_lineno}"
        frame = frame.f_back
    return "?:0"


def log(level: str, message: str) -> None:
    if not ENABLED:
        return
    if _LEVELS.get(level, 0) < _LEVELS.get(DEFAULT_LEVEL, 0):
        return
    ts = datetime.now().strftime("%H:%M:%S.%f")[:-3]
    print(f"{ts} {level:<5} {_caller():<{_WIDTH}} {message}", flush=True)


def debug(message: str) -> None:
    log("DEBUG", message)


def info(message: str) -> None:
    log("INFO", message)


def warn(message: str) -> None:
    log("WARN", message)


def error(message: str) -> None:
    log("ERROR", message)


def clip(text: str) -> str:
    """多行文本压成缩进续行，太长就截断。"""
    text = text.replace("\n", "\n" + " " * (_WIDTH + 14))
    if len(text) <= PREVIEW:
        return text
    return text[:PREVIEW] + f"  …(共 {len(text)} 字符，已截断)"


def _body(message: str) -> None:
    """多行块：首行带定位，其余行缩进对齐。"""
    log("DEBUG", message)
    return None


def dump(messages: list[dict[str, Any]], title: str = "") -> None:
    """打印整个 messages。OpenAI 形状：content 是字符串，工具调用在 tool_calls 字段。"""
    if not ENABLED:
        return
    pad = " " * (_WIDTH + 14)
    log("DEBUG", f"messages 快照 · {title} · 共 {len(messages)} 条")
    for i, m in enumerate(messages):
        role = m.get("role")
        print(f"{pad}│ [{i}] role={role}")
        if m.get("tool_calls"):
            for tc in m["tool_calls"]:
                fn = tc["function"]
                print(f"{pad}│     tool_call id={tc['id']}")
                print(f"{pad}│       name={fn['name']}")
                print(f"{pad}│       args={fn['arguments']}")
        if role == "tool":
            print(f"{pad}│     tool_call_id={m.get('tool_call_id')}")
        content = m.get("content")
        if content:
            print(f"{pad}│     content: {clip(content)}")
        elif role == "assistant":
            print(f"{pad}│     content: (空)")
    print(f"{pad}└─", flush=True)


def dump_tool_schemas(tools: list[dict[str, Any]]) -> None:
    """打印发给模型的工具定义，确认模型「看得见什么」。"""
    if not ENABLED:
        return
    pad = " " * (_WIDTH + 14)
    log("DEBUG", f"发给模型的工具定义 · 共 {len(schemas)} 个")
    for s in schemas:
        fn = s["function"]
        print(f"{pad}│ {fn['name']}: {fn['description']}")
        print(f"{pad}│   params={json.dumps(fn['parameters'], ensure_ascii=False)}")
    print(f"{pad}└─", flush=True)
