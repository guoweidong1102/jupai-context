---
id: context-ownership-001
title: Codex 与 Coze 上下文职责
type: architecture-decision
status: approved
authority: technical-owner
sync_to_coze: true
sync_to_codex: true
version: 1
---

# 决策

Obsidian 负责编辑共享上下文，Git 负责版本和审计，Codex 负责代码与工程执行，Coze 负责业务分析和工作流，飞书负责通知。

## 边界

- Coze 不直接修改代码、数据库或服务器。
- Codex 不把凭证和原始业务数据同步到 Coze。
- 需求、架构、业务规则和验证结果通过 Markdown 共享。
- 复杂代码变更使用 OpenSpec，并在项目仓库保留变更记录。
