#!/usr/bin/env python3
"""Bridge configured external security scanners into dev-flow gates."""

from __future__ import annotations

import argparse
import dataclasses
import subprocess
import sys
from pathlib import Path
from typing import Any, TextIO

import dev_flow_doctor


@dataclasses.dataclass(frozen=True)
class SecurityTool:
    name: str
    command: str
    kind: str = "custom"
    report: str = ""
    enabled: bool = True


def _is_disabled(value: Any) -> bool:
    if isinstance(value, bool):
        return not value
    if isinstance(value, str):
        return value.strip().lower() in {"false", "no", "off", "0", "disabled"}
    return False


def _coerce_security_tools(raw_tools: Any) -> list[SecurityTool]:
    if raw_tools in (None, ""):
        return []
    if isinstance(raw_tools, dict) and not raw_tools:
        return []

    tools: list[SecurityTool] = []
    if isinstance(raw_tools, dict):
        items = raw_tools.items()
    elif isinstance(raw_tools, list):
        items = ((f"tool_{index + 1}", value) for index, value in enumerate(raw_tools))
    else:
        raise dev_flow_doctor.ConfigParseError("security.scan_tools must be a mapping or list when configured")

    for name, spec in items:
        tool_name = str(name)
        if isinstance(spec, str):
            tools.append(SecurityTool(name=tool_name, command=spec))
            continue
        if not isinstance(spec, dict):
            raise dev_flow_doctor.ConfigParseError(f"security.scan_tools.{tool_name} must be a command string or mapping")
        enabled = not _is_disabled(spec.get("enabled", True))
        command = spec.get("command")
        if not enabled:
            tools.append(SecurityTool(name=tool_name, command="", enabled=False))
            continue
        if not isinstance(command, str) or not command.strip():
            raise dev_flow_doctor.ConfigParseError(f"security.scan_tools.{tool_name}.command missing or empty")
        tools.append(
            SecurityTool(
                name=tool_name,
                command=command.strip(),
                kind=str(spec.get("type", "custom")),
                report=str(spec.get("report", "")),
                enabled=True,
            )
        )
    return tools


def load_security_tools(config_path: Path) -> list[SecurityTool]:
    if not config_path.exists():
        raise dev_flow_doctor.ConfigParseError(f"{config_path} not found")
    raw_data = dev_flow_doctor.parse_config_text(config_path.read_text(encoding="utf-8"))
    data = dev_flow_doctor.resolve_config_environments(raw_data)
    security = data.get("security")
    if security in (None, ""):
        return []
    if not isinstance(security, dict):
        raise dev_flow_doctor.ConfigParseError("security must be a mapping when configured")
    return _coerce_security_tools(security.get("scan_tools"))


def run_security_gate(
    config_path: Path = Path(".dev-flow/config.md"),
    *,
    dry_run: bool = False,
    stdout: TextIO = sys.stdout,
) -> int:
    try:
        tools = load_security_tools(config_path)
    except dev_flow_doctor.ConfigParseError as exc:
        print(f"FAIL security-gate config error: {exc}", file=stdout)
        return 1

    if not tools:
        print("WARN security.scan_tools not configured; security-gate skipped", file=stdout)
        return 0

    failures = 0
    for tool in tools:
        if not tool.enabled:
            print(f"SKIP {tool.name} disabled", file=stdout)
            continue
        report_suffix = f" report={tool.report}" if tool.report else ""
        print(f"RUN {tool.name} type={tool.kind}{report_suffix}", file=stdout)
        if dry_run:
            print(f"DRY-RUN {tool.command}", file=stdout)
            continue
        result = subprocess.run(tool.command, cwd=Path.cwd(), shell=True, check=False)
        if result.returncode != 0:
            failures += 1
            print(f"FAIL {tool.name} exit={result.returncode}", file=stdout)
        else:
            print(f"OK {tool.name}", file=stdout)

    return 1 if failures else 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run external security scanners configured for dev-flow")
    parser.add_argument("--config", default=".dev-flow/config.md", help="Path to .dev-flow/config.md")
    parser.add_argument("--dry-run", action="store_true", help="Print configured scanners without executing them")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return run_security_gate(Path(args.config), dry_run=args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
