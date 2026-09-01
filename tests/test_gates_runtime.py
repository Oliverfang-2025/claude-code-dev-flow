"""gates hook-dispatcher 与 verify-change 单测。

dispatcher：stdin payload → deny/allow 决策（fail-open 语义）。
verify-change：profile 路由、fingerprint CACHED、custom_checks、退出码。
"""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GATES = ROOT / "scripts" / "gates"

ENABLED_CONFIG = (
    "---\nproject:\n  name: demo-app\n  default_branch: main\n"
    "gates:\n  edit_hooks: true\n---\n"
)
DISABLED_CONFIG = (
    "---\nproject:\n  name: demo-app\n  default_branch: main\n---\n"
)


def git(cwd, *args):
    subprocess.run(["git", *args], cwd=str(cwd), check=True, capture_output=True, text=True)


class TempRepo(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)
        git(self.repo, "init", "-b", "main")
        git(self.repo, "config", "user.email", "t@t")
        git(self.repo, "config", "user.name", "t")

    def tearDown(self):
        self.tmp.cleanup()

    def write_config(self, text):
        cfg = self.repo / ".dev-flow"
        cfg.mkdir(exist_ok=True)
        (cfg / "config.md").write_text(text, encoding="utf-8", newline="\n")

    def dispatch(self, payload, enabled=True):
        if enabled:
            self.write_config(ENABLED_CONFIG)
        else:
            self.write_config(DISABLED_CONFIG)
        proc = subprocess.run(
            ["node", str(GATES / "hook-dispatcher.cjs"), "pre-tool"],
            cwd=str(self.repo), input=json.dumps(payload),
            capture_output=True, text=True, timeout=30, encoding="utf-8",
        )
        decision = None
        if proc.stdout.strip():
            try:
                out = json.loads(proc.stdout)
                decision = out.get("hookSpecificOutput", {}).get("permissionDecision")
            except json.JSONDecodeError:
                decision = None
        return proc.returncode, decision, proc.stdout

    def verify(self, profile, *args):
        return subprocess.run(
            ["node", str(GATES / "verify-change.cjs"), "--profile", profile, "--json", *args],
            cwd=str(self.repo), capture_output=True, text=True, timeout=300, encoding="utf-8",
        )


class HookDispatcherTests(TempRepo):
    def test_bom_write_denied(self):
        code, decision, out = self.dispatch({
            "tool_name": "Write",
            "tool_input": {"file_path": "a.py", "content": "\ufeffprint(1)"},
        })
        self.assertEqual(code, 0)
        self.assertEqual(decision, "deny")
        self.assertIn("BOM", out)

    def test_plaintext_secret_denied(self):
        code, decision, out = self.dispatch({
            "tool_name": "Write",
            "tool_input": {"file_path": "cfg.py", "content": 'api_key = "sk-1234567890abcdef"'},
        })
        self.assertEqual(decision, "deny")
        self.assertIn("凭据", out)

    def test_normal_edit_allowed(self):
        code, decision, _ = self.dispatch({
            "tool_name": "Write",
            "tool_input": {"file_path": "a.py", "content": "print('hello')"},
        })
        self.assertEqual(code, 0)
        self.assertIsNone(decision)

    def test_push_to_main_denied(self):
        code, decision, out = self.dispatch({
            "tool_name": "Bash",
            "tool_input": {"command": "git push origin main"},
        })
        self.assertEqual(decision, "deny")
        self.assertIn("受保护分支", out)

    def test_push_refspec_to_main_denied(self):
        _, decision, _ = self.dispatch({
            "tool_name": "Bash",
            "tool_input": {"command": "git push origin feature/x:main"},
        })
        self.assertEqual(decision, "deny")

    def test_push_feature_allowed(self):
        _, decision, _ = self.dispatch({
            "tool_name": "Bash",
            "tool_input": {"command": "git push origin feature/x"},
        })
        self.assertIsNone(decision)

    def test_gates_disabled_allows_everything(self):
        code, decision, _ = self.dispatch({
            "tool_name": "Bash",
            "tool_input": {"command": "git push origin main"},
        }, enabled=False)
        self.assertEqual(code, 0)
        self.assertIsNone(decision)

    def test_malformed_payload_fails_open(self):
        proc = subprocess.run(
            ["node", str(GATES / "hook-dispatcher.cjs"), "pre-tool"],
            cwd=str(self.repo), input="not-json",
            capture_output=True, text=True, timeout=30, encoding="utf-8",
        )
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(proc.stdout.strip(), "")


