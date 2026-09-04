"""文档一致性检查器单测（check-doc-consistency.py 的回归保护）。

A 版本一致 / B 清单覆盖 / C router 预设矛盾 / D state 模板相位行。
"""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECKER = ROOT / "scripts" / "check-doc-consistency.py"


def run_checker():
    return subprocess.run(
        [sys.executable, str(CHECKER)], cwd=str(ROOT),
        capture_output=True, text=True, timeout=60, encoding="utf-8",
    )


class DocConsistencyTests(unittest.TestCase):
    def test_current_repo_passes(self):
        r = run_checker()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_manifest_gap_detected(self):
        """把 version-bump.json 中 to-spec 条目临时移除 → B 项 FAIL（备份恢复，不留痕）。"""
        import importlib.util
        spec = importlib.util.spec_from_file_location("cdc", ROOT / "scripts" / "check-doc-consistency.py")
        cdc = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cdc)

        original = json.loads((ROOT / ".version-bump.json").read_text(encoding="utf-8"))
        removed = [f for f in original["files"] if f["path"] == "skills/dev-flow-to-spec/SKILL.md"]
        self.assertTrue(removed, "清单应包含 to-spec（PR-4 已补录）")
        cdc.fails.clear()
        cdc.warns.clear()
        # 模拟缺项：临时写一个缺条目的清单文件再校验
        trimmed = {"currentVersion": original["currentVersion"],
                   "files": [f for f in original["files"] if f["path"] != "skills/dev-flow-to-spec/SKILL.md"]}
        tmp = ROOT / ".version-bump.json"
        backup = tmp.read_text(encoding="utf-8")
        tmp.write_text(json.dumps(trimmed, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        try:
            cdc.check_version_manifest()
            self.assertTrue(any("缺 skills/dev-flow-to-spec" in f for f in cdc.fails))
        finally:
            tmp.write_text(backup, encoding="utf-8", newline="\n")

    def test_state_template_covers_all_phases(self):
        index_ids = set()
        for line in (ROOT / "phases" / "_index.yaml").read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("- id:"):
                index_ids.add(line.split("id:")[1].strip().strip('"'))
        state = (ROOT / "state" / "flow-state.md").read_text(encoding="utf-8")
        import re
        state_ids = set(re.findall(r"^\|\s*(\d{2})\s*\|", state, re.M))
        self.assertFalse(index_ids - state_ids, f"state 模板缺相位行：{index_ids - state_ids}")


if __name__ == "__main__":
    unittest.main()
