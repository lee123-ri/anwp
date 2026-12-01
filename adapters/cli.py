#!/usr/bin/env python3
"""ANWP 命令行入口。所有逻辑都在 core.py，这里只做参数解析和输出。"""
import argparse
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import core


def main():
    parser = argparse.ArgumentParser(prog="anwp", description="两人 + Agent 工作底座")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="新建任务卡")
    add.add_argument("title")
    add.add_argument("--agent", default="codex", help="codex / claude / gemini / echo（干跑）")
    add.add_argument("--accept", required=True, help="能证明做对了的命令")
    add.add_argument("--artifact", default="", help="产物路径")

    run = sub.add_parser("run", help="在隔离目录执行任务并跑验收")
    run.add_argument("task_id")

    sub.add_parser("status", help="列出任务板")
    sub.add_parser("doctor", help="检查运行环境")

    args = parser.parse_args()

    if args.command == "add":
        task = core.create_task(args.title, args.agent, args.accept, args.artifact)
        print(f"已创建 {task['id']}：{task['title']}")
        print(f"  验收命令：{task['accept']}")
        print(f"  下一步：anwp run {task['id']}")

    elif args.command == "run":
        result = core.run_task(args.task_id)
        print(f"任务：{result['task']}  agent：{result['agent']}")
        print(f"隔离方式：{result['isolation']}")
        print(f"工作目录：{result['workdir']}")
        print(f"验收：{'通过' if result['passed'] else '未通过'}")
        if result["generation"]["stderr"].strip():
            print("Agent 输出（stderr）：")
            print(result["generation"]["stderr"].strip())
        if result["acceptance"]["stdout"].strip():
            print(result["acceptance"]["stdout"].strip())
        print(result["reminder"])
        sys.exit(0 if result["passed"] else 1)

    elif args.command == "status":
        tasks = core.parse_tasks()
        if not tasks:
            print("任务板为空")
        for task in tasks:
            print(f"[{task['status']}] {task['id']} {task['title']} — {task['owner']}")

    elif args.command == "doctor":
        print(f"任务板：{core.board_path()}")
        print(f"存在：{core.board_path().exists()}")
        print("可用 agent CLI：")
        for agent, command in core.AGENT_COMMANDS.items():
            found = Path(command[0]).exists() or shutil.which(command[0]) is not None
            print(f"  {agent}: {command[0]} {'可用' if found else '未找到'}")


if __name__ == "__main__":
    main()
