# 给 Java/Go 开发者的 Python 速查（只覆盖 s01 用到的语法）

三栏对照：左 Python（本仓库写法），中 Java，右 Go。

## 1. 缩进 vs 花括号

```python
if x:
    a()
    b()
```
```java
if (x) { a(); b(); }
```
```go
if x { a(); b() }
```
- Python 用 4 空格，无 `;`，`else if` → `elif`。
- Java 的 `{}`、Go 的 `{}` 在 Python 里全由缩进表达，缩进错 = 语法错误。

## 2. 值、空值、布尔

| Python | Java | Go |
|---|---|---|
| `x = 1` | `var x = 1` / `int x = 1` | `x := 1` |
| `None` | `null` | `nil` |
| `True/False` | `true/false` | `true/false` |
| `not x` | `!x` | `!x` |
| `and` / `or` | `&&` / `\|\|` | `&&` / `\|\|` |
| `f"{a}"` | `"..." + a` / `String.format` | `fmt.Sprintf("%v", a)` |

Python 的 `None` 是唯一「空」，没有 Go 那种 `zero value` 概念——`0`、`""`、`[]` 都不是假，只有 `None`/`False`/`0`/`""`/空容器为假。

## 3. dict = Map，全场核心

```python
msg = {"role": "user", "content": "hi"}
msg["role"]                 # 读，缺 key 抛 KeyError
msg.get("role")             # 读，缺 key 返回 None
msg["x"] = 1
```
```java
var msg = new HashMap<String, Object>();
msg.put("role", "user");
msg.get("role");
```
```go
msg := map[string]any{"role": "user", "content": "hi"}
msg["role"]                 // 缺 key 返回零值 nil
_, ok := msg["role"]        // 判断存在
```

**这是最重要的一点**：Java/Go 里你会定义 `class Message` 或 `struct Message`，Python 这里直接用 `dict` 当 struct。`messages` 就是 `list<dict>` = `List<Map<String,Object>>` = `[]map[string]any`。你不是在写算法，是在拼 map。

代价：编译期不检查字段名。Java 写 `msg.put("role")` 拼错 `"rloe"` 至少两边都是 String 看不出来，Go 用 struct 能拦住，Python 也拦不住 —— 所以调试靠 `print(messages)`。

## 4. 类型注解（开发期提示，运行时不检查）

```python
def run_bash(command: str) -> str: ...
```
```java
String runBash(String command) { ... }
```
```go
func runBash(command string) string { ... }
```
- `str | None` = Java 的 `@Nullable String` / Go 的 `*string`
- `list[dict[str, Any]]` = `List<Map<String, Object>>` = `[]map[string]any`
- `Any` = Java 的 `Object` = Go 的 `any`
- **差别**：Python 注解运行时不生效，写错不报错（IDE/mypy 才提示）。Java/Go 是编译期强制。

## 5. 函数与关键字参数

```python
def dispatch(name: str, raw_arguments: str) -> str:
    return name

impl(**{"command": "ls"})     # 等价 impl(command="ls")
```
```java
String dispatch(String name, String rawArguments) { return name; }
```
```go
func dispatch(name, rawArguments string) string { return name }
```
Python 独有 `**dict` 解包：把 map 展开成关键字参数。`tools.py` 里 `impl(**args)` 就是靠它把 JSON 参数直接喂给 `run_bash(command=...)` —— Java/Go 需要反射或手动 switch 才能做到，这是 Python 在这个项目里的实际便利。

## 6. class 与 self

```python
class Provider:
    def __init__(self, model):          # 构造
        self.model = model
```
```java
class Provider {
    private final String model;
    Provider(String model) { this.model = model; }
}
```
```go
type Provider struct{ Model string }
func NewProvider(model string) *Provider { return &Provider{Model: model} }
```
- Python 没有 `private`，靠 `_name` 前缀约定；`self` 必须显式写在方法参数第一位（Java 的 `this` 隐式，Go 用 receiver）。
- Go 的 struct 是值语义、Python/Java 的实例是引用，别踩 `Provider{}` 的拷贝坑——Go 里记得传 `*Provider`。

