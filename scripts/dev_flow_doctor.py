#!/usr/bin/env python3
"""Doctor checks for dev-flow configuration."""

from __future__ import annotations

import argparse
import copy
import dataclasses
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


REQUIRED_KEYS = (
    ("project", "name"),
    ("project", "default_branch"),
    ("stack", "language"),
    ("build", "backend_full"),
    ("paths", "plan_dir"),
)

PLACEHOLDER_RE = re.compile(
    r"my-project|example-project|your-project|ktg_mes|ktg-mes|ktg-mes-ui|osat-x|yxjs-cim|com\.example|src/main/java/com/example",
    re.IGNORECASE,
)


@dataclasses.dataclass(frozen=True)
class Issue:
    severity: str
    message: str


@dataclasses.dataclass(frozen=True)
class DoctorResult:
    issues: list[Issue]
    exit_code: int


class ConfigParseError(ValueError):
    pass


def extract_frontmatter(text: str) -> str:
    match = re.match(r"(?s)^---\r?\n(.*?)\r?\n---", text)
    if not match:
        raise ConfigParseError("config missing YAML frontmatter markers")
    return match.group(1)


def _strip_comment(line: str) -> str:
    in_single = False
    in_double = False
    for index, char in enumerate(line):
        if char == "'" and not in_double:
            in_single = not in_single
        elif char == '"' and not in_single:
            in_double = not in_double
        elif char == "#" and not in_single and not in_double:
            return line[:index].rstrip()
    return line.rstrip()


def _parse_scalar(value: str) -> Any:
    value = value.strip()
    if not value:
        return ""
    if (value.startswith('"') and value.endswith('"')) or (value.startswith("'") and value.endswith("'")):
        return value[1:-1]
    if value.lower() in {"true", "false"}:
        return value.lower() == "true"
    if re.fullmatch(r"-?\d+", value):
        try:
            return int(value)
        except ValueError:
            return value
    return value


def parse_simple_yaml(frontmatter: str) -> dict[str, Any]:
    root: dict[str, Any] = {}
    stack: list[tuple[int, dict[str, Any]]] = [(-1, root)]

    for raw in frontmatter.splitlines():
        line = _strip_comment(raw)
        if not line.strip():
            continue
        indent = len(line) - len(line.lstrip(" "))
        content = line.strip()
        if content.startswith("- "):
            continue
        if ":" not in content:
            continue

        key, value = content.split(":", 1)
        key = key.strip()
        value = value.strip()
        while stack and indent <= stack[-1][0]:
            stack.pop()
        parent = stack[-1][1]
        if value == "":
            child: dict[str, Any] = {}
            parent[key] = child
            stack.append((indent, child))
        else:
            parent[key] = _parse_scalar(value)
    return root


def parse_yaml(frontmatter: str) -> dict[str, Any]:
    try:
        import yaml  # type: ignore

        parsed = yaml.safe_load(frontmatter)
        if parsed is None:
            return {}
        if not isinstance(parsed, dict):
            raise ConfigParseError("frontmatter root must be a mapping")
        return parsed
    except ImportError:
        return parse_simple_yaml(frontmatter)
    except Exception as exc:
        fallback = parse_simple_yaml(frontmatter)
        if fallback:
            return fallback
        raise ConfigParseError(f"failed to parse YAML frontmatter: {exc}") from exc


def parse_config_text(text: str) -> dict[str, Any]:
    return parse_yaml(extract_frontmatter(text))


def _normalize_env_name(env_name: str | None) -> str:
    if env_name is None:
        env_name = os.environ.get("DEVFLOW_ENV", "")
    return env_name.strip()


def _deep_merge_config(base: Any, override: Any) -> Any:
    if isinstance(base, dict) and isinstance(override, dict):
        merged = {key: copy.deepcopy(value) for key, value in base.items()}
        for key, value in override.items():
            merged[key] = _deep_merge_config(merged[key], value) if key in merged else copy.deepcopy(value)
        return merged
    return copy.deepcopy(override)


