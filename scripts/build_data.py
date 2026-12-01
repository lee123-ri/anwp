#!/usr/bin/env python3
"""把 Markdown 真源转成静态网页读取的 JSON 快照。"""
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO_URL = "https://github.com/lee123-ri/anwp"


def _fields(line, keys):
    key, sep, value = line[2:].partition(":")
    if sep and key.strip() in keys:
        return key.strip(), value.strip()
    return None, None


def parse_board():
    text = (ROOT / "docs/board.md").read_text(encoding="utf-8")
    status, current, tasks = None, None, []
    for line in text.splitlines():
        if line.startswith("## "):
            status = line[3:].strip()
        elif line.startswith("### "):
            if current:
                tasks.append(current)
            match = re.match(r"###\s+(\S+)\s*(.*)", line)
            current = {
                "id": match.group(1) if match else "",
                "title": match.group(2) if match else line[4:].strip(),
                "status": status or "",
                "owner": "",
                "accept": "",
                "artifact": "",
            }
        elif current and line.startswith("- "):
            key, value = _fields(line, {"owner", "accept", "artifact"})
            if key:
                current[key] = value
    if current:
        tasks.append(current)
    return tasks


def parse_decisions():
    text = (ROOT / "docs/decisions.md").read_text(encoding="utf-8")
    current, items = None, []
    for line in text.splitlines():
        if line.startswith("## D-"):
            if current:
                items.append(current)
            parts = line[3:].split(maxsplit=2)
            current = {
                "id": parts[0] if parts else "",
                "date": parts[1] if len(parts) > 1 else "",
                "title": parts[2] if len(parts) > 2 else "",
                "context": "",
                "decision": "",
                "supersedes": "无",
            }
        elif current and line.startswith("- "):
            key, value = _fields(line, {"context", "decision", "supersedes"})
            if key:
                current[key] = value
    if current:
        items.append(current)
    return items


def parse_solutions():
    items = []
    folder = ROOT / "docs/solutions"
    for path in sorted(folder.glob("*.md")):
        if path.name.lower() == "readme.md":
            continue
        text = path.read_text(encoding="utf-8")
        title, lesson, task = path.stem, "", ""
        for line in text.splitlines():
            if line.startswith("# ") and not title:
                title = line[2:].strip()
            key, value = _fields(line, {"lesson", "task"})
            if key == "lesson":
                lesson = value
            elif key == "task":
                task = value
        items.append({
            "id": path.stem,
            "title": title,
            "lesson": lesson,
            "task": task,
            "path": f"docs/solutions/{path.name}",
        })
    return items


def build():
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "repo": REPO_URL,
        "tasks": parse_board(),
        "decisions": parse_decisions(),
        "solutions": parse_solutions(),
    }


if __name__ == "__main__":
    output = ROOT / "data/workbench.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(build(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    data = build()
    print(f"已写入 {output.relative_to(ROOT)}：{len(data['tasks'])} 个任务，"
          f"{len(data['decisions'])} 条决定，{len(data['solutions'])} 张经验卡")
