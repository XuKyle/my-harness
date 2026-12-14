# my-harness

跟着 [learn-claude-code](https://learn.shareai.run/zh/timeline/) 的 s01→s20，自己重写一个 agent harness。
每章一个 commit，commit message 写清「这章加了什么机制、为了解决什么痛点」。

## 进度

- [ ] s01 Agent Loop（骨架已就位，填 `s01/agent.py` 两个函数）
- [ ] s02 Tool Use
- [ ] s03 Permission
- [ ] s04 Hooks
- [ ] s05 TodoWrite
- [ ] s06 Subagent
- [ ] s07 Skill Loading
- [ ] s08 Context Compact
- [ ] s09 Memory
- [ ] s10 System Prompt
- [ ] s11 Error Recovery
- [ ] s12 Task System
- [ ] s13 Background Tasks
- [ ] s14 Cron Scheduler
- [ ] s15 Agent Teams
- [ ] s16 Team Protocols
- [ ] s17 Autonomous Agents
- [ ] s18 Worktree Isolation
- [ ] s19 MCP Tools
- [ ] s20 Comprehensive Agent

## 目录

```
s01/
  agent.py      主循环 —— 你唯一需要动手的地方
  provider.py   provider 抽象，OpenAI-compatible（OpenAI / DeepSeek / vLLM）
  tools.py      bash 工具 + dispatch 表
pyproject.toml  uv 依赖声明
uv.lock         锁定版本，随代码一起提交
```

## 跑起来

依赖用 [uv](https://docs.astral.sh/uv/) 管理，环境在 `pyproject.toml` + `uv.lock` 里。

```
uv sync                   # 建 .venv 并装好依赖
cp .env.example .env      # 默认已指向本地 Ollama，不用改
set -a; source .env; set +a
uv run s01/agent.py
# 或者直接跑冒烟测试：
./test_s01.sh
```

想加依赖就 `uv add <pkg>`，别手改 `uv.lock`。

## 模型：本地 Ollama（默认）

`.env` 默认配置走本地 Ollama 的 OpenAI 兼容端点，不花钱、不联网：

```
OPENAI_API_KEY=ollama          # 占位，Ollama 不校验
BASE_URL=http://localhost:11434/v1
MODEL=qwen3.5:4b
```

前置条件：

```
ollama serve                   # 已在跑就不用管（默认 11434）
ollama pull qwen3.5:4b         # 本机已存在则可跳过
ollama list                    # 确认模型名，注意 tag 要对上
```

`qwen3.5:4b` 支持 `tools`，s01 的工具调用能正常触发。
换云端模型只需改 `.env` 三行（见 `.env.example`），代码不用动 —— 这就是 `provider.py` 存在的意义。

## s01 验收标准

输入一句「列出当前目录，并统计有多少个 .py 文件」，agent 应该：

1. 调 `bash` 工具，不是自己编答案；
2. 工具结果回喂后再给最终总结；
3. 全程不超过 MAX_TURNS，且中途报错不会崩。

自己核对 `messages` 里 `assistant.tool_calls[i].id == tool.tool_call_id` 一一配对。
