import re
import unittest
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover - local validation can still run without PyYAML.
    yaml = None


ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "phases" / "_index.yaml"


@unittest.skipIf(yaml is None, "PyYAML unavailable")
class PhaseIndexTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = yaml.safe_load(INDEX.read_text(encoding="utf-8"))
        cls.phases = cls.index["phases"]
        cls.phase_ids = {phase["id"] for phase in cls.phases}

    def test_phase_ids_are_unique_and_presets_reference_known_ids(self):
        self.assertEqual(len(self.phases), len(self.phase_ids))
        for preset_name, preset in self.index["presets"].items():
            with self.subTest(preset=preset_name):
                self.assertTrue(preset["phases"])
                self.assertTrue(set(preset["phases"]).issubset(self.phase_ids))

    def test_phase_files_and_skill_frontmatter_point_to_index(self):
        for phase in self.phases:
            with self.subTest(phase=phase["id"]):
                self.assertTrue((ROOT / phase["file"]).exists(), phase["file"])
                skill_md = ROOT / phase["skill_dir"] / "SKILL.md"
                self.assertTrue(skill_md.exists(), str(skill_md))
                text = skill_md.read_text(encoding="utf-8")
                frontmatter = re.search(r"(?s)^---\r?\n(.*?)\r?\n---", text)
                self.assertIsNotNone(frontmatter, str(skill_md))
                metadata = frontmatter.group(1)
                self.assertIn(f'name: {phase["skill"]}', metadata)
                self.assertIn(f'phase_index_ref: "phases/_index.yaml#{phase["id"]}"', metadata)

    def test_main_router_declares_phase_index_source(self):
        router = (ROOT / "skills" / "dev-flow" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn('phase_index: "phases/_index.yaml"', router)
        self.assertIn("`phases/_index.yaml` 是 phase 编号", router)
        for phase in self.phases:
            self.assertIn(f'| {phase["id"]} | `{phase["command"]}` | {phase["description"]} |', router)
