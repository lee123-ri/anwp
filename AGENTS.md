# ANWP —— 两人 + Agent 的工作底座

服务/内容交付项目。人是 lee 和 zzc，Agent 是执行器。规则只在此文件维护，`CLAUDE.md` 用一行 `@AGENTS.md` 引用，禁止另起一份慢慢分叉。

## 地图（先读这里，再按需深入）

- `README.md`：两人怎么协作、常用命令、怎么开网页
- `docs/board.md`：任务板（谁认领、验收命令、产物路径）
- `docs/decisions.md`：决定账本，只追加
- `docs/solutions/`：每次收工写回的经验卡，一句话教训
- `templates/`：任务卡 / 决定 / 经验卡模板
- `scripts/`：数据快照、验收、校验、钩子安装
- `core.py` + `adapters/cli.py`：控制层与第一个入口；网页/Telegram 以后只加适配器
- `index.html` + `app.js` + `style.css`：只读网页，数据来自 `data/workbench.json`

## 开工流程

1. 看 `docs/board.md`，在对应状态里认领任务，写 `owner`。
2. 用 `templates/task.md` 补全任务卡。**没有验收命令的任务不许派给 Agent**。
3. 执行时开独立 worktree（`git worktree add ../anwp-<taskid> -b task/<taskid>`），不要两个人改同一棵树。
4. 验收：跑 `python3 scripts/accept.py <任务ID>`，结果落 `docs/acceptance/`。生成者不得自审；换另一个人或另一个 Agent 读产物。
5. 收工写一张经验卡到 `docs/solutions/YYYY-MM-DD-<slug>.md`，必须含「一句话教训」。
6. 推 feature 分支开 PR。合并由 lee 或 zzc 明确确认，Agent 不得合并。

## 硬规矩

- 提交说明必须带 trailer：`Actor: lee` / `Actor: zzc` / `Actor: agent:codex`。`.githooks/commit-msg` 会拒绝不署名的提交；先跑 `bash scripts/install-hooks.sh`。
- 派活模板里 `accept:` 必须是一条能证明做对了的命令。写不出命令，说明这事需要判断力，留给人或贵模型。
- `docs/decisions.md` 只追加；旧决定作废时新条目写 `supersedes: D-旧号`，不改原文。
- 每完成一个任务就写回经验卡；没写回等于没完成。
- 生成与评估分离：写代码的 Agent 不审自己的 diff，评估器要真跑验收命令。
- Agent 之间不互相调用、不互烧额度；需要交接就写文件。
- 不改 `main`；不把密钥、令牌、客户敏感信息写进仓库。

## 网页

文档改完后运行 `python3 scripts/build_data.py` 重新生成 `data/workbench.json`，网页刷新即可。本地预览：`python3 -m http.server 8000`，打开 `http://localhost:8000`。GitHub Pages 直接指向本仓库根目录。

## 判断力的边界

这些规矩管得住路径、署名、验收和沉淀；管不住「写得多但没用」。派活前先问一句：这件事的产出，谁能用哪条命令证明它对了？答不上来就别派。
