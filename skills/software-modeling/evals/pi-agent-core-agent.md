# Pi Agent Core：Agent 设计入口

[返回图形总览](pi-agent-core.md)

版本：`617e7da0bd6958c390fb4c2fa78b03a7fb4313e1`。范围是 `packages/agent` 的一次提示与并行工具调用；不包含 CLI、持久会话或实际 UI 实现。

- **B1**：Agent 的实例消息与待处理工具由 `processEvents` 更新；`agent-loop` 持有本次推理的上下文。
- **R1**：完成事件按完成时间发出；写入推理上下文的结果按工具调用的原顺序排列。
- **R2**：被截断的工具调用不执行。

## 给下一个 Agent 的变更索引

| 变更问题 | 入口与所有者 | 必须保住的规则 | 影响面与验证 |
| --- | --- | --- | --- |
| 及时显示哪个工具先完成 | `packages/agent/src/agent.ts`：`Agent.subscribe` 接事件；`processEvents` 管实例消息和待处理 ID。 | 以 `toolCallId` 投影到界面；`tool_execution_end` 不是写入对话的事件。不要改 R1 的有序追加，也不要在监听回调里等待绘制。 | 变更应优先在 UI 消费层；此切片未定位具体 UI 文件。用阻塞 A、B 先完成的测试验证显示时机，同时捕获下一次模型请求验证结果按 A、B 且各一次。证据 E1–E3。 |
| 处理被截断的工具调用 | `packages/agent/src/agent-loop.ts`：`runLoop` 的工具批次分支。 | R2：参数可能不完整时不执行工具。 | 检查错误结果与退出行为；补测试断言工具未执行，并核查对话结果。证据 E2。 |

## 证据

证据：E1 packages/agent/src/agent.ts:387–458（prompt 与循环接线）、581–606（状态更新）；E2 packages/agent/src/agent-loop.ts:267–307（批次与上下文）、592–654（并行完成及结果顺序）；E3 packages/agent/test/agent-loop.test.ts:721–813（模拟工具倒序完成，已有断言；未运行）。
