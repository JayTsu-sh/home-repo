# 审计步骤

先用 `git --no-optional-locks -C "$repo" status -sb` 和 `git -C "$repo" remote -v` 在本机核对目标，避免输出含凭据的 URL。核对远端默认分支或用户指定的集成分支。需要最新结果时先抓取明确的主线并比对 `git ls-remote`。只读或离线任务可用已有引用，注明快照时效。

设 `skill` 为解析软链接后的技能目录，`repo` 为目标仓库目录。以下脚本使用 Python 3.9+ 与支持 porcelain -z 的 Git，不执行 fetch、切换或删除。

```sh
python3 -B "$skill/scripts/branch_audit.py" "$repo" --base refs/remotes/origin/main
python3 -B "$skill/scripts/worktree_audit.py" "$repo"
```

第一条已包括第二条的工作树与 stash 信息。按需加 `--github OWNER/REPO`，使用已认证的 gh 查询目标分支最近最多 1000 条 PR，仅关联同仓库同名分支。用 GitHub 连接器核对 PR 状态、目标、合入 SHA、源仓库及最后 head。查询不可用、返回为空、跨 fork、关闭未合并或分支复用时都不能推定已交付。缺少 gh 时可直接用连接器。另查所需远端独有分支，脚本只枚举本地分支。报告可能含本地路径，不直接发布原始输出。

| 证据 | 如何复核 |
| --- | --- |
| ancestor | 分支头可从基线到达。核对功能后续是否被回退，确认没有未交付的工作树文件。 |
| historical_tree | 主线第一父提交链中某次文件树完全相同。查看此后相关路径的提交及测试，核对是否替代或移除。 |
| same_changed_paths | 共同祖先到分支头的净改动路径在基线中内容和模式一致。检查删除、改名和跨文件调用。 |
| patch_equivalent | git cherry 找到等价补丁。空白差异、手工冲突处理和后续回退仍须核对。 |
| review | 对照 changed_paths、different_paths、unmatched_patches、merge_commits 和实际行为。路径差异可能来自主线后续开发。 |
| ambiguous_or_unrelated | 共同祖先不唯一或历史不相连，先核实基线。 |

对 stash 在本机用 `git stash show --include-untracked -p 'stash@{0}'` 逐条检查，避免遗漏未跟踪文件。不输出凭据或原始敏感内容。

浅克隆、脚本失败或读取不全时保留相关对象。对有差异的分支，先查 `git log --oneline "$base_sha..$tip"` 和 `git diff --find-renames "$fork" "$tip"`，再对照当前主线的接口、调用方、测试及锁定依赖。旧实现若已被替换，写明承接功能的位置。仅在有可达场景且主线缺失时建议移植。