def resolve_config_environments(data: dict[str, Any], env_name: str | None = None) -> dict[str, Any]:
    environments = data.get("environments")
    effective = {key: copy.deepcopy(value) for key, value in data.items() if key != "environments"}
    selected_env = _normalize_env_name(env_name)

    if environments is None:
        return effective
    if not isinstance(environments, dict):
        raise ConfigParseError("environments must be a mapping when configured")

    base_layer = environments.get("base")
    if base_layer is not None:
        if not isinstance(base_layer, dict):
            raise ConfigParseError("environments.base must be a mapping")
        effective = _deep_merge_config(effective, base_layer)

    if selected_env and selected_env != "base":
        if selected_env not in environments:
            known = ", ".join(sorted(str(name) for name in environments.keys())) or "<none>"
            raise ConfigParseError(f"DEVFLOW_ENV={selected_env} not found in environments (known: {known})")
        selected_layer = environments[selected_env]
        if not isinstance(selected_layer, dict):
            raise ConfigParseError(f"environments.{selected_env} must be a mapping")
        effective = _deep_merge_config(effective, selected_layer)

    return effective


def environment_selection_issue(data: dict[str, Any], env_name: str | None = None) -> Issue:
    environments = data.get("environments")
    selected_env = _normalize_env_name(env_name)
    if environments is None:
        return Issue("OK", "single-environment mode (environments not configured)")
    if selected_env and selected_env != "base":
        return Issue("OK", f"DEVFLOW_ENV={selected_env} merged (top-level + environments.base + environments.{selected_env})")
    return Issue("OK", "environment base merged (DEVFLOW_ENV unset or base)")


def _nested_get(data: dict[str, Any], path: tuple[str, str]) -> Any:
    current: Any = data
    for key in path:
        if not isinstance(current, dict) or key not in current:
            return None
        current = current[key]
    return current


def _is_empty(value: Any) -> bool:
    return value is None or (isinstance(value, str) and not value.strip())


def validate_config(data: dict[str, Any], *, config_path: Path, project_root: Path) -> list[Issue]:
    del config_path
    issues: list[Issue] = []

    for section, key in REQUIRED_KEYS:
        value = _nested_get(data, (section, key))
        label = f"{section}.{key}"
        if _is_empty(value):
            issues.append(Issue("FAIL", f"{label} missing or empty"))
        else:
            issues.append(Issue("OK", f"{label} configured"))

    for section, key in (("stack", "frontend"), ("stack", "database"), ("build", "frontend_install"), ("paths", "worktree_root")):
        value = _nested_get(data, (section, key))
        label = f"{section}.{key}"
        if _is_empty(value):
            issues.append(Issue("WARN", f"{label} empty (some features may degrade)"))
        else:
            issues.append(Issue("OK", f"{label} configured"))

    issues.extend(_validate_placeholders(data))
    issues.extend(_validate_ports(data))
    issues.extend(_validate_paths(data, project_root))
    issues.extend(_validate_build_commands(data, project_root))

    skill_candidates = [
        project_root / ".claude" / "skills" / "dev-flow" / "SKILL.md",
        project_root / ".codex" / "skills" / "dev-flow" / "SKILL.md",
        project_root / "skills" / "dev-flow" / "SKILL.md",
        # 整仓克隆安装形态：skill 根 = 仓库克隆目录，主 skill 在其 skills/ 子目录
        _skill_base_dir() / "skills" / "dev-flow" / "SKILL.md",
    ]
    if any(path.exists() for path in skill_candidates):
        issues.append(Issue("OK", "SKILL.md present"))
    else:
        issues.append(Issue("FAIL", "SKILL.md missing - dev-flow not properly installed"))

    issues.extend(_validate_git_hook(project_root))
    issues.extend(_validate_gates(data, project_root))
    issues.extend(_validate_requirements_pool(data, project_root))
    issues.extend(_validate_deploy(data, project_root))

    return issues


