---
name: software-modeling
description: 从源码建模并用分层图解释现有软件；与用户澄清需求，基于现状做变更设计或从零建模；实现后按实际代码同步模型。适用于接手陌生工程、存量变更和新项目设计，不是逐类画图。
---

# 软件建模

先让人看懂软件：抽出核心对象、关系、职责和运行过程，再按问题选图，不把结论或变更设计当成理解的替代品。默认分析与设计；没有明确授权，不改业务代码、不提交、不外传数据。

| 当前任务 | 只加载本轮需要的手册 |
| --- | --- |
| 理解存量系统 | [逆向建模](playbooks/reverse.md) |
| 在存量系统上做新需求 | [存量变更](playbooks/change.md) |
| 从零建新软件 | [新建工程](playbooks/greenfield.md) |
| 实现后同步、纠偏或续接 | [模型同步与续接](playbooks/refresh.md) |
| 验证 Skill 效果 | [验收手册](references/pilot.md) |

存量：**逆向建模 → 澄清并理解需求 → 变更建模和设计 → 实现验证 → 同步现状模型**。新建：**澄清并理解需求 → 目标建模和设计 → 实现验证 → 建立现状模型**。只做用户当前授权的阶段。

要呈现模型时才读 [选图规则](references/view-selection.md) 和 [产物契约](references/model-contract.md)，按需下钻；不要递归加载全部手册或全仓。落盘默认 `docs/software-model/`，用 [人看的图形总览](templates/model.md) 与 [Agent 模型索引](templates/agent-model.md)，顶部互链；尊重项目已有位置。两个入口用同一套概念和 ID，专题图单独开页。