## 7. try / except

```python
try:
    args = json.loads(raw)
except json.JSONDecodeError as exc:
    return f"[error] {exc}"
```
```java
try { var args = mapper.readValue(raw, Map.class); }
catch (JsonProcessingException exc) { return "[error] " + exc; }
```
```go
var args map[string]any
if err := json.Unmarshal([]byte(raw), &args); err != nil {
    return "[error] " + err.Error()
}
```
- Python 用异常做错误流（同 Java），Go 用返回值 `err`。
- **移植到 Python 最容易犯的错**：把 Go 的 `if err != nil` 习惯忘掉，结果某个环节抛异常把主循环炸了。本仓库 `dispatch` 用 `except Exception` 兜住，保证工具永不外抛。

## 8. 循环与推导式

```python
tool_calls = [tc.id for tc in (msg.tool_calls or [])]
for turn in range(1, MAX_TURNS + 1):
```
```java
var toolCalls = msg.toolCalls == null ? List.of()
    : msg.toolCalls.stream().map(ToolCall::id).toList();
for (int turn = 1; turn <= MAX_TURNS; turn++) { ... }
```
```go
var toolCalls []string
for _, tc := range msg.ToolCalls { toolCalls = append(toolCalls, tc.ID) }
for turn := 1; turn <= maxTurns; turn++ { ... }
```
- 推导式 `[x for x in xs]` ≈ Java `stream().map().collect()` ≈ Go 的 `for + append`。
- `xs or []` = Java 的 `== null ? List.of() : xs`。

## 9. import

```python
from provider import Provider, get_provider
```
```java
import com.myharness.Provider;
```
```go
import "myharness/provider"
```
Python 同目录直接 `from 文件名 import 名字`，不用 `./`、不用 package 声明。从根目录跑 `uv run s01/agent.py` 时，`s01/` 会自动进 `sys.path`。

## 10. 入口与 for-else

```python
if __name__ == "__main__":
    main()

for turn in range(1, MAX_TURNS + 1):
    if done: break
else:
    print("达到上限")      # 只有循环没被 break 才执行
```
```java
public static void main(String[] args) { main(); }

boolean broke = false;
for (...) { if (done) { broke = true; break; } }
if (!broke) System.out.println("达到上限");
```
```go
func main() { run() }
for ... { if done { goto done } }
fmt.Println("达到上限")
done:
```
`for...else` 是 Python 独有语法，本项目用它表示「耗尽 MAX_TURNS 而没 break」。Java/Go 只能加一个标志位。

---

# s01 两个 TODO，三种语言对照

`provider.py` 返回的 `Reply` 是扁平结构：`{id, name, arguments}`。
OpenAI 协议要求的 `assistant.tool_calls` 是嵌套结构：`{id, type, function:{name, arguments}}`。
**这一层转换就是本节最容易 400 的地方。**

## run_turn

```python
def run_turn(messages, provider):
    reply = provider.complete(messages, TOOL_SCHEMAS)

    msg = {"role": "assistant", "content": reply.text}
    if reply.tool_calls:
        msg["tool_calls"] = [
            {
                "id": tc["id"],
                "type": "function",
                "function": {"name": tc["name"], "arguments": tc["arguments"]},
            }
            for tc in reply.tool_calls
        ]

    messages.append(msg)
    return reply
```

```java
static Reply runTurn(List<Map<String, Object>> messages, Provider provider) {
    Reply reply = provider.complete(messages, TOOL_SCHEMAS);

    var msg = new HashMap<String, Object>();
    msg.put("role", "assistant");
    msg.put("content", reply.text());

    if (!reply.toolCalls().isEmpty()) {
        var calls = new ArrayList<Map<String, Object>>();
        for (var tc : reply.toolCalls()) {
            calls.add(Map.of(
                "id", tc.id(),
                "type", "function",
                "function", Map.of("name", tc.name(), "arguments", tc.arguments())
            ));
        }
        msg.put("tool_calls", calls);
    }

    messages.add(msg);
    return reply;
}
```

