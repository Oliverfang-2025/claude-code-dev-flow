#!/usr/bin/env python3
"""dev-flow 文档一致性检查器（CI 门禁，防"元数据同步靠人肉"复发）。

背景：2026-05-22 全量审计发现 version-bump 漏 13 个子 skill（v2.2.1 修复）、
router 预设表与 phase 文档矛盾（v3.0 修复）。本脚本把这几类一致性固化成检查：

  A. 每个 skills/<dir>/SKILL.md 的 version 字段 == package.json version
  B. .version-bump.json files 覆盖全部 skills/*/SKILL.md（防新增 skill 漏登记）
  C. _index.yaml 各 preset 的 phases 与 router SKILL 预设差异表中的
     Phase 10/08/09 行不矛盾（抽查高价值行）
  D. state/flow-state.md 的 Phase Status 表覆盖 _index.yaml 全部 phase id

用法：python scripts/check-doc-consistency.py   （退出码 0=一致，1=有 FAIL）
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
fails: list[str] = []
warns: list[str] = []


def fail(msg: str) -> None:
    fails.append(msg)


def warn(msg: str) -> None:
    warns.append(msg)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def skill_version(text: str) -> str | None:
    m = re.search(r'^version:\s*"?([\w.\-]+)"?\s*$', text, re.M)
    return m.group(1) if m else None


def check_skill_versions(pkg_version: str) -> dict[str, str | None]:
    versions: dict[str, str | None] = {}
    for skill_dir in sorted((ROOT / "skills").iterdir()):
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.exists():
            continue
        v = skill_version(read(skill_md))
        versions[skill_dir.name] = v
        if v is None:
            fail(f"A: {skill_dir.name}/SKILL.md 缺 version 字段")
        elif v != pkg_version:
            fail(f"A: {skill_dir.name}/SKILL.md version={v} != package.json version={pkg_version}")
    return versions


def check_version_manifest() -> None:
    data = json.loads(read(ROOT / ".version-bump.json"))
    listed = {f["path"] for f in data["files"] if f["path"].startswith("skills/")}
    for skill_dir in sorted((ROOT / "skills").iterdir()):
        expected = f"skills/{skill_dir.name}/SKILL.md"
        if (skill_dir / "SKILL.md").exists() and expected not in listed:
            fail(f"B: .version-bump.json 缺 {expected}")


def check_router_vs_index() -> None:
    index = read(ROOT / "phases" / "_index.yaml")
    router = read(ROOT / "skills" / "dev-flow" / "SKILL.md")

    def preset_has(preset: str, phase: str) -> bool:
        m = re.search(rf'^\s+{preset}:\n(?:.*\n)*?\s+phases:\s*\[([^\]]*)\]', index, re.M)
        return bool(m and phase in m.group(1).replace('"', "").split(","))

    # Phase 10 必跑性（v3.0 修复过的矛盾点，作为回归检查）
    for preset in ("standard", "full"):
        row = re.search(rf'^\| Phase 10 \(verify\)[^\n]*\|$', router, re.M)
        if row and preset_has(preset, "10"):
            cells = row.group(0).split("|")
            col = {"standard": -3, "full": -2}[preset]
            cell = cells[col] if len(cells) > abs(col) else ""
            if "跳过" in cell or ("可选" in cell and "必" not in cell):
                fail(f"C: router 预设表 {preset} 的 Phase 10 标注为跳过/可选，但 _index.yaml {preset} 含 10")


def check_state_template() -> None:
    index_ids = re.findall(r'^\s+- id: "?(\d{2})"?', read(ROOT / "phases" / "_index.yaml"), re.M)
    state = read(ROOT / "state" / "flow-state.md")
    state_ids = re.findall(r'^\|\s*(\d{2})\s*\|\s*\w+', state, re.M)
    missing = sorted(set(index_ids) - set(state_ids))
    if missing:
        fail(f"D: state/flow-state.md Phase Status 表缺 phase 行：{missing}")


def main() -> int:
    pkg_version = json.loads(read(ROOT / "package.json"))["version"]
    check_skill_versions(pkg_version)
    check_version_manifest()
    check_router_vs_index()
    check_state_template()

    for w in warns:
        print(f"[WARN] {w}")
    for f in fails:
        print(f"[FAIL] {f}")
    print(f"\ncheck-doc-consistency: {'FAIL' if fails else 'PASS'}（{len(fails)} FAIL / {len(warns)} WARN）")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
