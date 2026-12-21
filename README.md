# kylin-skillset
开发的一些skill

## 软件建模

- [software-modeling](skills/software-modeling/SKILL.md)：从源码建立人和 Agent 共用的工程模型，为理解现状和设计变更服务。与面向源码学习文章的 `unbundle-codebase`、面向技术设计文档的 `design-trd` 并行，不替换它们。

将整个 `skills/software-modeling/` 复制到目标仓库的 `.agents/skills/`（[Codex](https://developers.openai.com/api/reference/cli)）或 `.claude/skills/`（[Claude Code](https://code.claude.com/docs/en/large-codebases)），不要只复制 `SKILL.md`。再明确请求使用 `software-modeling`，例如：先做当前仓库的全景和一条关键链路，只分析，不改业务代码。

组织方式：保留一个短入口，按任务读取 `playbooks/`；证据规则和验收协议放 `references/`；落盘时才使用 `templates/`。借鉴 [Pstack 的按需 playbook](https://github.com/cursor/plugins/blob/main/pstack/docs/guide/02-poteto-mode.md) 和 [GitHub Spec Kit 的分阶段产物](https://github.github.io/spec-kit/quickstart.html)，不依赖其运行器。只有某个能力需要独立调用、独立权限或独立验收时再拆成另一个 Skill。脚本只承担可重复的确定性检查（例如证据路径校验）；未有实跑证明需要前不强制安装脚本或新增依赖。
