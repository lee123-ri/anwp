"""ANWP 控制层：任务解析、落板、隔离执行、验收与状态回写。

所有入口（CLI / Web / Telegram）都调用这里，入口之间不互相依赖。
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STATUSES = ["待认领", "进行中", "待验收", "已完成"]
AGENT_COMMANDS = {
    "echo": ["/bin/echo"],          # 本地干跑，不消耗任何模型额度
    "codex": ["codex", "exec"],
    "claude": ["claude", "-p"],
    "gemini": ["gemini", "-p"],
}


def board_path(root: Path = ROOT) -> Path:
    return root / "docs/board.md"


def read_board(root: Path = ROOT) -> str:
    return board_path(root).read_text(encoding="utf-8")


def write_board(text: str, root: Path = ROOT) -> None:
    board_path(root).write_text(text, encoding="utf-8")


def next_task_id(root: Path = ROOT) -> str:
    ids = [int(m.group(1)) for m in re.finditer(r"^###\s+T-(\d+)\b", read_board(root), re.M)]
    return f"T-{max(ids, default=0) + 1:03d}"


def parse_tasks(root: Path = ROOT) -> list[dict]:
    tasks, status, current = [], None, None
    for line in read_board(root).splitlines():
        if line.startswith("## "):
            status = line[3:].strip()
        elif line.startswith("### "):
            if current:
                tasks.append(current)
            m = re.match(r"###\s+(\S+)\s*(.*)", line)
            current = {
                "id": m.group(1) if m else "",
                "title": m.group(2) if m else line[4:].strip(),
                "status": status or "",
                "owner": "",
                "accept": "",
                "artifact": "",
            }
        elif current and line.startswith("- "):
            key, sep, value = line[2:].partition(":")
            if sep and key.strip() in {"owner", "accept", "artifact"}:
                current[key.strip()] = value.strip()
    if current:
        tasks.append(current)
    return tasks


def find_task(task_id: str, root: Path = ROOT) -> dict | None:
    return next((t for t in parse_tasks(root) if t["id"] == task_id), None)


def _insert_into_section(text: str, section: str, block: str) -> str:
    marker = f"## {section}\n"
    start = text.find(marker)
    if start < 0:
        raise ValueError(f"任务板缺少章节：{section}")
    insert_at = start + len(marker)
    following = text.find("\n## ", insert_at)
    if following >= 0:
        insert_at = following + 1
    return text[:insert_at] + block + text[insert_at:]


def create_task(title: str, agent: str = "codex", accept: str = "", artifact: str = "",
                root: Path = ROOT) -> dict:
    if not title.strip():
        raise ValueError("任务标题不能为空")
    if not accept.strip():
        raise ValueError("缺少验收命令：派给 Agent 的活必须能证明做对了")
    task_id = next_task_id(root)
    block = (
        f"### {task_id} {title.strip()}\n"
        f"- owner: agent:{agent}\n"
        f"- accept: {accept.strip()}\n"
        f"- artifact: {artifact.strip()}\n\n"
    )
    write_board(_insert_into_section(read_board(root), "待认领", block), root)
    return find_task(task_id, root)


def move_task(task_id: str, status: str, root: Path = ROOT) -> bool:
    if status not in STATUSES:
        raise ValueError(f"未知状态：{status}")
    text = read_board(root)
    match = re.search(rf"^###\s+{re.escape(task_id)}\b.*?(?=^###\s|^##\s|\Z)", text, re.M | re.S)
    if not match:
        return False
    block = match.group(0)
    text = text[:match.start()] + text[match.end():]
    write_board(_insert_into_section(text, status, block.rstrip() + "\n\n"), root)
    return True


def isolate(task_id: str, root: Path = ROOT) -> tuple[Path, str]:
    target = root.parent / f"anwp-{task_id}"
    if target.exists():
        return target, "复用已有隔离目录"
    if (root / ".git").exists():
        subprocess.run(["git", "worktree", "add", str(target), "-b", f"task/{task_id}"],
                       cwd=root, check=True, capture_output=True, text=True)
        return target, "git worktree"
    shutil.copytree(root, target, ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"))
    return target, "目录副本（当前目录不是 git 仓库）"


def run_task(task_id: str, root: Path = ROOT, timeout: int = 300) -> dict:
    task = find_task(task_id, root)
    if not task:
        raise ValueError(f"找不到任务 {task_id}")
    if not task["accept"]:
        raise ValueError(f"{task_id} 缺少验收命令，不能执行")

    agent = task["owner"].removeprefix("agent:") or "codex"
    command = AGENT_COMMANDS.get(agent)
    if not command:
        raise ValueError(f"未知 agent：{agent}；可选 {', '.join(AGENT_COMMANDS)}")

    workdir, isolation = isolate(task_id, root)
    prompt = (
        f"{task['title']}\n\n"
        f"验收命令：{task['accept']}\n"
        f"产物路径：{task['artifact'] or '未指定'}\n"
        f"项目规则见 AGENTS.md；不要自行合并。"
    )

    try:
        generated = subprocess.run(command + [prompt], cwd=workdir,
                                   capture_output=True, text=True, timeout=timeout)
        generation = {"exit_code": generated.returncode, "stdout": generated.stdout,
                      "stderr": generated.stderr}
    except FileNotFoundError:
        generation = {"exit_code": 127, "stdout": "",
                      "stderr": f"未找到 CLI：{command[0]}，请安装或改用 echo 干跑"}
    except subprocess.TimeoutExpired:
        generation = {"exit_code": 124, "stdout": "", "stderr": f"执行超时（{timeout}s）"}

    accepted = subprocess.run([sys.executable, "scripts/accept.py", task_id],
                              cwd=workdir, capture_output=True, text=True)
    passed = accepted.returncode == 0 and generation["exit_code"] == 0
    move_task(task_id, "待验收" if passed else "进行中", root)

    return {
        "task": task_id,
        "agent": agent,
        "isolation": isolation,
        "workdir": str(workdir),
        "passed": passed,
        "generation": generation,
        "acceptance": {"exit_code": accepted.returncode, "stdout": accepted.stdout,
                       "stderr": accepted.stderr},
        "reminder": "请补写经验卡到 docs/solutions/，并由人确认后再合并。",
    }


def handle_task(raw: str, source: str = "cli", root: Path = ROOT) -> dict:
    """统一入口：预留给 Web / Telegram 适配器，当前简单解析一行文本。"""
    parts = raw.strip().split(maxsplit=1)
    if len(parts) != 2:
        raise ValueError("格式：任务标题 --accept 验收命令（可选 --agent codex --artifact 路径）")
    title, rest = parts
    agent = "codex"
    artifact = ""
    accept = ""
    tokens = rest.split()
    i = 0
    while i < len(tokens):
        if tokens[i] == "--agent" and i + 1 < len(tokens):
            agent = tokens[i + 1]; i += 2
        elif tokens[i] == "--artifact" and i + 1 < len(tokens):
            artifact = tokens[i + 1]; i += 2
        elif tokens[i] == "--accept" and i + 1 < len(tokens):
            accept = tokens[i + 1]; i += 2
        else:
            i += 1
    task = create_task(title, agent=agent, accept=accept, artifact=artifact, root=root)
    return {"source": source, "task": task}
