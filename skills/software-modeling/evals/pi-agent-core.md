# Pi Agent Core：一轮工具调用
版本：617e7da0bd6958c390fb4c2fa78b03a7fb4313e1；范围：packages/agent 的一次提示与并行工具调用。不解释 CLI、持久会话、具体模型供应商或整仓架构。

## 图形导览（新增示例）

### P1 · 包边界总览

范围仅是 Agent Core 库，不是整套 Pi 的 C4 系统上下文或容器图。先看边界，再去下面的 P2 展开同一个 Agent Core。

```mermaid
flowchart LR
    Caller["调用者"] --> Core["Agent Core 库（P1-Core）"]
    Core --> Provider["外部模型流式接口"]
    Core -->|订阅事件| Caller
```

### P2 · Agent Core 内部职责

父图：P1，父对象：P1-Core。只展开该库内部职责；外部对象仅作参照。

```mermaid
flowchart LR
    App["调用者"] --> Agent["Agent：实例状态"]
    subgraph Core["Pi Agent Core"]
        Agent --> Loop["agent-loop：本轮上下文"]
        Loop --> Tool["工具执行"]
    end
    Loop --> Model["外部模型接口"]
    Loop -->|事件| Agent
    Agent -->|订阅事件| App
```

### 核心概念与状态归属

```mermaid
classDiagram
    class Agent {
        实例消息记录
        待执行工具 ID
    }
    class RunContext {
        本轮模型上下文
    }
    class ToolCall {
        调用 ID
    }
    class ToolResult {
        关联调用 ID
    }
    Agent ..> RunContext : 传入初始快照
    RunContext --> ToolResult : 追加有序结果
    ToolCall --> ToolResult : 执行产生
```

### 主链路：工具 B 先完成

```mermaid
sequenceDiagram
    participant U as 调用者或观察者
    participant A as Agent
    participant L as agent-loop
    participant M as 模型接口
    U->>A: prompt
    A->>L: 配置和上下文快照
    L->>M: 请求模型
    M-->>L: 工具调用 A, B
    Note over L: 并行执行，B 先完成
    L-->>A: B 完成事件
    A-->>U: B 完成
    L-->>A: A 完成事件
    A-->>U: A 完成
    Note over L: 对话结果仍按 A, B 追加
    L->>M: 未满足终止条件时继续
```

这些视图用同一份源码证据 E1–E3。以下试跑结果来自图形版之前的验收，不等于图形版已经另做盲读。

## 说明
Agent 是调用者面对的门面，持有单实例运行状态、消息记录和待处理工具 ID，把工作交给 agent-loop。agent-loop 管一轮内的上下文推进：请求模型；有工具调用则执行并把结果写进当前运行上下文，再按循环规则继续请求模型。外部的流式模型函数是输入依赖，不在本包实现。

## 核心链路
应用调用 Agent.prompt → Agent 取上下文和配置快照，调用 runAgentLoop，并将事件送进 processEvents；循环从助手消息取工具调用 → 执行批次 → 把工具结果追加到本次上下文 → 继续模型轮次（除非终止条件）。
- B1 状态边界：Agent.processEvents 在 message_end 时更新 Agent 的消息记录，在工具开始/结束时维护待执行 ID；循环自己的 currentContext.messages 用于本次推理推进，两者不要当成同一个对象。
- R1 两种顺序：并行时，工具执行结束事件按各工具完成时发出；工具结果消息和 turn_end.toolResults 按模型发起顺序生成。比如 B 先完成，结束事件 B→A，结果消息 A→B。结束事件适合显示进度，不是重排模型上下文的依据。
- R2 一条关键失败分支：模型输出因长度上限截断时，不执行这批可能参数不完整的工具调用，返回错误结果。
- B2 范围：本切片说明运行期 Agent 消息记录，不能据此推断它已写入数据库或支持跨进程恢复。

证据：E1 packages/agent/src/agent.ts:387–458（prompt 与循环接线）、581–606（状态更新）；E2 packages/agent/src/agent-loop.ts:267–307（批次与上下文）、592–654（并行完成及结果顺序）；E3 packages/agent/test/agent-loop.test.ts:721–813（模拟工具倒序完成，已有断言；未运行）。

## 给下一个 Agent 的变更索引

| 变更问题 | 入口与所有者 | 必须保住的规则 | 影响面与验证 |
| --- | --- | --- | --- |
| 及时显示哪个工具先完成 | `packages/agent/src/agent.ts`：`Agent.subscribe` 接事件；`processEvents` 管实例消息和待处理 ID。 | 以 `toolCallId` 投影到界面；`tool_execution_end` 不是写入对话的事件。不要改 R1 的有序追加，也不要在监听回调里等待绘制。 | 变更应优先在 UI 消费层；此切片未定位具体 UI 文件。用阻塞 A、B 先完成的测试验证显示时机，同时捕获下一次模型请求验证结果按 A、B 且各一次。证据 E1–E3。 |
| 处理被截断的工具调用 | `packages/agent/src/agent-loop.ts`：`runLoop` 的工具批次分支。 | R2：参数可能不完整时不执行工具。 | 检查错误结果与退出行为；补测试断言工具未执行，并核查对话结果。证据 E2。 |

## 首轮验收记录

- **脚本**：临时 Git 仓库检查范围、输出上限、正负证据路径和版本差异，通过。在同一 Pi 提交上，`index --scope packages/agent --limit 12` 返回 12 条路径（范围内共 21 条、略去 9 条），含循环、状态和对应测试；三条证据路径全部存在；不存在的路径返回非零。
- **文档盲读**：新会话只看上面这份模型，不看源码。准确复述了 Agent 与循环的状态边界、工具调用主链、B 先完成时的两种顺序，以及截断不执行；明确不能推出持久化或 UI 实现。与源码核对一致。此项不替代用户亲自验收。
- **变更设计对照**：同一 Pi commit、同一题、两个独立会话，最多查 4 份源码/测试文件。题目：及时显示每个并行工具的完成，同时不改变下一轮模型输入。纯源码组查 4 份；有模型组查 3 份，另读了此模型。两组都保留了“UI 订阅逐个完成事件，不改有序写入模型上下文”的约束。这个小样本只表明少查了 1 份源码，没量到 token、时间或费用，不能据此断言总成本更低。
- **建议下一测试**：模拟 A、B，先让 B 完成，断言 A 放行前 UI 已显示 B 完成；再捕获下一次实际模型输入，断言最终工具结果仍是 A、B，内容一致、各一次。不把已有的结果顺序断言当成已验证的 UI 行为。
- **未运行**：Pi 自身测试和客户端 UI 未执行；没有安装 Pi 依赖，也没有调用 Pi 的模型接口。没有验证本 Skill 在两个客户端的自动发现或跨项目泛化。

## 用户如何验收

先只读“总览”和“核心链路”，看能否说清 **Agent 管什么、循环管什么、B 先结束时两种顺序分别是什么**。再用一个新会话输入相同的变更设计题，检查它有没有把展示顺序和模型上下文顺序混在一起。要核对证据，从 [Agent 状态更新](https://github.com/earendil-works/pi/blob/617e7da0bd6958c390fb4c2fa78b03a7fb4313e1/packages/agent/src/agent.ts#L581-L607)、[并行执行](https://github.com/earendil-works/pi/blob/617e7da0bd6958c390fb4c2fa78b03a7fb4313e1/packages/agent/src/agent-loop.ts#L592-L654) 或 [原有测试断言](https://github.com/earendil-works/pi/blob/617e7da0bd6958c390fb4c2fa78b03a7fb4313e1/packages/agent/test/agent-loop.test.ts#L785-L813) 开始。
