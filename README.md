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

## 设计取舍

- 不用数据库、不用后端：Markdown 是唯一真源，JSON 只是只读快照。
- 不追求多 Agent 编排：两人 + 少量 Agent，先让交接和验收可信。
- 网页只读：它让你一眼看到板、决定和经验，不用来编辑；编辑永远改 Markdown。

规则全文在 `AGENTS.md`。
