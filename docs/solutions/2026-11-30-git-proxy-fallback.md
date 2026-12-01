# S-001 Git 代理不可用时的提交路径

- task: T-000
- lesson: 本地 git 代理挂掉时，先用 GitHub contents API 提交，再把仓库解包回本地，别在代理上耗时间。
- detail: `gh api` 走的是另一条链路，可以正常读写仓库；`git clone` 被 `127.0.0.1:7897` 挡住时，用 API 建文件、用 tarball 取回本地，最后本地仓库照常走 feature → PR 流程。
