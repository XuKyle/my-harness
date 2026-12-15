# my-harness

跟着 [learn-claude-code](https://learn.shareai.run/zh/timeline/) 的 s01→s20，自己重写一个 agent harness。
每章一个 commit，commit message 写清「这章加了什么机制、为了解决什么痛点」。

## 进度

- [x] s01 Agent Loop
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

## 目录结构

```
chapters/            每章一个目录，代码互不干扰
  s01/
    agent.py         主循环（与官方 code.py 逐行对应）
    provider.py      client 构造，只负责接端点
    tools.py         bash 工具与黑名单
    tracer.py        带「文件:行号」的日志器

docs/                笔记与可视化
  s01-章节总结.html  第 1 章完整复盘
  PYTHON-NOTES.md    Python / Java / Go 语法对照
  自建Agent-Harness参考与学习指南.html   学习路径总览

scripts/
  test_s01.sh        s01 冒烟测试

pyproject.toml        uv 依赖声明
uv.lock               锁定版本，随代码一起提交
```

## 跑起来

依赖用 [uv](https://docs.astral.sh/uv/) 管理。

```bash
uv sync                                  # 建 .venv 并装好依赖
cp .env.example .env                     # 默认已指向本地 Ollama，不用改
set -a; source .env; set +a

uv run chapters/s01/agent.py "列一下 py 文件"
./scripts/test_s01.sh                    # 冒烟测试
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

```bash
ollama serve                   # 已在跑就不用管（默认 11434）
ollama pull qwen3.5:4b         # 本机已存在则可跳过
ollama list                    # 确认模型名，注意 tag 要对上
```

`qwen3.5:4b` 支持 `tools`，工具调用能正常触发。
换云端模型只需改 `.env` 三行（见 `.env.example`），代码不用动。

## s01 验收标准

输入「列出 chapters/s01 里的 py 文件」，agent 应该：

1. 调 `bash` 工具，不是自己编答案；
2. 工具结果回喂后再给最终总结；
3. 日志里 `assistant.tool_calls[i].id` 与 `tool.tool_call_id` 一一对应。

## 调试开关

```bash
TRACE=0      uv run chapters/s01/agent.py "..."   # 关闭日志
LOG_LEVEL=INFO uv run chapters/s01/agent.py "..." # 只看 INFO
MAX_TURNS=20 uv run chapters/s01/agent.py "..."   # 小模型防死循环
```
