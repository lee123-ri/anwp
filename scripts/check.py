#!/usr/bin/env python3
"""底座自检：规则、任务卡、决定账本、经验卡的最低完整性。"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_data import parse_board, parse_decisions, parse_solutions


def main():
    errors = []
    lines = (ROOT / "AGENTS.md").read_text(encoding="utf-8").splitlines()
    if len(lines) > 100:
        errors.append(f"AGENTS.md 有 {len(lines)} 行，超过 100 行上限")

    tasks = parse_board()
    seen_tasks = set()
    for task in tasks:
        if not task["id"]:
            errors.append("存在没有 ID 的任务卡")
            continue
        if task["id"] in seen_tasks:
            errors.append(f"任务 ID 重复：{task['id']}")
        seen_tasks.add(task["id"])
        if not task["accept"]:
            errors.append(f"{task['id']} 缺少验收命令")
        if not task["owner"]:
            errors.append(f"{task['id']} 缺少 owner")

    decisions = parse_decisions()
    seen_decisions = set()
    for decision in decisions:
        if decision["id"] in seen_decisions:
            errors.append(f"决定编号重复：{decision['id']}")
        seen_decisions.add(decision["id"])
        if not decision["decision"]:
            errors.append(f"{decision['id']} 缺少 decision 内容")

    for solution in parse_solutions():
        if not solution["lesson"]:
            errors.append(f"{solution['id']} 缺少一句话教训")

    if errors:
        print("自检未通过：")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"自检通过：{len(tasks)} 个任务，{len(decisions)} 条决定，{len(parse_solutions())} 张经验卡")
    return 0


if __name__ == "__main__":
    sys.exit(main())
