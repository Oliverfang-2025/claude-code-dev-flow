import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import dev_flow_doctor


class DevFlowDoctorTests(unittest.TestCase):
    def _init_git_repo(self, project: Path) -> None:
        if shutil.which("git") is None:
            self.skipTest("git is not available")
        subprocess.run(["git", "init"], cwd=project, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    def test_parse_frontmatter_handles_nested_yaml_and_required_fields(self):
        config_text = """---
project:
  name: demo
  default_branch: main
stack:
  language: python
build:
  backend_full: "python -m unittest"
  env_check:
    backend_port_check: "curl http://localhost:8000/health"
paths:
  plan_dir: "PLAN/"
patterns_enabled:
  - backend/ruoyi-error
---
# body
"""

        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            (project / "PLAN").mkdir()
            (project / "skills" / "dev-flow").mkdir(parents=True)
            (project / "skills" / "dev-flow" / "SKILL.md").write_text("---\nname: dev-flow\n---\n", encoding="utf-8")
            data = dev_flow_doctor.parse_config_text(config_text)
            issues = dev_flow_doctor.validate_config(data, config_path=project / ".dev-flow/config.md", project_root=project)

            self.assertEqual("demo", data["project"]["name"])
            self.assertEqual("curl http://localhost:8000/health", data["build"]["env_check"]["backend_port_check"])
            self.assertFalse([issue for issue in issues if issue.severity == "FAIL"])

    def test_git_hook_check_passes_when_core_hooks_path_points_to_dev_flow_hook(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            self._init_git_repo(project)
            hook_dir = project / ".githooks"
            hook_dir.mkdir()
            (hook_dir / "pre-commit").write_text("# dev-flow status check\n", encoding="utf-8")
            subprocess.run(["git", "config", "core.hooksPath", ".githooks"], cwd=project, check=True)

            issues = dev_flow_doctor._validate_git_hook(project)

            self.assertTrue(any(issue.severity == "OK" and "core.hooksPath=.githooks" in issue.message for issue in issues))

    def test_git_hook_check_fails_when_core_hooks_path_is_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            self._init_git_repo(project)

            issues = dev_flow_doctor._validate_git_hook(project)

            self.assertIn("git core.hooksPath is not configured; run scripts/install.sh or install.ps1", [issue.message for issue in issues if issue.severity == "FAIL"])

    def test_validate_config_reports_missing_nested_required_key(self):
        config_text = """---
project:
  name: demo
stack:
  language: python
build:
  backend_full: "python -m unittest"
paths:
  plan_dir: "PLAN/"
---
"""
        data = dev_flow_doctor.parse_config_text(config_text)
        issues = dev_flow_doctor.validate_config(data, config_path=Path(".dev-flow/config.md"), project_root=Path.cwd())

        messages = [issue.message for issue in issues if issue.severity == "FAIL"]
        self.assertIn("project.default_branch missing or empty", messages)

    def test_run_doctor_returns_failure_when_config_is_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = dev_flow_doctor.run_doctor(config_path=Path(tmp) / ".dev-flow" / "config.md")

            self.assertEqual(1, result.exit_code)
            self.assertTrue(any("not found" in issue.message for issue in result.issues))

    def test_placeholder_values_are_hard_failures(self):
        config_text = """---
project:
  name: my-project
  default_branch: main
stack:
  language: python
build:
  backend_full: "python -m unittest"
paths:
  plan_dir: "PLAN/"
---
"""
        data = dev_flow_doctor.parse_config_text(config_text)

        issues = dev_flow_doctor.validate_config(data, config_path=Path(".dev-flow/config.md"), project_root=ROOT)

        self.assertTrue(any(issue.severity == "FAIL" and "placeholder" in issue.message for issue in issues))

    def test_invalid_cd_target_in_build_command_is_a_hard_failure(self):
        config_text = """---
project:
  name: demo
  default_branch: main
stack:
  language: python
build:
  backend_full: "cd my-project && python -m unittest"
paths:
  plan_dir: "PLAN/"
---
"""
        data = dev_flow_doctor.parse_config_text(config_text)

        issues = dev_flow_doctor.validate_config(data, config_path=Path(".dev-flow/config.md"), project_root=ROOT)

        self.assertTrue(any(issue.severity == "FAIL" and "build.backend_full" in issue.message and "cd target" in issue.message for issue in issues))

    def test_invalid_port_is_a_hard_failure(self):
        config_text = """---
project:
  name: demo
  default_branch: main
stack:
  language: python
build:
  backend_full: "python -m unittest"
  backend_port: "eighty"
paths:
  plan_dir: "PLAN/"
---
"""
        data = dev_flow_doctor.parse_config_text(config_text)

        issues = dev_flow_doctor.validate_config(data, config_path=Path(".dev-flow/config.md"), project_root=ROOT)

        self.assertIn("build.backend_port must be a number", [issue.message for issue in issues if issue.severity == "FAIL"])

    def test_valid_minimal_config_has_no_failures(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            (project / "PLAN").mkdir()
            (project / "skills" / "dev-flow").mkdir(parents=True)
            (project / "skills" / "dev-flow" / "SKILL.md").write_text("---\nname: dev-flow\n---\n", encoding="utf-8")
            python_exe = sys.executable.replace("\\", "/")
            config_text = f"""---
project:
  name: demo
  default_branch: main
stack:
  language: python
build:
  backend_full: "{python_exe} --version"
paths:
  plan_dir: "PLAN/"
---
"""
            data = dev_flow_doctor.parse_config_text(config_text)

            issues = dev_flow_doctor.validate_config(data, config_path=project / ".dev-flow/config.md", project_root=project)

            self.assertFalse([issue for issue in issues if issue.severity == "FAIL"])

    def test_environment_override_merges_selected_env(self):
        config_text = """---
project:
  name: demo
  default_branch: main
db:
  type: postgresql
  schema: core
  conn_string: "host=base-db port=5432 user=app dbname=core"
  password_env: APP_DB_PASSWORD
build:
  backend_port: 8080
environments:
  base:
    db:
      search_path: "core, public"
    build:
      frontend_port: 3000
  staging:
    db:
      conn_string: "host=staging-db port=5432 user=app_stage dbname=core_stage"
    build:
      backend_port: 8081
---
"""
        data = dev_flow_doctor.parse_config_text(config_text)

        effective = dev_flow_doctor.resolve_config_environments(data, "staging")

        self.assertNotIn("environments", effective)
        self.assertEqual("postgresql", effective["db"]["type"])
        self.assertEqual("core, public", effective["db"]["search_path"])
        self.assertEqual("host=staging-db port=5432 user=app_stage dbname=core_stage", effective["db"]["conn_string"])
        self.assertEqual(8081, effective["build"]["backend_port"])
        self.assertEqual(3000, effective["build"]["frontend_port"])

    def test_environment_absent_keeps_existing_config(self):
        data = {
            "project": {"name": "demo", "default_branch": "main"},
            "db": {"conn_string": "host=base-db port=5432 user=app dbname=core"},
        }

        effective = dev_flow_doctor.resolve_config_environments(data, "staging")

        self.assertEqual(data, effective)

    def test_unknown_environment_is_a_hard_failure(self):
        data = {
            "project": {"name": "demo", "default_branch": "main"},
            "environments": {
                "base": {"db": {"schema": "core"}},
                "staging": {"db": {"schema": "core_stage"}},
            },
        }

        with self.assertRaisesRegex(dev_flow_doctor.ConfigParseError, "DEVFLOW_ENV=prod not found"):
            dev_flow_doctor.resolve_config_environments(data, "prod")


DEPLOY_CONFIG = """---
project:
  name: demo-app
  default_branch: main
stack:
  language: java
build:
  backend_full: "mvn clean install -DskipTests"
paths:
  plan_dir: "PLAN/"
deploy:
  enabled: true
  env: staging
  precheck: "bash scripts/precheck.sh"
  run: "bash scripts/deploy.sh"
  health_check: "curl -sf http://localhost:8080/actuator/health"
  rollback: "bash scripts/rollback.sh"
---
"""


class DeploySectionTests(unittest.TestCase):
    def test_deploy_enabled_requires_core_commands(self):
        data = dev_flow_doctor.parse_config_text(DEPLOY_CONFIG)
        issues = dev_flow_doctor._validate_deploy(data, Path("."))
        messages = " ".join(i.message for i in issues)
        self.assertNotIn("FAIL", [i.severity for i in issues])
        self.assertIn("deploy.precheck configured", messages)
        self.assertIn("deploy.rollback declared", messages)

    def test_deploy_disabled_is_silent(self):
        data = dev_flow_doctor.parse_config_text(DEPLOY_CONFIG.replace("enabled: true", "enabled: false"))
        self.assertEqual(dev_flow_doctor._validate_deploy(data, Path(".")), [])

    def test_deploy_missing_run_fails(self):
        broken = DEPLOY_CONFIG.replace('  run: "bash scripts/deploy.sh"\n', "")
        data = dev_flow_doctor.parse_config_text(broken)
        issues = dev_flow_doctor._validate_deploy(data, Path("."))
        self.assertTrue(any(i.severity == "FAIL" and "deploy.run" in i.message for i in issues))


if __name__ == "__main__":
    unittest.main()