```go
func runTurn(messages *[]map[string]any, p *Provider) Reply {
    reply := p.Complete(*messages, ToolSchemas)

    msg := map[string]any{"role": "assistant", "content": reply.Text}
    if len(reply.ToolCalls) > 0 {
        calls := make([]map[string]any, 0, len(reply.ToolCalls))
        for _, tc := range reply.ToolCalls {
            calls = append(calls, map[string]any{
                "id":   tc.ID,
                "type": "function",
                "function": map[string]any{
                    "name":      tc.Name,
                    "arguments": tc.Arguments,
                },
            })
        }
        msg["tool_calls"] = calls
    }

    *messages = append(*messages, msg)
    return reply
}
```

三条语言差异，注意看：
1. **Python 直接 `msg["tool_calls"] = ...` 加字段**，Java/Go 要先建可变 map（Go 字面量里没有就直接写，也不用判空）。
2. **Java 的 `Map.of` 不可变**，往里塞 list 没问题，但别对结果 `put`。
3. **Go 的 slice 要指针传**（`*[]map[string]any`），因为 `append` 可能换底层数组；Java/Python 的 List 是引用语义，追加即可。

## run_tool_calls

```python
def run_tool_calls(tool_calls, messages):
    for tc in tool_calls:
        result = dispatch(tc["name"], tc["arguments"])
        messages.append({
            "role": "tool",
            "tool_call_id": tc["id"],
            "content": result,
        })
```

```java
static void runToolCalls(List<Map<String, Object>> messages, List<ToolCall> calls) {
    for (var tc : calls) {
        String result = dispatch(tc.name(), tc.arguments());
        messages.add(Map.of(
            "role", "tool",
            "tool_call_id", tc.id(),
            "content", result
        ));
    }
}
```

```go
func runToolCalls(messages *[]map[string]any, calls []ToolCall) {
    for _, tc := range calls {
        result := dispatch(tc.Name, tc.Arguments)
        *messages = append(*messages, map[string]any{
            "role":         "tool",
            "tool_call_id": tc.ID,
            "content":      result,
        })
    }
}
```

要点（三语言通用）：
- 每个 `tool_call_id` 必须有且只有一条 `role="tool"` 消息，顺序与调用一致。
- `dispatch` 已经把所有异常转成文本，所以**不要**再包 try/catch（Java 里也同理，别吞异常）。
- 一次回复可能有多个工具调用，串行 for 就够；并发是 s13 的事。

## 自检

跑一句「列出当前目录的 .py 文件」。若 400：`print(messages)`（Java `System.out.println(messages)`、Go `fmt.Println(messages)`），确认 `assistant.tool_calls[i].id` ↔ `tool.tool_call_id` 一一配对。

---

# 后面的章节会踩到的语言差异（提前打个预防针）

| 章节 | 机制 | Python | Java | Go |
|---|---|---|---|---|
| s08 Compact | 大输出落盘 | 普通文件 IO | `Files.writeString` | `os.WriteFile` |
| s13 Background | 慢操作后台 | `asyncio` / `threading` | 虚拟线程 | `goroutine`（最自然） |
| s14 Cron | 定时任务 | `asyncio` 定时 / `sched` | `ScheduledExecutorService` | `time.Ticker` |
| s15 Teams | 多 agent 并发 | 受 GIL 限制，靠 asyncio | 线程池 | channel + goroutine（最爽） |

结论：如果你从 Go 转过来，**s13 之后 Python 的并发写法会比 Go 别扭**——Go 的 goroutine/channel 天然适合多 agent。这不是你学 Python 学得不好，是语言形态差异。真觉得别扭，完全可以把 harness 主循环用 Python 跟着教程走，并发与多 agent 那几章用 Go 重写一遍做对比实验 —— 这本身就是很好的学习产出。
