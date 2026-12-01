#!/usr/bin/env python3
"""跑任务卡里的验收命令，并把结果留痕到 docs/acceptance/。"""
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_data import parse_board


def main(task_id):
    task = next((t for t in parse_board() if t["id"] == task_id), None)
    if not task:
        print(f"找不到任务 {task_id}", file=sys.stderr)
        return 2
    command = task["accept"]
    if not command or command in {"无", "none", "N/A"}:
        print(f"任务 {task_id} 没有验收命令，不能派给 Agent", file=sys.stderr)
        return 2

    result = subprocess.run(command, shell=True, cwd=ROOT, capture_output=True, text=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    folder = ROOT / "docs/acceptance"
    folder.mkdir(parents=True, exist_ok=True)
    out = folder / f"{task_id}-{stamp}.md"
    out.write_text(
        f"# {task_id} 验收记录\n\n"
        f"- time: {datetime.now(timezone.utc).isoformat(timespec='seconds')}\n"
        f"- command: `{command}`\n"
        f"- exit_code: {result.returncode}\n\n"
        f"## stdout\n\n```\n{result.stdout}\n```\n\n"
        f"## stderr\n\n```\n{result.stderr}\n```\n",
        encoding="utf-8",
    )
    status = "通过" if result.returncode == 0 else "未通过"
    print(f"{task_id} {status}，记录：{out.relative_to(ROOT)}")
    if result.stdout.strip():
        print(result.stdout.strip())
    if result.stderr.strip():
        print(result.stderr.strip(), file=sys.stderr)
    return result.returncode


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("用法：python3 scripts/accept.py T-001", file=sys.stderr)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
