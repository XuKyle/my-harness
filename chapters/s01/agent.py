"""s01 — Agent Loop

    while True:
        response = LLM(messages, tools)
        if response contains no tool_call:
            break
        execute tools
        append results

    +----------+      +-------+      +---------+
    |   User   | ---> |  LLM  | ---> |  Tool   |
    |  prompt  |      |       |      | execute |
    +----------+      +---+---+      +----+----+
                          ^               |
                          |  tool result  |
                          +---------------+

与官方 s01_agent_loop/code.py 的逐行对照：

    官方 (Anthropic)                          这里 (OpenAI)
    ─────────────────────────────────────────────────────────────────────
    client.messages.create(                    client.chat.completions.create(
        model, system=SYSTEM,                      model,
        messages, tools, max_tokens)               messages=[system] + messages,
                                                   tools, max_tokens)
    messages.append({"role":"assistant",       messages.append(assistant 的 dict)
                     "content": response.content})
    [b for b in response.content               message.tool_calls or []
     if b.type == "tool_use"]                   ← 语义完全相同
    if not tool_calls: return                  if not tool_calls: return
    results = []                               results = []
    for block in tool_calls:                   for call in tool_calls:
        run_bash(...)                              run_bash(...)
        results.append(tool_result)                results.append(tool msg)
    messages.append({"role":"user",            messages.extend(results)
                     "content": results})

骨架、顺序、意图完全一致。协议差异只在字段名和「结果放 user 还是 role=tool」。

刻意差异只有两处：
    1. 入口多支持「命令行带参数」「管道」（IDE 里也能跑）；
    2. 用 tracer 打日志（官方用 print），外加一个可选的 MAX_TURNS 兜底。
"""
from __future__ import annotations

import json
import os
import sys

import tracer
from provider import build_client
from tools import TOOLS, run_bash

client, MODEL = build_client()

MAX_TOKENS = 8000
# 官方是 while True 无上限。默认 0 = 与官方一致；设 MAX_TURNS=20 可防本地小模型死循环。
MAX_TURNS = int(os.getenv("MAX_TURNS", "0"))

SYSTEM = (
    f"You are a coding agent at {os.getcwd()}. "
    "Environment: Unix-like; the bash tool runs the system shell. "
    "Use bash to solve tasks. Act, don't explain."
)


def agent_loop(messages: list) -> None:
    turn = 0
    while True:
        turn += 1
        if MAX_TURNS and turn > MAX_TURNS:          # ← 唯一新增，删掉两行即与官方一致
            tracer.warn(f"达到 MAX_TURNS={MAX_TURNS}，强制停止")
            return

        # response = client.messages.create(model=MODEL, system=SYSTEM, messages=messages,
        #                                   tools=TOOLS, max_tokens=MAX_TOKENS)
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": SYSTEM}] + messages,
            tools=TOOLS,
            max_tokens=MAX_TOKENS,
            temperature=0,
        )
        message = response.choices[0].message

        # 追加 assistant 轮次
        messages.append(_as_dict(message))

        # 模型没有调工具，说明说完了
        # 官方: [b for b in response.content if b.type == "tool_use"]
        tool_calls = message.tool_calls or []
        if not tool_calls:
            return

        # 执行每个工具调用，收集结果
        results = []
        for call in tool_calls:
            command = json.loads(call.function.arguments or "{}").get("command", "")
            tracer.debug(f"$ {command}")
            output = run_bash(command)
            tracer.debug(output[:200])
            results.append(
                {
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": output,
                }
            )

        # 把结果喂回去，循环继续
        messages.extend(results)
        tracer.dump(messages, f"turn {turn} 结果回喂后")


def _as_dict(message) -> dict:
    """SDK 对象 -> 可回传的 dict。官方能直接 append response.content，
    是因为 Anthropic SDK 的 content block 本身就是可序列化的；OpenAI SDK
    的 message 对象不行，所以这一步没法省，但它是纯字段搬运，不含逻辑。
    """
    out: dict = {"role": "assistant", "content": message.content or ""}
    if message.tool_calls:
        out["tool_calls"] = [
            {
                "id": tc.id,
                "type": "function",
                "function": {"name": tc.function.name, "arguments": tc.function.arguments},
            }
            for tc in message.tool_calls
        ]
    return out


# -- 入口 ----------------------------------------------------------------

def run_task(task: str, history: list) -> None:
    history.append({"role": "user", "content": task})
    tracer.info(f"▶ 用户输入: {task}")
    agent_loop(history)
    # 官方: 循环返回后 messages[-1] 就是最终 assistant 消息
    print(history[-1]["content"])
    print()


def main() -> None:
    tracer.info(f"model={MODEL}")

    arg_task = " ".join(sys.argv[1:]).strip()
    if arg_task:
        run_task(arg_task, [])
        return

    if not sys.stdin.isatty():
        task = sys.stdin.read().strip()
        if task:
            run_task(task, [])
        else:
            tracer.warn('stdin 无内容；试试：uv run s01/agent.py "列出 py 文件"')
        return

    print("s01: Agent Loop\n输入问题回车发送，q 退出。\n")
    history: list = []
    while True:
        try:
            query = input("s01 >> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not query:
            continue
        if query.lower() in ("q", "exit"):
            break
        run_task(query, history)


if __name__ == "__main__":
    main()