class VerifyChangeTests(TempRepo):
    def test_dev_profile_runs_sensitive_only(self):
        (self.repo / "README.md").write_text("x\n", encoding="utf-8")
        git(self.repo, "add", "-A")
        proc = self.verify("dev")
        run = json.loads(proc.stdout)
        names = [r["checker"] for r in run["results"]]
        self.assertEqual(names, ["sensitive-output"])
        self.assertEqual(proc.returncode, 0)

    def test_delivery_includes_unit_tests_skip(self):
        # 未配置 build.unit_test → unit-tests checker SKIP，不判 FAIL
        (self.repo / "README.md").write_text("x\n", encoding="utf-8")
        git(self.repo, "add", "-A")
        proc = self.verify("delivery", "--no-cache")
        run = json.loads(proc.stdout)
        names = [r["checker"] for r in run["results"]]
        self.assertIn("unit-tests", names)
        ut = [r for r in run["results"] if r["checker"] == "unit-tests"][0]
        self.assertEqual(ut["status"], "SKIP")

    def test_delivery_unit_test_failure_fails(self):
        self.write_config(
            "---\nproject:\n  name: demo-app\n  default_branch: main\n"
            "build:\n  unit_test: \"exit 1\"\n"
            "gates:\n  edit_hooks: false\n---\n"
        )
        (self.repo / "README.md").write_text("x\n", encoding="utf-8")
        git(self.repo, "add", "-A")
        proc = self.verify("delivery", "--no-cache")
        self.assertEqual(proc.returncode, 1)
        run = json.loads(proc.stdout)
        ut = [r for r in run["results"] if r["checker"] == "unit-tests"][0]
        self.assertEqual(ut["status"], "FAIL")

    def test_commit_profile_detects_secret(self):
        (self.repo / "app.py").write_text('password = "supersecret123"\n', encoding="utf-8")
        git(self.repo, "add", "-A")
        proc = self.verify("commit", "--no-cache")
        self.assertEqual(proc.returncode, 1)
        run = json.loads(proc.stdout)
        self.assertEqual(run["overall"], "FAIL")

    def test_fingerprint_cache_reuses_pass(self):
        (self.repo / "README.md").write_text("clean\n", encoding="utf-8")
        git(self.repo, "add", "-A")
        first = json.loads(self.verify("dev").stdout)
        self.assertEqual(first["overall"], "PASS")
        second = json.loads(self.verify("dev").stdout)
        self.assertEqual(second["overall"], "PASS")
        cached = [r for r in second["results"] if r["status"] == "CACHED"]
        self.assertEqual(len(cached), 1)

    def test_no_cache_reruns(self):
        (self.repo / "README.md").write_text("clean\n", encoding="utf-8")
        git(self.repo, "add", "-A")
        self.verify("dev")
        second = json.loads(self.verify("dev", "--no-cache").stdout)
        self.assertFalse(any(r["status"] == "CACHED" for r in second["results"]))

    def test_custom_checks_executed_in_delivery(self):
        self.write_config(
            "---\nproject:\n  name: demo-app\n  default_branch: main\n"
            "build:\n  backend_full: \"mvn -v\"\n"
            "paths:\n  plan_dir: \"PLAN/\"\n"
            "stack:\n  language: java\n"
            "gates:\n  edit_hooks: false\n"
            "  custom_checks:\n"
            "    - { id: always-fail, command: \"exit 1\", profile: delivery }\n"
            "---\n"
        )
        proc = self.verify("delivery", "--no-cache")
        self.assertEqual(proc.returncode, 1)
        run = json.loads(proc.stdout)
        custom = [r for r in run["results"] if r["checker"] == "custom:always-fail"]
        self.assertEqual(len(custom), 1)
        self.assertEqual(custom[0]["status"], "FAIL")

    def test_evidence_written(self):
        (self.repo / "README.md").write_text("clean\n", encoding="utf-8")
        git(self.repo, "add", "-A")
        self.verify("dev")
        runs = list((self.repo / ".dev-flow" / "evidence").glob("run-*.json"))
        self.assertEqual(len(runs), 1)
        saved = json.loads(runs[0].read_text(encoding="utf-8"))
        self.assertEqual(saved["overall"], "PASS")


if __name__ == "__main__":
    unittest.main()
