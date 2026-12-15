# Jupai Shared Context

这是 Obsidian、Codex 与 Coze 共享的上下文仓库。

## 约定

- Markdown 是人和 AI 都能阅读的知识载体。
- Git 是版本、审计和回滚来源。
- 只有文档头部同时设置 `status: approved` 和 `sync_to_coze: true` 才允许同步到 Coze。
- 不把密码、API Key、Webhook、SSH 私钥、真实客户数据和原始财务明细写入此仓库。
- `07-coze/workflow-results` 保存 Coze 的脱敏结果，Codex 读取后再决定是否形成代码变更。

## 目录

- `00-inbox` 待整理内容
- `01-product` 产品与需求
- `02-business` 业务规则
- `03-architecture` 架构决策
- `04-database` 数据模型
- `05-openspec` OpenSpec 变更索引
- `06-codex` Codex 任务和验证
- `07-coze` Coze 输入、输出和同步回执
- `99-archive` 已归档内容

## 同步工具

`context-sync/sync.py` 默认只生成清单和脱敏检查结果，不会发送网络请求。

配置 `COZE_TRIGGER_URL`、`COZE_TRIGGER_TOKEN` 和显式的 `--send` 后，才会向 Coze Webhook 发送批准文档的摘要。完整文档仍保存在 Git 中。
