# ANWP

lee 和 zzc 的 AI 原生工作底座。面向服务/内容交付，不是产品代码仓库；网页只是把板、决定和经验卡可视化。

## 第一次使用

```bash
bash scripts/install-hooks.sh          # 启用 commit 署名钩子
python3 scripts/build_data.py          # 生成网页数据快照
python3 -m http.server 8000            # 本地预览
```

打开 `http://localhost:8000`。仓库公开后，GitHub Pages 选 main / root 即可。

## 两个人怎么分工

- 看板是唯一入口：谁认领什么、产物在哪、靠什么验收，都写在 `docs/board.md`。
- 决定只追加到 `docs/decisions.md`；分歧写下来，等人裁决，不让 Agent 自己拍板。
- 每次收工写一张经验卡到 `docs/solutions/`，一句话教训，下次开工能被读到。
- 提交必须署名 `Actor:`；分支走 `feature/` `fix/` `docs/`，PR 合并需人确认。

## 常用命令

| 动作 | 命令 |
| --- | --- |
| 装钩子 | `bash scripts/install-hooks.sh` |
| 校验底座规则 | `python3 scripts/check.py` |
| 生成网页数据 | `python3 scripts/build_data.py` |
| 跑某任务的验收 | `python3 scripts/accept.py T-001` |
| 本地预览网页 | `python3 -m http.server 8000` |

## 命令行入口（本地自搓的控制层）

所有入口共用 `core.py`，CLI 只是第一个适配器：

```bash
python3 adapters/cli.py doctor
python3 adapters/cli.py add "写一份交付清单" --agent echo --accept "true" --artifact docs/delivery.md
python3 adapters/cli.py status
python3 adapters/cli.py run T-003
```

`--agent echo` 是干跑，不消耗模型额度；换成 `codex` / `claude` / `gemini` 即调本机已登录的 CLI。执行会在隔离目录里进行（有 git 时用 worktree，没有时用目录副本），验收走 `scripts/accept.py`，通过后任务移到「待验收」，不会自动合并。

自测：`python3 -m unittest tests/test_core.py -v`

以后接网页或 Telegram，只加 `adapters/web.py` / `adapters/telegram.py`，`core.py` 不动。

## 设计取舍

- 不用数据库、不用后端：Markdown 是唯一真源，JSON 只是只读快照。
- 不追求多 Agent 编排：两人 + 少量 Agent，先让交接和验收可信。
- 网页只读：它让你一眼看到板、决定和经验，不用来编辑；编辑永远改 Markdown。

规则全文在 `AGENTS.md`。
