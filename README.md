# Home Repo

这里是数据扫描、迁移及相关存储项目的跨仓库工作入口。项目导航、职责边界和协作约定见 [AGENTS.md](AGENTS.md)。

从本仓库启动 Codex 或 Claude Code。Claude Code 通过 [CLAUDE.md](CLAUDE.md) 引用同一份指令。新建的共享技能放入 `.agents/skills/<名称>/SKILL.md`，跨仓库架构决策记录在 `docs/adr/`。项目专属资料保留在各自仓库。

## 共享工程规范

| 要解决的问题 | 入口 |
| --- | --- |
| 如何理解检查点、代次、发布和提交 | [术语表](GLOSSARY.md) |
| 如何设计接口、组织 Rust 代码和使用模板 | [开发规范](docs/development.md) |
| 谁负责重试，写入结果未知时如何处理 | [故障恢复](docs/failure-recovery.md) |
| 如何审查职责边界和跨层行为 | [架构审查](docs/architecture-review.md) |
| 改哪个仓库，何时能提交或删源 | [架构与数据正确性](docs/architecture.md) |
| 如何联调、升级固定依赖、验收和合并多个 PR | [跨仓库交付流程](docs/delivery.md) |
| 合并后哪些临时工作树和构建产物可以移除 | [工作树清理规则](docs/worktree-cleanup.md) |
| 到哪里查看各仓库的开发规范、术语和技能 | [项目资料索引](docs/resources.md) |

## 项目导航

| 项目 | 本地目录 | 主要职责 |
| --- | --- | --- |
| deepsync-rs / TerraSync | `../terrasync-rs` | 扫描与迁移的产品入口和任务编排 |
| data-mover-rs | `../data-mover-rs` | 通用存储抽象、遍历和传输 |
| nfs-rs | `../nfs-rs` | NFS 客户端 |
| smb-rs | `../smb-rs` | SMB 客户端 |
| tape-vault / tape-rs | `../tape-rs` | 磁带存储与归档 |

未来计划在 data-mover 中实现 tape backend，并依赖 tape-vault / tape-rs。
