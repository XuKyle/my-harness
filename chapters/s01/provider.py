"""provider 层：只负责构造 OpenAI 兼容 client，不做任何消息形状翻译。

为什么不翻译：
    s01 的 agent.py 要能一眼对上官方 s01_agent_loop/code.py。
    任何中间形状转换，都会让「官方这行 = 你的这行」这个对照失真。
    官方用 Anthropic 协议，我们用 OpenAI 协议，差异只体现在协议本身：

        官方                                   这里
        ──────────────────────────────────────────────────────────────
        TOOLS = [{name, description,             TOOLS = [{type:"function",
                  input_schema}]                          function:{name, description, parameters}}]
        response.content (block 列表)            response.choices[0].message
        response.stop_reason == "tool_use"       finish_reason == "tool_calls"
        {"role":"assistant","content":blocks}    {"role":"assistant","content":...,"tool_calls":[...]}
        {"role":"user","content":[tool_result]}  {"role":"tool","tool_call_id":...,"content":...}

    骨架（while True / append assistant / 判断 / 执行 / append 结果）完全一致。
"""
from __future__ import annotations

import os

from openai import OpenAI


def build_client() -> tuple[OpenAI, str]:
    """构造 client 并返回 (client, model)。签名保持极薄，方便换任何兼容端点。"""
    model = os.getenv("MODEL")
    if not model:
        raise SystemExit("缺少 MODEL，先 cp .env.example .env")
    client = OpenAI(
        api_key=os.getenv("OPENAI_API_KEY") or "ollama",
        base_url=os.getenv("BASE_URL") or None,
    )
    return client, model