def _validate_deploy(data: dict[str, Any], project_root: Path) -> list[Issue]:
    del project_root
    issues: list[Issue] = []
    deploy = data.get("deploy")
    if not isinstance(deploy, dict) or deploy.get("enabled") is not True:
        return issues
    for key in ("precheck", "run", "health_check"):
        value = str(deploy.get(key) or "").strip()
        if value:
            issues.append(Issue("OK", f"deploy.{key} configured"))
        else:
            issues.append(Issue("FAIL", f"deploy.{key} missing (required when deploy.enabled=true)"))
    if str(deploy.get("rollback") or "").strip():
        issues.append(Issue("OK", "deploy.rollback declared"))
    else:
        issues.append(Issue("WARN", "deploy.rollback empty - must be declared before any deploy run"))
    if str(deploy.get("env") or "").strip():
        issues.append(Issue("OK", f"deploy.env = {deploy.get('env')}"))
    else:
        issues.append(Issue("WARN", "deploy.env empty - set a target identifier for reports/confirmation"))
    return issues


def _validate_requirements_pool(data: dict[str, Any], project_root: Path) -> list[Issue]:
    issues: list[Issue] = []
    if data.get("requirements_pool") is not True:
        return issues
    pool = project_root / "requirements"
    if not pool.is_dir():
        issues.append(Issue("FAIL", "requirements_pool enabled but requirements/ missing - run modules/requirements/init-pool.sh"))
        return issues
    if not (pool / "_meta" / "next-id.txt").exists():
        issues.append(Issue("FAIL", "requirements/_meta/next-id.txt missing - pool not initialized by init-pool.sh"))
    else:
        issues.append(Issue("OK", "requirements pool initialized"))
    if not (pool / "README.md").exists():
        issues.append(Issue("FAIL", "requirements/README.md (board mirror) missing"))
    return issues


BUILTIN_GATE_CHECKERS = (
    "sensitive-output",
    "integration-hygiene",
    "worktree-ownership",
    "governance-link",
    "config-drift",
    "evidence-report",
)


def _skill_base_dir() -> Path:
    # doctor.py 位于 <skill>/scripts/（安装后）或仓库 scripts/（本仓 CI），两者 parents[1] 均为 skill/仓库根
    return Path(__file__).resolve().parents[1]


def _validate_gates(data: dict[str, Any], project_root: Path) -> list[Issue]:
    del project_root
    issues: list[Issue] = []
    gates = data.get("gates")
    if not isinstance(gates, dict) or not gates:
        return issues  # 未启用 gates：零侵入，不产生任何 issue

    enabled = [key for key, value in gates.items()
               if key in {"edit_hooks", "verify_change", "push_gate"} and value is True]
    if not enabled:
        return issues

    import shutil
    if shutil.which("node"):
        issues.append(Issue("OK", "gates: node available"))
    else:
        issues.append(Issue("FAIL", "gates: node not found on PATH (verify-change/hook-dispatcher require Node >= 16)"))

    checker_dir = _skill_base_dir() / "scripts" / "gates" / "checkers"
    requested = gates.get("checkers")
    if requested is None:
        requested = list(BUILTIN_GATE_CHECKERS)
    if not isinstance(requested, list):
        issues.append(Issue("FAIL", "gates.checkers must be a list of checker ids"))
        requested = []
    for item in requested:
        script = checker_dir / f"{item}.cjs"
        if script.exists():
            issues.append(Issue("OK", f"gates.checkers: {item} present"))
        else:
            issues.append(Issue("FAIL", f"gates.checkers: checker script missing: {script}"))

    if gates.get("verify_change") is True:
        unit_test = ""
        build = data.get("build")
        if isinstance(build, dict):
            unit_test = str(build.get("unit_test") or "")
        if unit_test.strip():
            issues.append(Issue("OK", "gates.verify_change: build.unit_test configured"))
        else:
            issues.append(Issue("WARN", "gates.verify_change: build.unit_test empty - delivery/push profiles will SKIP the unit-test gate"))

    custom_checks = gates.get("custom_checks")
    if custom_checks is not None:
        if not isinstance(custom_checks, list):
            issues.append(Issue("FAIL", "gates.custom_checks must be a list of {id, command, profile}"))
            custom_checks = []
        for item in custom_checks:
            if not isinstance(item, dict) or not item.get("id") or not item.get("command"):
                issues.append(Issue("FAIL", "gates.custom_checks: each item needs non-empty id and command"))
            else:
                profile = item.get("profile", "delivery")
                if profile not in {"dev", "commit", "delivery", "push", "all"}:
                    issues.append(Issue("FAIL", f"gates.custom_checks[{item.get('id')}]: invalid profile '{profile}'"))
                else:
                    issues.append(Issue("OK", f"gates.custom_checks: {item['id']} ({profile}) configured"))
    return issues


