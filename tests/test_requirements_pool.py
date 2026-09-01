"""需求池模块单测：init-pool / new-requirement / check-pool 全链路。

模拟项目根（临时目录），脚本从本仓 modules/requirements/ 取。
"""
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / "modules" / "requirements"


def find_git_bash():
    """Windows 下优先 Git Bash（System32\bash.exe 是 WSL，不认 D:/ 路径）；非 Windows 直接 bash。"""
    if os.name != "nt":
        return "bash"
    git_exe = shutil.which("git")
    if git_exe:
        candidate = Path(git_exe).resolve().parent.parent / "bin" / "bash.exe"
        if candidate.exists():
            return str(candidate)
    bash_exe = shutil.which("bash")
    if bash_exe and "system32" not in bash_exe.lower():
        return bash_exe
    raise unittest.SkipTest("Git Bash not found; pool scripts require POSIX shell")


BASH = find_git_bash()


def run(cmd, cwd, **kw):
    # MSYS bash 不认 Windows 反斜杠路径，统一转 POSIX
    cmd = [str(c).replace("\\", "/") if isinstance(c, str) else c for c in cmd]
    return subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True,
                          timeout=120, encoding="utf-8", **kw)


class RequirementsPoolTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.proj = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def init_pool(self):
        return run([BASH, str(MOD / "init-pool.sh")], self.proj)

    def new_req(self, title, *extra):
        return run([BASH, str(MOD / "new-requirement.sh"), title, *extra], self.proj)

    def check_pool(self, *extra):
        return run(["node", str(MOD / "check-pool.cjs"), "--json", *extra], self.proj)

    def test_init_pool_idempotent(self):
        r1 = self.init_pool()
        self.assertEqual(r1.returncode, 0, r1.stderr)
        self.assertTrue((self.proj / "requirements" / "_meta" / "next-id.txt").exists())
        r2 = self.init_pool()
        self.assertEqual(r2.returncode, 0)
        self.assertIn("已存在", r2.stdout)

    def test_new_requirement_creates_entry_and_board_row(self):
        self.init_pool()
        r = self.new_req("标签模板客户解析", "FEATURE", "P1", "无", "AC_PENDING",
                         "label-template-resolution")
        self.assertEqual(r.returncode, 0, r.stderr)
        d = self.proj / "requirements" / "REQ-001-label-template-resolution"
        self.assertTrue((d / "PRD.md").exists())
        self.assertTrue((d / "STATUS.md").exists())
        prd = (d / "PRD.md").read_text(encoding="utf-8")
        self.assertIn("REQ-001", prd)
        self.assertNotIn("<标题>", prd)
        board = (self.proj / "requirements" / "README.md").read_text(encoding="utf-8")
        self.assertIn("REQ-001", board)
        self.assertEqual(
            (self.proj / "requirements" / "_meta" / "next-id.txt").read_text().strip(), "002")

    def test_new_requirement_rejects_bad_type(self):
        self.init_pool()
        r = self.new_req("x", "NOT_A_TYPE")
        self.assertNotEqual(r.returncode, 0)

    def test_new_requirement_requires_init(self):
        r = self.new_req("x")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("初始化", r.stderr)

    def test_check_pool_pass_after_entry(self):
        self.init_pool()
        self.new_req("演示需求", "TASK", "P2", "无", "DRAFT", "demo-task")
        r = self.check_pool()
        self.assertEqual(r.returncode, 0, r.stdout)
        out = json.loads(r.stdout)
        self.assertTrue(out["ok"])

    def test_check_pool_detects_missing_board_row(self):
        self.init_pool()
        self.new_req("演示需求", "TASK", "P2", "无", "DRAFT", "demo-task")
        # 模拟手工建目录未登记看板
        (self.proj / "requirements" / "REQ-002-orphan").mkdir()
        (self.proj / "requirements" / "REQ-002-orphan" / "PRD.md").write_text("x", encoding="utf-8")
        (self.proj / "requirements" / "REQ-002-orphan" / "STATUS.md").write_text("x", encoding="utf-8")
        r = self.check_pool()
        self.assertEqual(r.returncode, 1)
        out = json.loads(r.stdout)
        self.assertTrue(any("未在 README 看板登记" in f["message"] for f in out["findings"]))

    def test_check_pool_detects_bad_next_id(self):
        self.init_pool()
        self.new_req("演示需求", "TASK", "P2", "无", "DRAFT", "demo-task")
        (self.proj / "requirements" / "_meta" / "next-id.txt").write_text("001\n", encoding="utf-8")
        r = self.check_pool()
        self.assertEqual(r.returncode, 1)
        out = json.loads(r.stdout)
        self.assertTrue(any("next-id" in f["message"] for f in out["findings"]))

    def test_check_pool_detects_invalid_state(self):
        self.init_pool()
        self.new_req("演示需求", "TASK", "P2", "无", "DRAFT", "demo-task")
        status = self.proj / "requirements" / "REQ-001-demo-task" / "STATUS.md"
        status.write_text(
            status.read_text(encoding="utf-8").replace("| DRAFT |", "| NOT_A_STATE |"),
            encoding="utf-8")
        r = self.check_pool()
        self.assertEqual(r.returncode, 1)
        out = json.loads(r.stdout)
        self.assertTrue(any("规格状态非法" in f["message"] for f in out["findings"]))

    def test_check_pool_drift_warns_not_fails(self):
        self.init_pool()
        self.new_req("演示需求", "TASK", "P2", "无", "DRAFT", "demo-task")
        prd = self.proj / "requirements" / "REQ-001-demo-task" / "PRD.md"
        prd.write_text(prd.read_text(encoding="utf-8").replace(
            "- **规格状态**: DRAFT", "- **规格状态**: READY"), encoding="utf-8")
        r = self.check_pool()
        out = json.loads(r.stdout)
        self.assertTrue(any(f["severity"] == "WARN" and "漂移" in f["message"] for f in out["findings"]))


if __name__ == "__main__":
    unittest.main()
