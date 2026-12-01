# 决定账本（只追加）

新决定写在文件末尾，编号递增。作废旧决定时不要改原文，在新条目写 `supersedes: D-旧号`。

## D-001 2026-11-30 工作台采用静态网页 + JSON 快照
- context: lee 和 zzc 都需要一眼看到任务、决定和经验卡，但不想引入后端和数据库。
- decision: Markdown 是唯一真源；`scripts/build_data.py` 生成只读的 `data/workbench.json`，静态网页读取它。
- supersedes: 无

## D-002 2026-11-30 提交必须署名
- context: 两人 + Agent 共用仓库，事后要能分清是谁产出的。
- decision: 提交 trailer 强制 `Actor: lee|zzc|agent:<name>`，由 `.githooks/commit-msg` 拒绝不署名提交。
- supersedes: 无