def _walk_string_items(value: Any, prefix: str = "") -> list[tuple[str, str]]:
    if isinstance(value, str):
        return [(prefix, value)]
    if isinstance(value, dict):
        result: list[tuple[str, str]] = []
        for key, child in value.items():
            child_prefix = f"{prefix}.{key}" if prefix else str(key)
            result.extend(_walk_string_items(child, child_prefix))
        return result
    if isinstance(value, list):
        result = []
        for index, child in enumerate(value):
            result.extend(_walk_string_items(child, f"{prefix}[{index}]"))
        return result
    return []


def _validate_placeholders(data: dict[str, Any]) -> list[Issue]:
    issues: list[Issue] = []
    for path, value in _walk_string_items(data):
        match = PLACEHOLDER_RE.search(value)
        if match:
            issues.append(Issue("FAIL", f"{path} contains placeholder value '{match.group(0)}'; replace it before running dev-flow"))
    return issues


def _validate_ports(data: dict[str, Any]) -> list[Issue]:
    issues: list[Issue] = []
    for key in ("backend_port", "frontend_port"):
        value = _nested_get(data, ("build", key))
        if value is None or value == "":
            continue
        if isinstance(value, int):
            continue
        if isinstance(value, str) and value.isdigit():
            continue
        issues.append(Issue("FAIL", f"build.{key} must be a number"))
    return issues


def _resolve_config_path(project_root: Path, value: Any) -> Path | None:
    if _is_empty(value) or not isinstance(value, str):
        return None
    path = Path(value)
    return path if path.is_absolute() else project_root / path


def _validate_paths(data: dict[str, Any], project_root: Path) -> list[Issue]:
    issues: list[Issue] = []
    for section, key in (("paths", "plan_dir"),):
        value = _nested_get(data, (section, key))
        path = _resolve_config_path(project_root, value)
        if path is not None and not path.exists():
            issues.append(Issue("FAIL", f"{section}.{key} path does not exist: {value}"))
    return issues


def _split_cd_prefix(command: str) -> tuple[str | None, str]:
    match = re.match(r'^\s*cd\s+(".*?"|\'.*?\'|[^&]+?)\s*&&\s*(.+)$', command)
    if not match:
        return None, command
    return match.group(1).strip("\"' "), match.group(2).strip()


def _first_command_token(command: str) -> str | None:
    try:
        parts = shlex.split(command, posix=(os.name != "nt"))
    except ValueError:
        parts = command.split()
    if not parts:
        return None
    return parts[0].strip("\"'")


def _is_executable_token(token: str) -> bool:
    path = Path(token)
    if path.is_absolute() or any(sep in token for sep in ("/", "\\")):
        return path.exists()
    return shutil.which(token) is not None


