import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
POWERSHELL = shutil.which("powershell")
BASH = shutil.which("bash")


def make_version_fixture(project: Path, script_name: str) -> None:
    (project / "scripts").mkdir()
    shutil.copy2(ROOT / "scripts" / script_name, project / "scripts" / script_name)
    (project / "package.json").write_text('{"name":"fixture","version":"1.0.0"}\n', encoding="utf-8", newline="\n")
    (project / ".version-bump.json").write_text(
        json.dumps(
            {
                "currentVersion": "1.0.0",
                "files": [{"path": "package.json", "field": "version"}],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
        newline="\n",
    )


def package_version(project: Path) -> str:
    return json.loads((project / "package.json").read_text(encoding="utf-8"))["version"]


class VersionScriptTests(unittest.TestCase):
    @unittest.skipIf(POWERSHELL is None, "PowerShell is not available")
    def test_powershell_validate_only_does_not_bump_version(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            project = Path(tmp)
            make_version_fixture(project, "bump-version.ps1")

            result = subprocess.run(
                [POWERSHELL, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "scripts/bump-version.ps1", "--validate-only"],
                cwd=project,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

            self.assertEqual(0, result.returncode, result.stdout)
            self.assertIn("Version validation passed: 1.0.0", result.stdout)
            self.assertEqual("1.0.0", package_version(project))

    @unittest.skipIf(POWERSHELL is None, "PowerShell is not available")
    def test_powershell_unknown_argument_fails_without_bumping(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            project = Path(tmp)
            make_version_fixture(project, "bump-version.ps1")

            result = subprocess.run(
                [POWERSHELL, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "scripts/bump-version.ps1", "--definitely-unknown"],
                cwd=project,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

            self.assertNotEqual(0, result.returncode, result.stdout)
            self.assertIn("Unknown argument: --definitely-unknown", result.stdout)
            self.assertEqual("1.0.0", package_version(project))

    @unittest.skipIf(BASH is None, "bash is not available")
    def test_bash_validate_only_does_not_bump_version(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            project = Path(tmp)
            make_version_fixture(project, "bump-version.sh")

            result = subprocess.run(
                [BASH, "scripts/bump-version.sh", "--validate-only"],
                cwd=project,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

            self.assertEqual(0, result.returncode, result.stdout)
            self.assertIn("Version validation passed: 1.0.0", result.stdout)
            self.assertEqual("1.0.0", package_version(project))


if __name__ == "__main__":
    unittest.main()
