# kylin-skillset
开发的一些skill

## 软件建模

[software-modeling](skills/software-modeling/SKILL.md) 支持两条主线：**读懂现有系统 → 澄清并设计变更 → 落地后同步模型**；或 **从零澄清需求 → 建模设计 → 实现验证 → 建立第一版现状模型**。它与源码讲解的 `unbundle-codebase`、技术设计文档的 `design-trd` 并行。

### 安装与调用

把本仓库的整个 `skills/software-modeling/` 目录复制到**目标仓库**下；已有同名目录时先对比版本再替换，不要混用新旧文件。

- [Codex](https://developers.openai.com/api/reference/cli)：`.agents/skills/software-modeling/`，可用 `$software-modeling`。
- [Claude Code](https://code.claude.com/docs/en/skills)：`.claude/skills/software-modeling/`，可尝试 `/software-modeling`。也可以直接说“使用 software-modeling Skill”。

在目标仓库开启会话，再复制下面最接近当前任务的示例。不要求一次跑完整流程。只要求分析或设计时不会修改业务代码；要保存模型、实现代码或提交时，在请求里明确范围。

### 场景示例

**1. 接手陌生工程：先看懂，不改代码**

> 使用 software-modeling。先给我当前仓库的图形总览，再选一条能解释系统核心行为的链路逐层展开。如果我不熟，就先根据入口、状态写入和测试选一条并说明原因。把图形总览和 Agent 模型索引分别存到 docs/software-model，两篇互相链接。注明源码证据和未覆盖范围。只写建模文档，不改业务代码，不提交。

**2. 深挖一个专题：比如账单扣款超时**

> 使用 software-modeling。从已有总览下钻，只解释扣款超时后谁接手、如何确认结果、什么条件下允许重试。按实际问题选时序、状态或其他视图；不重扫全仓，不把推测写成事实。先在对话里交付，不改文件。

**3. 在现有工程上加需求：先澄清，再设计**

> 使用 software-modeling。我要支持用户取消尚未执行的任务。先帮我厘清“尚未执行”包括哪些状态，以及取消和任务开始同时发生时应该看到什么。用现状模型找入口、状态所有者和需要保持的规则，再给变更模型、影响面和验收用例，明确区分现状与目标。这轮只做设计。

**4. 从零设计并实现：先评审，再继续**

> 使用 software-modeling。我想从零做一个团队内部的任务登记工具。先跟我澄清首版用户、操作流程和成功条件，再给目标模型、分层图和最小实现计划。等我确认设计后再实现、运行测试，并用实际代码建立第一版现状模型。本轮先不要写业务代码。

**5. 代码已落地：只更新受影响的模型**

> 使用 software-modeling。以模型注明的代码版本为基线，对比现在的 HEAD，找出这次改动影响的图、模型条目和 Agent 索引。以实际代码和验证结果为准；如果和原设计不同，记下偏差。只更新受影响的文档并标出核对范围，不改代码、不提交。

### 去哪里看产物

- **人看的入口**：默认 `docs/software-model/overview.md`，看全貌并逐层打开专题图。[Pi 图形总览示例](skills/software-modeling/evals/pi-agent-core.md)
- **Agent 的入口**：默认 `docs/software-model/agent-model.md`，按需找职责、状态、规则、代码定位与测试。[Pi Agent 索引示例](skills/software-modeling/evals/pi-agent-core-agent.md)

短入口按需加载手册；路径索引、版本差异和证据路径检查可由本地脚本完成，不需要额外安装模型工具。[建模与选图](skills/software-modeling/references/view-selection.md) · [验收方式](skills/software-modeling/references/pilot.md)

### 图形模板与示例

[图形模板索引](skills/software-modeling/templates/diagrams/README.md) 包含 C4 逐层架构、领域模型、ER、时序、状态、业务流程、数据流、部署等可复制的 Mermaid 小示例，以及选用条件和出图检查。它们是可独立迭代的素材，Skill 仅加载本轮实际需要的模板。
