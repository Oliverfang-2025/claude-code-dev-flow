import io
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import dev_flow_security_gate


class DevFlowSecurityGateTests(unittest.TestCase):
    def _write_config(self, project: Path, body: str) -> Path:
        config_dir = project / ".dev-flow"
        config_dir.mkdir()
        config_path = config_dir / "config.md"
        config_path.write_text(body, encoding="utf-8")
        return config_path

    def test_missing_scan_tools_warns_and_skips(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            config_path = self._write_config(project, "---\nproject:\n  name: demo\n---\n")
            output = io.StringIO()

            exit_code = dev_flow_security_gate.run_security_gate(config_path, stdout=output)

            self.assertEqual(0, exit_code)
            self.assertIn("WARN security.scan_tools not configured", output.getvalue())

    def test_configured_scan_tool_is_executed(self):
        python_exe = sys.executable.replace("\\", "/")
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            config_path = self._write_config(
                project,
                f"""---
security:
  scan_tools:
    python_version:
      type: custom
      command: '"{python_exe}" --version'
      report: ".reports/security/python-version.txt"
---
""",
            )
            output = io.StringIO()
            cwd = Path.cwd()
            try:
                os.chdir(project)
                exit_code = dev_flow_security_gate.run_security_gate(config_path, stdout=output)
            finally:
                os.chdir(cwd)

            self.assertEqual(0, exit_code)
            self.assertIn("RUN python_version type=custom", output.getvalue())
            self.assertIn("OK python_version", output.getvalue())

    def test_failing_scan_tool_fails_gate(self):
        python_exe = sys.executable.replace("\\", "/")
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            config_path = self._write_config(
                project,
                f"""---
security:
  scan_tools:
    failing_tool:
      type: custom
      command: '"{python_exe}" -c "import sys; sys.exit(7)"'
---
""",
            )
            output = io.StringIO()
            cwd = Path.cwd()
            try:
                os.chdir(project)
                exit_code = dev_flow_security_gate.run_security_gate(config_path, stdout=output)
            finally:
                os.chdir(cwd)

            self.assertEqual(1, exit_code)
            self.assertIn("FAIL failing_tool exit=7", output.getvalue())


if __name__ == "__main__":
    unittest.main()
