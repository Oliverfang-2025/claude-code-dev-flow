import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
POWERSHELL = shutil.which("powershell")
PY_LAUNCHER = shutil.which("py")


FLOW_TEMPLATE = """# Dev-Flow state

| # | Phase | Status | Evidence | Updated |
|---|---|---|---|---|
| 01 | Design | pending |  |  |
"""


@unittest.skipIf(POWERSHELL is None, "PowerShell is not available")
class PowerShellWrapperTests(unittest.TestCase):
    def _run(self, args, *, cwd: Path, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
        merged_env = os.environ.copy()
        if env:
            merged_env.update(env)
        return subprocess.run(
            [POWERSHELL, "-NoProfile", "-ExecutionPolicy", "Bypass", *args],
            cwd=cwd,
            env=merged_env,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )

    def test_set_phase_wrapper_rejects_terminal_status_without_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            state_file = project / "demo-flow-state.md"
            state_file.write_text(FLOW_TEMPLATE, encoding="utf-8", newline="\n")

            result = self._run(
                [
                    "-File",
                    str(ROOT / "scripts" / "dev-flow-set-phase.ps1"),
                    "-StateFile",
                    str(state_file),
                    "-Phase",
                    "01",
                    "-Status",
                    "completed",
                ],
                cwd=project,
                env={"DEVFLOW_PYTHON": PY_LAUNCHER or "py"},
            )

            self.assertNotEqual(0, result.returncode, result.stdout)
            self.assertIn("requires non-empty -Evidence", result.stdout)
            self.assertIn("| 01 | Design | pending |", state_file.read_text(encoding="utf-8"))

    @unittest.skipIf(PY_LAUNCHER is None, "Windows py launcher is not available")
    def test_doctor_wrapper_supports_config_parameter_with_py_launcher(self):
        if shutil.which("git") is None:
            self.skipTest("git is not available")

        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            (project / ".dev-flow").mkdir()
            (project / "PLAN").mkdir()
            (project / "skills" / "dev-flow").mkdir(parents=True)
            (project / "skills" / "dev-flow" / "SKILL.md").write_text("---\nname: dev-flow\n---\n", encoding="utf-8")
            (project / ".dev-flow" / "config.md").write_text(
                """---
project:
  name: demo-flow-app
  default_branch: main
stack:
  language: python
build:
  backend_full: "py --version"
paths:
  plan_dir: "PLAN"
---
""",
                encoding="utf-8",
                newline="\n",
            )

            subprocess.run(["git", "init"], cwd=project, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            subprocess.run(["git", "config", "core.hooksPath", ".githooks"], cwd=project, check=True)
            hook_dir = project / ".githooks"
            hook_dir.mkdir()
            (hook_dir / "pre-commit").write_text("# DEVFLOW_HOOK\n", encoding="utf-8", newline="\n")

            result = self._run(
                ["-File", str(ROOT / "scripts" / "doctor.ps1"), "-Config", ".dev-flow/config.md"],
                cwd=project,
            )

            self.assertEqual(0, result.returncode, result.stdout)
            self.assertIn("=== dev-flow doctor ===", result.stdout)
            self.assertIn("OK   pre-commit hook enabled", result.stdout)


if __name__ == "__main__":
    unittest.main()
