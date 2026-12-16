# 项目资料索引

此索引帮助跨仓库任务定位资料。项目内文档和技能保留在原仓库，以原文件和当前代码为准；使用前确认其内容仍适用。

| 项目 | 入口与相关资料 |
| --- | --- |
| TerraSync | `../terrasync-rs/AGENTS.md`；`GLOSSARY.md`；`docs/development.md`；`docs/external-dependency-failures.md`；`docs/architecture-review.md`；Web 前端另有 `web-ui/AGENTS.md` |
| data-mover | `../data-mover-rs/AGENTS.md`；`CONTEXT.md`；`docs/development.md`；`docs/external-dependency-failures.md`；`docs/architecture-review.md` |
| nfs-rs | `../nfs-rs/AGENTS.md`；`CONTEXT.md`；`docs/development.md`；`docs/external-dependency-failures.md`；`docs/architecture-review.md`；`docs/python-api.md` |
| smb-rs | `../smb-rs/AGENTS.md`；`CLAUDE.md`；`CONTEXT.md` |
| tape-rs | `../tape-rs/AGENTS.md`；`CLAUDE.md`；`CONTEXT.md`；具体工作树和交接资料依 `AGENTS.md` 确认 |

首个路径相对于 home repo 根目录，其余路径相对于该项目根目录。使用独立工作树时，在实际工作树中读取对应版本的文件。

## 项目技能

- data-mover：`../data-mover-rs/.claude/skills/` 包含本地、NFS、SMB 和 S3 验证，以及取消、过滤、质量和验证矩阵等技能。
- nfs-rs：`../nfs-rs/.claude/skills/` 包含 NFSv3 操作开发和性能审查技能。

这些技能面向各自项目，不假定它们是跨仓库的通用规范，也不假定当前 agent 会自动发现它们。需要时先阅读对应 `SKILL.md`，并结合最新代码和项目指令核对；部分验证需要真实外部环境。
