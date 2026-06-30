import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / "hooks" / "pre-commit"

FLOW_STATE_PENDING_09 = """# Dev-Flow state

> preset: standard

| # | Phase | Status | Evidence | Updated |
|---|---|---|---|---|
| 07 | Code Review | completed | review passed | 2026-06-29 10:00:00 |
| 09 | Merge Verify | pending |  |  |
| 10 | Commit | pending |  |  |
"""

FLOW_STATE_COMPLETED_09 = """# Dev-Flow state

> preset: standard

| # | Phase | Status | Evidence | Updated |
|---|---|---|---|---|
| 07 | Code Review | completed | review passed | 2026-06-29 10:00:00 |
| 09 | Merge Verify | completed | merge verify passed | 2026-06-29 11:00:00 |
| 10 | Commit | pending |  |  |
"""


class PreCommitHookTests(unittest.TestCase):
    def setUp(self):
        if shutil.which("git") is None:
            self.skipTest("git is not available")

    def _run(self, args, *, cwd: Path, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
        merged_env = os.environ.copy()
        merged_env["PATH"] = f"{Path(sys.executable).parent}{os.pathsep}{merged_env.get('PATH', '')}"
        if env:
            merged_env.update(env)
        return subprocess.run(
            args,
            cwd=cwd,
            env=merged_env,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )

    def _init_repo(self, project: Path) -> None:
        self._run(["git", "init"], cwd=project)
        self._run(["git", "config", "user.email", "dev-flow-test@example.invalid"], cwd=project)
        self._run(["git", "config", "user.name", "Dev Flow Test"], cwd=project)
        self._run(["git", "config", "core.autocrlf", "false"], cwd=project)
        self._run(["git", "config", "core.hooksPath", ".githooks"], cwd=project)
        hook_dir = project / ".githooks"
        hook_dir.mkdir()
        hook_target = hook_dir / "pre-commit"
        hook_target.write_text(HOOK.read_text(encoding="utf-8"), encoding="utf-8", newline="\n")
        hook_target.chmod(0o755)

    def _stage_flow_state(self, project: Path, text: str) -> None:
        plan_dir = project / "PLAN"
        plan_dir.mkdir()
        (plan_dir / "demo-flow-state.md").write_text(text, encoding="utf-8", newline="\n")
        result = self._run(["git", "add", "PLAN/demo-flow-state.md"], cwd=project)
        self.assertEqual(0, result.returncode, result.stdout)

    def test_incomplete_phase_09_blocks_commit(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            self._init_repo(project)
            self._stage_flow_state(project, FLOW_STATE_PENDING_09)

            result = self._run(["git", "commit", "-m", "test: incomplete phase"], cwd=project)

            self.assertNotEqual(0, result.returncode, result.stdout)
            self.assertIn("Required Phase 09 must be completed before commit", result.stdout)

    def test_completed_phase_09_allows_commit_with_later_phases_pending(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            self._init_repo(project)
            self._stage_flow_state(project, FLOW_STATE_COMPLETED_09)

            result = self._run(["git", "commit", "-m", "test: completed gate"], cwd=project)

            self.assertEqual(0, result.returncode, result.stdout)

    def test_template_flow_state_does_not_trigger_phase_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            self._init_repo(project)
            template_dir = project / "state"
            template_dir.mkdir()
            (template_dir / "flow-state.md").write_text(FLOW_STATE_PENDING_09, encoding="utf-8", newline="\n")
            result = self._run(["git", "add", "state/flow-state.md"], cwd=project)
            self.assertEqual(0, result.returncode, result.stdout)

            result = self._run(["git", "commit", "-m", "test: template flow state"], cwd=project)

            self.assertEqual(0, result.returncode, result.stdout)

    def test_config_switch_can_warn_instead_of_blocking(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            self._init_repo(project)
            (project / ".dev-flow").mkdir()
            (project / ".dev-flow" / "config.md").write_text(
                "---\ncommit:\n  block_incomplete_phase_commit: false\n---\n",
                encoding="utf-8",
                newline="\n",
            )
            self._stage_flow_state(project, FLOW_STATE_PENDING_09)

            result = self._run(["git", "commit", "-m", "test: config switch"], cwd=project)

            self.assertEqual(0, result.returncode, result.stdout)
            self.assertIn("WARNING: dev-flow commit gate failed", result.stdout)

    def test_devflow_bypass_allows_commit_and_writes_audit_log(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            self._init_repo(project)
            self._stage_flow_state(project, FLOW_STATE_PENDING_09)

            result = self._run(
                ["git", "commit", "-m", "test: bypass"],
                cwd=project,
                env={"DEVFLOW_BYPASS": "1", "DEVFLOW_BYPASS_REASON": "unit-test emergency"},
            )

            self.assertEqual(0, result.returncode, result.stdout)
            audit_log = project / ".dev-flow" / "pre-commit-bypass.log"
            self.assertTrue(audit_log.exists())
            self.assertIn("unit-test emergency", audit_log.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
