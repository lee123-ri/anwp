"""控制层自测：不调用真实模型，只用 echo 干跑。"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import core

BOARD = """# 任务板

## 待认领

## 进行中

## 待验收

## 已完成
"""


class CoreTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "docs").mkdir()
        (self.root / "docs/board.md").write_text(BOARD, encoding="utf-8")
        scripts = self.root / "scripts"
        scripts.mkdir()
        (scripts / "accept.py").write_text("import sys\nsys.exit(0)\n", encoding="utf-8")
        (self.root / "AGENTS.md").write_text("# test\n", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_create_and_move(self):
        task = core.create_task("写交付清单", agent="echo", accept="true",
                                artifact="docs/x.md", root=self.root)
        self.assertEqual(task["id"], "T-001")
        self.assertEqual(task["status"], "待认领")
        self.assertTrue(core.move_task("T-001", "待验收", self.root))
        self.assertEqual(core.find_task("T-001", self.root)["status"], "待验收")

    def test_reject_empty_accept(self):
        with self.assertRaises(ValueError):
            core.create_task("无验收", accept="", root=self.root)

    def test_run_with_echo(self):
        core.create_task("干跑任务", agent="echo", accept="true", root=self.root)
        result = core.run_task("T-001", root=self.root)
        self.assertTrue(result["passed"])
        self.assertEqual(core.find_task("T-001", self.root)["status"], "待验收")


if __name__ == "__main__":
    unittest.main()