def _validate_build_commands(data: dict[str, Any], project_root: Path) -> list[Issue]:
    issues: list[Issue] = []
    build = data.get("build") if isinstance(data.get("build"), dict) else {}
    for key, value in build.items():
        if not isinstance(value, str) or not value.strip():
            continue
        cd_target, remainder = _split_cd_prefix(value)
        if cd_target:
            target_path = Path(cd_target)
            target_path = target_path if target_path.is_absolute() else project_root / target_path
            if not target_path.exists():
                issues.append(Issue("FAIL", f"build.{key} cd target does not exist: {cd_target}"))
                continue
        if key == "backend_full":
            token = _first_command_token(remainder)
            if token and not _is_executable_token(token):
                issues.append(Issue("FAIL", f"build.{key} command is not executable: {token}"))
    return issues


def _run_git(project_root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=project_root,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )


def _validate_git_hook(project_root: Path) -> list[Issue]:
    if shutil.which("git") is None:
        return [Issue("WARN", "git not found; pre-commit hook check skipped")]

    inside = _run_git(project_root, "rev-parse", "--is-inside-work-tree")
    if inside.returncode != 0 or inside.stdout.strip().lower() != "true":
        return [Issue("WARN", "not a git worktree; pre-commit hook check skipped")]

    hooks_path_result = _run_git(project_root, "config", "--get", "core.hooksPath")
    hooks_path = hooks_path_result.stdout.strip()
    if hooks_path_result.returncode != 0 or not hooks_path:
        return [Issue("FAIL", "git core.hooksPath is not configured; run scripts/install.sh or install.ps1")]

    hook_dir = Path(hooks_path)
    if not hook_dir.is_absolute():
        hook_dir = project_root / hook_dir
    pre_commit = hook_dir / "pre-commit"
    if not pre_commit.exists():
        return [Issue("FAIL", f"pre-commit hook missing at configured core.hooksPath: {pre_commit}")]

    try:
        hook_text = pre_commit.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return [Issue("FAIL", f"pre-commit hook is not valid UTF-8: {pre_commit}")]

    if "dev-flow status check" not in hook_text and "DEVFLOW_HOOK" not in hook_text:
        return [Issue("FAIL", f"pre-commit hook does not include dev-flow gate: {pre_commit}")]

    return [Issue("OK", f"pre-commit hook enabled via core.hooksPath={hooks_path}")]


def _walk_string_values(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        result: list[str] = []
        for child in value.values():
            result.extend(_walk_string_values(child))
        return result
    if isinstance(value, list):
        result = []
        for child in value:
            result.extend(_walk_string_values(child))
        return result
    return []


def run_doctor(config_path: Path = Path(".dev-flow/config.md")) -> DoctorResult:
    issues: list[Issue] = []
    project_root = Path.cwd()

    if not config_path.exists():
        return DoctorResult([Issue("FAIL", f"{config_path} not found. Run install first.")], 1)

    issues.append(Issue("OK", f"{config_path} exists"))
    try:
        raw_data = parse_config_text(config_path.read_text(encoding="utf-8"))
        data = resolve_config_environments(raw_data)
    except ConfigParseError as exc:
        return DoctorResult([*issues, Issue("FAIL", str(exc))], 1)

    issues.append(environment_selection_issue(raw_data))
    issues.extend(validate_config(data, config_path=config_path, project_root=project_root))
    exit_code = 1 if any(issue.severity == "FAIL" for issue in issues) else 0
    return DoctorResult(issues, exit_code)


def print_result(result: DoctorResult) -> None:
    print("=== dev-flow doctor ===")
    for issue in result.issues:
        print(f"{issue.severity:<4} {issue.message}")
    passed = sum(1 for issue in result.issues if issue.severity == "OK")
    failed = sum(1 for issue in result.issues if issue.severity == "FAIL")
    warned = sum(1 for issue in result.issues if issue.severity == "WARN")
    print()
    print("=== Summary ===")
    print(f"Passed:   {passed}")
    if warned:
        print(f"Warnings: {warned}")
    if failed:
        print(f"Failed:   {failed}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Validate dev-flow configuration")
    parser.add_argument("--config", default=".dev-flow/config.md", help="Path to .dev-flow/config.md")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    result = run_doctor(Path(args.config))
    print_result(result)
    return result.exit_code


if __name__ == "__main__":
    raise SystemExit(main())
