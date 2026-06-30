import json
import contextlib
import io
import os
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import dev_flow_state


FLOW_TEMPLATE = """# Dev-Flow state

| # | Phase | Status | Evidence | Updated |
|---|---|---|---|---|
| 01 | Design | pending |  |  |
| 02 | Design Review | pending |  |  |
| 08b | Business Closure Verify | pending |  |  |
"""

FLOW_WITH_PROGRESS = """# Dev-Flow state

> flow-id: 20260629_01_demo

| # | Phase | Status | Evidence | Updated |
|---|---|---|---|---|
| 01 | Design | completed | done | 2026-06-29 10:00:00 |
| 02 | Design Review | pending |  |  |
| 06 | Implement | in_progress |  | 2026-06-29 11:00:00 |
| 07 | Code Review | pending |  |  |
"""


class DevFlowStateTests(unittest.TestCase):
    def test_update_phase_requires_evidence_for_terminal_status_and_writes_backup(self):
        with tempfile.TemporaryDirectory() as tmp:
            state_file = Path(tmp) / "PLAN" / "20260629_01_demo-flow-state.md"
            state_file.parent.mkdir()
            state_file.write_text(FLOW_TEMPLATE, encoding="utf-8", newline="\n")

            with self.assertRaises(ValueError):
                dev_flow_state.update_phase(state_file, "01", "completed", "")

            dev_flow_state.update_phase(
                state_file,
                "01",
                "completed",
                "python -m unittest tests.test_dev_flow_state passed",
                now="2026-06-29 12:00:00",
                session_id="test-session",
            )

            text = state_file.read_text(encoding="utf-8")
            self.assertIn(
                "| 01 | Design | completed | python -m unittest tests.test_dev_flow_state passed | 2026-06-29 12:00:00 |",
                text,
            )
            backups = list((state_file.parent / ".flow-state.bak").glob("20260629_01_demo-flow-state.md.*.md"))
            self.assertEqual(1, len(backups))

    def test_file_lock_rejects_second_live_session_without_polluting_state_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            state_file = Path(tmp) / "PLAN" / "demo-flow-state.md"
            state_file.parent.mkdir()
            state_file.write_text(FLOW_TEMPLATE, encoding="utf-8", newline="\n")

            with dev_flow_state.StateFileLock(state_file, session_id="session-a"):
                with self.assertRaises(dev_flow_state.LockBusyError):
                    with dev_flow_state.StateFileLock(state_file, session_id="session-b"):
                        pass
                lock_info = json.loads((state_file.with_name(state_file.name + ".lock")).read_text(encoding="utf-8"))
                self.assertEqual("session-a", lock_info["session_id"])

            self.assertNotIn("session-a", state_file.read_text(encoding="utf-8"))

    def test_create_flow_state_retries_sequence_collision(self):
        with tempfile.TemporaryDirectory() as tmp:
            plan_dir = Path(tmp) / "PLAN"
            template = Path(tmp) / "flow-state-template.md"
            plan_dir.mkdir()
            template.write_text(
                "# {功能名称}\n> flow-id: {YYYYMMDD_NN}\n> preset: {quick|standard|full}\n",
                encoding="utf-8",
                newline="\n",
            )
            (plan_dir / "20260629_01_demo-flow-state.md").write_text("existing", encoding="utf-8")

            created = dev_flow_state.create_flow_state(
                name="Demo",
                preset="standard",
                plan_dir=plan_dir,
                template_path=template,
                date="20260629",
                now="2026-06-29 12:00:00",
            )

            self.assertEqual(plan_dir / "20260629_02_demo-flow-state.md", created)
            self.assertIn("20260629_02_demo", created.read_text(encoding="utf-8"))

    def test_create_flow_state_writes_absolute_anchor_fields_with_posix_separators(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            plan_dir = root / "PLAN"
            skill_base = root / "skills" / "dev-flow"
            template = Path(tmp) / "flow-state-template.md"
            plan_dir.mkdir(parents=True)
            skill_base.mkdir(parents=True)
            template.write_text(
                "\n".join(
                    [
                        "> flow-id: {YYYYMMDD_NN}",
                        "> primary_repo_root: {primary_repo_root}",
                        "> flow_state_abs_path: {flow_state_abs_path}",
                        "> skill_base: {skill_base}",
                        "> preset: {quick|standard|full}",
                    ]
                ),
                encoding="utf-8",
                newline="\n",
            )

            created = dev_flow_state.create_flow_state(
                name="Anchor Demo",
                preset="standard",
                plan_dir=plan_dir,
                template_path=template,
                date="20260629",
                primary_repo_root=root,
                skill_base=skill_base,
            )

            text = created.read_text(encoding="utf-8")
            self.assertIn(f"> primary_repo_root: {root.resolve().as_posix()}", text)
            self.assertIn(f"> flow_state_abs_path: {created.resolve().as_posix()}", text)
            self.assertIn(f"> skill_base: {skill_base.resolve().as_posix()}", text)

    def test_resolve_state_file_uses_worktree_session_link_and_branch_flow_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            primary = Path(tmp) / "primary"
            worktree = Path(tmp) / "worktree"
            state_file = primary / "PLAN" / "demo-flow-state.md"
            branch = "feature/demo"
            state_file.parent.mkdir(parents=True)
            worktree.mkdir()
            state_file.write_text(FLOW_TEMPLATE, encoding="utf-8", newline="\n")
            (worktree / ".dev-flow-session.link").write_text(primary.resolve().as_posix(), encoding="utf-8", newline="\n")
            link = primary / ".worktrees" / "feature" / "demo.flow-link"
            link.parent.mkdir(parents=True)
            link.write_text(state_file.resolve().as_posix(), encoding="utf-8", newline="\n")

            resolved = dev_flow_state.resolve_state_file(None, plan_dir="PLAN", cwd=worktree, branch=branch)

            self.assertEqual(state_file.resolve(), resolved)

    def test_link_and_cleanup_worktree_cli_manage_bidirectional_pointers(self):
        with tempfile.TemporaryDirectory() as tmp:
            primary = Path(tmp) / "primary"
            worktree = Path(tmp) / "worktree"
            state_file = primary / "PLAN" / "demo-flow-state.md"
            branch = "feature/demo"
            state_file.parent.mkdir(parents=True)
            worktree.mkdir()
            state_file.write_text(FLOW_TEMPLATE, encoding="utf-8", newline="\n")

            with contextlib.redirect_stdout(io.StringIO()):
                rc = dev_flow_state.main(
                    [
                        "link-worktree",
                        "--primary-repo-root",
                        str(primary),
                        "--worktree-root",
                        str(worktree),
                        "--branch",
                        branch,
                        "--flow-state",
                        str(state_file),
                    ]
                )

            self.assertEqual(0, rc)
            flow_link = primary / ".worktrees" / "feature" / "demo.flow-link"
            self.assertEqual(state_file.resolve().as_posix(), flow_link.read_text(encoding="utf-8").strip())
            self.assertEqual(primary.resolve().as_posix(), (worktree / ".dev-flow-session.link").read_text(encoding="utf-8").strip())

            with contextlib.redirect_stdout(io.StringIO()):
                rc = dev_flow_state.main(
                    [
                        "cleanup-worktree-link",
                        "--primary-repo-root",
                        str(primary),
                        "--branch",
                        branch,
                    ]
                )

            self.assertEqual(0, rc)
            self.assertFalse(flow_link.exists())

    def test_update_phase_cli_from_worktree_session_link_writes_primary_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            primary = Path(tmp) / "primary"
            worktree = Path(tmp) / "worktree"
            state_file = primary / "PLAN" / "demo-flow-state.md"
            branch = "feature/demo"
            state_file.parent.mkdir(parents=True)
            worktree.mkdir()
            state_file.write_text(FLOW_TEMPLATE, encoding="utf-8", newline="\n")
            dev_flow_state.write_worktree_links(
                primary_repo_root=primary,
                worktree_root=worktree,
                branch=branch,
                flow_state_abs_path=state_file,
            )

            old_cwd = Path.cwd()
            try:
                os.chdir(worktree)
                with contextlib.redirect_stdout(io.StringIO()):
                    rc = dev_flow_state.main(
                        [
                            "update-phase",
                            "--phase",
                            "01",
                            "--status",
                            "completed",
                            "--evidence",
                            "worktree writeback verified",
                            "--branch",
                            branch,
                        ]
                    )
            finally:
                os.chdir(old_cwd)

            self.assertEqual(0, rc)
            self.assertIn("| 01 | Design | completed | worktree writeback verified |", state_file.read_text(encoding="utf-8"))

    def test_next_phase_prefers_in_progress_before_first_pending(self):
        phase = dev_flow_state.next_phase_to_run(FLOW_WITH_PROGRESS)

        self.assertEqual("06", phase["phase"])
        self.assertEqual("in_progress", phase["status"])

    def test_record_checkpoint_tracks_task_state_without_touching_flow_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            checkpoint_dir = Path(tmp) / ".dev-flow-checkpoint"
            state_file = Path(tmp) / "PLAN" / "demo-flow-state.md"
            state_file.parent.mkdir()
            state_file.write_text(FLOW_WITH_PROGRESS, encoding="utf-8", newline="\n")

            checkpoint = dev_flow_state.record_checkpoint(
                flow_id="20260629_01_demo",
                phase="06",
                task_id="Task-1",
                state="code_done",
                checkpoint_dir=checkpoint_dir,
                note="implementation written",
                now="2026-06-29T12:00:00Z",
            )

            data = json.loads(checkpoint.read_text(encoding="utf-8"))
            self.assertEqual("code_done", data["phases"]["06"]["tasks"]["Task-1"]["state"])
            self.assertEqual(FLOW_WITH_PROGRESS, state_file.read_text(encoding="utf-8"))

    def test_capture_learning_redacts_sensitive_values_before_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            learnings = Path(tmp) / ".dev-flow" / "learnings.md"

            result = dev_flow_state.capture_learning(
                learnings_file=learnings,
                phase="06",
                date="2026-06-29",
                experience="DB failed with password=prod-secret and token: abc123",
                trigger="postgres://app:db-secret@localhost/prod",
                prevention="Move api_key=live-key to env vars",
            )

            text = learnings.read_text(encoding="utf-8")
            self.assertGreaterEqual(result.redactions, 4)
            self.assertIn("<redacted>", text)
            self.assertNotIn("prod-secret", text)
            self.assertNotIn("abc123", text)
            self.assertNotIn("db-secret", text)
            self.assertNotIn("live-key", text)

    def test_capture_learning_concurrent_writes_do_not_drop_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            learnings = Path(tmp) / ".dev-flow" / "learnings.md"

            def write(index: int) -> None:
                dev_flow_state.capture_learning(
                    learnings_file=learnings,
                    phase="06",
                    date="2026-06-29",
                    experience=f"learning {index}",
                    trigger=f"trigger {index}",
                    prevention=f"prevention {index}",
                )

            with ThreadPoolExecutor(max_workers=6) as pool:
                list(pool.map(write, range(12)))

            text = learnings.read_text(encoding="utf-8")
            for index in range(12):
                self.assertIn(f"learning {index}", text)

    def test_capture_learning_archives_large_file_and_keeps_main_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            learnings = Path(tmp) / ".dev-flow" / "learnings.md"
            learnings.parent.mkdir()
            old_rows = "\n".join(f"| 2026-06-{day:02d} | old {day} | trigger | prevention |" for day in range(1, 20))
            learnings.write_text(
                "# Dev-Flow 学习库\n> active_quarter: 2026-Q2\n\n### [phase:06] Implement Phase (06)\n| 日期 | 经验描述 | 触发场景 | 预防措施 |\n|------|----------|----------|----------|\n"
                + old_rows
                + "\n",
                encoding="utf-8",
                newline="\n",
            )

            result = dev_flow_state.capture_learning(
                learnings_file=learnings,
                phase="06",
                date="2026-06-29",
                experience="new archived learning",
                trigger="large file",
                prevention="keep index",
                archive_threshold_bytes=350,
                recent_entries=2,
                now=datetime(2026, 6, 29, tzinfo=timezone.utc),
            )

            self.assertIsNotNone(result.archived_to)
            assert result.archived_to is not None
            self.assertTrue(result.archived_to.exists())
            main = learnings.read_text(encoding="utf-8")
            archive = result.archived_to.read_text(encoding="utf-8")
            self.assertIn("## 归档索引", main)
            self.assertIn(result.archived_to.name, main)
            self.assertIn("new archived learning", main)
            self.assertIn("old 1", archive)

    def test_generate_resume_for_stale_in_progress_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            state_file = Path(tmp) / "PLAN" / "demo-flow-state.md"
            checkpoint_dir = Path(tmp) / ".dev-flow-checkpoint"
            log_file = Path(tmp) / "failure.log"
            state_file.parent.mkdir()
            state_file.write_text(FLOW_WITH_PROGRESS, encoding="utf-8", newline="\n")
            dev_flow_state.record_checkpoint(
                flow_id="20260629_01_demo",
                phase="06",
                task_id="Task-1",
                state="code_done",
                checkpoint_dir=checkpoint_dir,
                now="2026-06-29T12:00:00Z",
            )
            state_file.with_name(state_file.name + ".lock").write_text(
                json.dumps({"session_id": "crashed", "heartbeat": 1}),
                encoding="utf-8",
                newline="\n",
            )
            log_file.write_text("\n".join(f"line {i}" for i in range(30)), encoding="utf-8", newline="\n")

            resume = dev_flow_state.generate_resume(
                state_file,
                checkpoint_dir=checkpoint_dir,
                failure_log=log_file,
                changed_files=["scripts/dev_flow_state.py"],
                now_epoch=dev_flow_state.STALE_AFTER_SECONDS + 10,
            )

            text = resume.read_text(encoding="utf-8")
            self.assertIn("Phase 06", text)
            self.assertIn("scripts/dev_flow_state.py", text)
            self.assertIn("line 29", text)
            self.assertIn("Task-1", text)
            self.assertIn("rerun current Phase verification", text)

    def test_generate_resume_requires_stale_heartbeat_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            state_file = Path(tmp) / "PLAN" / "demo-flow-state.md"
            state_file.parent.mkdir()
            state_file.write_text(FLOW_WITH_PROGRESS, encoding="utf-8", newline="\n")

            resume = dev_flow_state.generate_resume(state_file)

            self.assertIsNone(resume)


if __name__ == "__main__":
    unittest.main()
