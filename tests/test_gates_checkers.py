"""gates checkers 单测：临时 git 仓库中构造场景，验证退出码与输出协议。

退出码协议：0 = 无 FAIL；1 = 有 FAIL；2 = 前置不满足。
输出协议：stdout 为 JSON 数组，元素含 checker/severity/file/message。
"""
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GATES = ROOT / "scripts" / "gates" / "checkers"


def run_checker(name, cwd, *args):
    proc = subprocess.run(
        ["node", str(GATES / f"{name}.cjs"), "--json", *args],
        cwd=str(cwd), capture_output=True, text=True, timeout=60,
        encoding="utf-8",
    )
    findings = json.loads(proc.stdout) if proc.stdout.strip() else []
    return proc.returncode, findings


def git(cwd, *args):
    subprocess.run(["git", *args], cwd=str(cwd), check=True, capture_output=True, text=True)


class TempRepo(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)
        git(self.repo, "init", "-b", "main")
        git(self.repo, "config", "user.email", "t@t")
        git(self.repo, "config", "user.name", "t")
        (self.repo / ".gitignore").write_text(".dev-flow/\n", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def commit(self, msg="wip"):
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-m", msg, "--no-verify", "--no-gpg-sign")

    def stage(self, relpath, content):
        p = self.repo / relpath
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8", newline="\n")
        git(self.repo, "add", str(relpath))


class SensitiveOutputTests(TempRepo):
    def test_password_leak_fails(self):
        self.stage("app.py", 'password = "hunter2secret"\n')
        code, findings = run_checker("sensitive-output", self.repo, "--staged")
        self.assertEqual(code, 1)
        self.assertTrue(any(f["severity"] == "FAIL" and f["line"] == 1 for f in findings))
        # 不回显命中值
        self.assertNotIn("hunter2secret", json.dumps(findings))

    def test_env_placeholder_exempt(self):
        self.stage("app.py", 'password = os.environ["APP_PASSWORD"]\n')
        code, _ = run_checker("sensitive-output", self.repo, "--staged")
        self.assertEqual(code, 0)

    def test_jwt_fails(self):
        self.stage("notes.md", "token: eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.dBjftJeZ4CVPmB92K27uhbUJU1p1r_wW1gFWFOEjXk\n")
        code, _ = run_checker("sensitive-output", self.repo, "--staged")
        self.assertEqual(code, 1)


class GovernanceLinkTests(TempRepo):
    def test_dead_link_fails(self):
        self.stage("docs/guide.md", "see [detail](./missing.md) and [ok](./here.md)\n")
        (self.repo / "docs" / "here.md").write_text("ok", encoding="utf-8")
        git(self.repo, "add", "-A")
        code, findings = run_checker("governance-link", self.repo, "--staged")
        self.assertEqual(code, 1)
        self.assertEqual(findings[0]["file"], "docs/guide.md")

    def test_external_and_anchor_skipped(self):
        self.stage("docs/guide.md", "[site](https://example.com/a) and [sec](#top)\n")
        code, _ = run_checker("governance-link", self.repo, "--staged")
        self.assertEqual(code, 0)

    def test_roots_mode_full_scan(self):
        (self.repo / "docs").mkdir()
        (self.repo / "docs" / "a.md").write_text("[x](./nope.md)\n", encoding="utf-8")
        code, _ = run_checker("governance-link", self.repo, "--roots", "docs")
        self.assertEqual(code, 1)


class ConfigDriftTests(TempRepo):
    def test_missing_required_key_fails(self):
        cfg = self.repo / ".dev-flow"
        cfg.mkdir(exist_ok=True)
        (cfg / "config.md").write_text(
            "---\nproject:\n  name: demo-app\nstack:\n  language: java\n---\n",
            encoding="utf-8", newline="\n")
        code, findings = run_checker("config-drift", self.repo)
        self.assertEqual(code, 1)
        msgs = " ".join(f["message"] for f in findings)
        self.assertIn("default_branch", msgs)

    def test_placeholder_value_fails(self):
        cfg = self.repo / ".dev-flow"
        cfg.mkdir(exist_ok=True)
        (cfg / "config.md").write_text(
            "---\nproject:\n  name: my-project\n  default_branch: main\n"
            "stack:\n  language: java\nbuild:\n  backend_full: \"mvn -v\"\n"
            "paths:\n  plan_dir: \"PLAN/\"\n---\n",
            encoding="utf-8", newline="\n")
        code, _ = run_checker("config-drift", self.repo)
        self.assertEqual(code, 1)

    def test_valid_config_passes(self):
        cfg = self.repo / ".dev-flow"
        cfg.mkdir(exist_ok=True)
        (cfg / "config.md").write_text(
            "---\nproject:\n  name: demo-app\n  default_branch: main\n"
            "stack:\n  language: java\nbuild:\n  backend_full: \"mvn -v\"\n"
            "paths:\n  plan_dir: \"PLAN/\"\n---\n",
            encoding="utf-8", newline="\n")
        code, _ = run_checker("config-drift", self.repo)
        self.assertEqual(code, 0)


class IntegrationHygieneTests(TempRepo):
    def test_default_suite_remote_db_fails(self):
        self.stage("src/order.test.js", 'const c = require("redis").createClient("redis://prod-cache.bigco.com:6379");\n')
        code, _ = run_checker("integration-hygiene", self.repo, "--staged")
        self.assertEqual(code, 1)

    def test_localhost_exempt(self):
        self.stage("src/order.test.js", 'fetch("http://localhost:8080/api")\n')
        code, _ = run_checker("integration-hygiene", self.repo, "--staged")
        self.assertEqual(code, 0)

    def test_live_tagged_is_info(self):
        self.stage("tests/integration/order.it.test.js", 'fetch("https://api.bigco.com/v1")\n')
        code, findings = run_checker("integration-hygiene", self.repo, "--staged")
        self.assertEqual(code, 0)
        self.assertTrue(all(f["severity"] == "INFO" for f in findings))


class EvidenceReportTests(TempRepo):
    GOOD = (
        "| 验证项 | 证据 | 结论 |\n|---|---|---|\n"
        "| 编译 | mvn output log | PASS |\n| E2E | 6/6 spec | PASS |\n"
    )

    def test_good_report_passes(self):
        d = self.repo / ".reports" / "completion"
        d.mkdir(parents=True)
        (d / "task-a.md").write_text(self.GOOD, encoding="utf-8")
        code, _ = run_checker("evidence-report", self.repo)
        self.assertEqual(code, 0)

    def test_todo_evidence_fails(self):
        d = self.repo / ".reports" / "completion"
        d.mkdir(parents=True)
        (d / "task-a.md").write_text(
            "| 验证项 | 证据 | 结论 |\n|---|---|---|\n| 编译 | TODO | PASS |\n",
            encoding="utf-8")
        code, findings = run_checker("evidence-report", self.repo)
        self.assertEqual(code, 1)
        self.assertIn("证据列", findings[0]["message"])

    def test_bypass_without_reason_fails(self):
        d = self.repo / ".reports" / "completion"
        d.mkdir(parents=True)
        (d / "task-a.md").write_text(
            "| 验证项 | 证据 | 结论 |\n|---|---|---|\n| 编译 | log x | BYPASS |\n",
            encoding="utf-8")
        code, findings = run_checker("evidence-report", self.repo)
        self.assertEqual(code, 1)
        self.assertTrue(any("BYPASS" in f["message"] for f in findings))


class UnitTestsCheckerTests(TempRepo):
    def write_config(self, unit=None, integration=None, coverage=None):
        cfg = self.repo / ".dev-flow"
        cfg.mkdir(exist_ok=True)
        lines = ["---", "project:", "  name: demo-app", "build:"]
        if unit is not None:
            lines.append('  unit_test: "%s"' % unit)
        if integration is not None:
            lines.append('  integration_test: "%s"' % integration)
        if coverage is not None:
            lines.append('  coverage_check: "%s"' % coverage)
        lines.append("---")
        (cfg / "config.md").write_text(chr(10).join(lines) + chr(10), encoding="utf-8", newline="\n")

    def test_skip_when_not_configured(self):
        self.write_config()
        code, findings = run_checker("unit-tests", self.repo)
        self.assertEqual(code, 2)  # SKIP 语义：未配置 ≠ 通过
        self.assertTrue(any("SKIP" in f["message"] or f["severity"] == "INFO" for f in findings))

    def test_pass_on_success(self):
        self.write_config(unit="exit 0")
        code, findings = run_checker("unit-tests", self.repo)
        self.assertEqual(code, 0)
        self.assertTrue(any("单测 通过" in f["message"] for f in findings))

    def test_fail_on_nonzero_exit(self):
        self.write_config(unit="echo boom && exit 1")
        code, findings = run_checker("unit-tests", self.repo)
        self.assertEqual(code, 1)
        fail = [f for f in findings if f["severity"] == "FAIL"][0]
        self.assertIn("单测 失败", fail["message"])
        self.assertIn("boom", fail["message"])  # 输出尾行进诊断

    def test_coverage_check_fail_reported(self):
        self.write_config(unit="exit 0", coverage="exit 3")
        code, findings = run_checker("unit-tests", self.repo)
        self.assertEqual(code, 1)
        self.assertTrue(any("覆盖率断言 失败" in f["message"] for f in findings))

    def test_zero_tests_exit5_warns_not_fails(self):
        # exit 5 = unittest/pytest "没有收集到测试" 约定码 → WARN（冷启动不硬卡），非 FAIL
        self.write_config(unit="exit 5")
        code, findings = run_checker("unit-tests", self.repo)
        self.assertEqual(code, 0)
        self.assertTrue(any(f["severity"] == "WARN" and "未收集到任何测试" in f["message"] for f in findings))


class WorktreeOwnershipTests(TempRepo):
    def test_code_change_on_main_fails(self):
        self.commit("init")
        self.stage("src/App.java", "class App {}\n")
        code, findings = run_checker("worktree-ownership", self.repo, "--staged")
        self.assertEqual(code, 1)
        self.assertIn("受保护分支", findings[0]["message"])

    def test_doc_change_on_main_warns(self):
        self.commit("init")
        self.stage("README.md", "docs only\n")
        code, findings = run_checker("worktree-ownership", self.repo, "--staged")
        self.assertEqual(code, 0)
        self.assertEqual(findings[0]["severity"], "WARN")

    def test_feature_branch_passes(self):
        self.commit("init")
        git(self.repo, "checkout", "-b", "feature/x")
        self.stage("src/App.java", "class App {}\n")
        code, _ = run_checker("worktree-ownership", self.repo, "--staged")
        self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
