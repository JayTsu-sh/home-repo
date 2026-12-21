# Home Repo

个人跨仓库工程入口，负责数据扫描、迁移和归档系统的协同开发。共享规范和跨仓库决策在这里维护，各项目独立管理代码和验证流程。路径相对于本仓库根目录。

## Other Repos

- deepsync-rs（产品编排、扫描、迁移、数据库和通知）位于 `../terrasync-rs`。缺失时从 `https://github.com/JayTsu-sh/deepsync-rs.git` 克隆到该路径。先读其 `AGENTS.md`。
- data-mover-rs（存储抽象、遍历、传输和校验）位于 `../data-mover-rs`。缺失时从 `https://github.com/JayTsu-sh/data-mover-rs.git` 克隆到该路径。先读其 `AGENTS.md`。
- nfs-rs（NFS 客户端和协议实现）位于 `../nfs-rs`。缺失时从 `https://github.com/JayTsu-sh/nfs-rs.git` 克隆到该路径。先读其 `AGENTS.md`。
- smb-rs（SMB 客户端和协议实现）位于 `../smb-rs`。缺失时从 `https://github.com/JayTsu-sh/smb-rs.git` 克隆到该路径。先读其 `AGENTS.md`。若该版本缺少此文件，读 `CLAUDE.md`。
- tape-vault（磁带存储与归档，未来的 tape backend 依赖）位于 `../tape-rs`。缺失时从 `https://github.com/JayTsu-sh/tape-vault.git` 克隆到该路径。先读其 `AGENTS.md`，确认目标工作树和交接状态。

## Shared Engineering Rules

修改前确认目标仓库、工作树、已有改动和验收条件。显式读取目标工作树根目录和相关子目录的项目指令，保护已有工作。

- 架构设计、职责划分和数据正确性见[架构](docs/architecture.md)。
- 编码、接口设计与重构见[开发规范](docs/development.md)。
- 外部依赖、取消和故障恢复见[故障恢复](docs/failure-recovery.md)。
- 跨仓库联调、依赖升级及交付见[交付流程](docs/delivery.md)。
- 代码审查与合入前检查见[架构审查](docs/architecture-review.md)。
- 独立开发、历史分支审计、分批合入和收尾按 [branch-lifecycle](.agents/skills/branch-lifecycle/SKILL.md) 执行。每项任务复用自己的独立工作树，按功能核对主线并报告未交付内容。审计不授权推送或删除，清理前读[清理规则](docs/worktree-cleanup.md)。
- 领域术语见[术语表](GLOSSARY.md)，项目专属规范和技能见[资料索引](docs/resources.md)。
- 编写[规格](docs/templates/spec.md)、[设计](docs/templates/design.md)和[测试计划](docs/templates/test-plan.md)时选用对应模板。

依据实际影响范围验证，报告已验证的结果、未测环境和剩余风险。

## Agent skills

使用 Matt Pocock 工程技能时，读取 [Issue tracker](docs/agents/issue-tracker.md)、[Triage labels](docs/agents/triage-labels.md) 和 [Domain docs](docs/agents/domain.md)。跨仓库交付继续遵循本仓库共享工程规则及各目标项目规范。
