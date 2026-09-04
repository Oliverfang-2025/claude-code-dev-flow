#!/usr/bin/env python3
"""Cross-platform dev-flow state file utilities."""

from __future__ import annotations

import argparse
import contextlib
import datetime as _dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Callable


TERMINAL_STATUSES = {"completed", "failed", "skipped"}
VALID_STATUSES = {"pending", "in_progress", *TERMINAL_STATUSES}
CHECKPOINT_STATES = {"not_started", "code_done", "verified"}
STALE_AFTER_SECONDS = 30 * 60
LEARNINGS_ARCHIVE_BYTES = 500 * 1024
LEARNINGS_RECENT_ROWS = 50

PHASE_KEYS = {
    "1": "01",
    "01": "01",
    "2": "02",
    "02": "02",
    "3": "03",
    "03": "03",
    "4": "04",
    "04": "04",
    "5": "05",
    "05": "05",
    "6": "06",
    "06": "06",
    "7": "07",
    "07": "07",
    "8": "08",
    "08": "08",
    "9": "09",
    "09": "09",
    "10": "10",
    "11": "11",
    "12": "12",
    "13": "13",
}

PHASE_NAMES = {
    "01": "Design",
    "02": "Design Review",
    "03": "Test Plan",
    "04": "Implementation Plan",
    "05": "Worktree",
    "06": "Implement",
    "07": "Code Review",
    "08": "Merge Verify",
    "09": "E2E",
    "10": "Business Closure Verify",
    "11": "Commit",
    "12": "Update",
    "13": "Submit Learnings",
}

LEARNING_KV_SECRET_RE = re.compile(
    r"(?i)\b(password|passwd|pwd|token|access[_-]?token|refresh[_-]?token|api[_-]?key|secret|client[_-]?secret|private[_-]?key)\b(\s*[:=]\s*)(\"[^\"]*\"|'[^']*'|[^|\s,;]+)"
)
LEARNING_URL_SECRET_RE = re.compile(r"(?i)\b((?:postgres(?:ql)?|mysql|mongodb|redis)://[^:\s/@]+:)([^@\s|]+)(@)")
LEARNING_JDBC_SECRET_RE = re.compile(r"(?i)\b((?:jdbc:[^|\s;]+)(?:;|&|\?)password=)([^;|\s&]+)")
LEARNING_PRIVATE_KEY_RE = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----",
    re.DOTALL,
)


@dataclass(frozen=True)
class LearningCaptureResult:
    learnings_file: Path
    redactions: int
    archived_to: Path | None


class LockBusyError(RuntimeError):
    """Raised when another live session owns the state file lock."""


def _utc_now() -> _dt.datetime:
    return _dt.datetime.now(tz=_dt.timezone.utc)


def _timestamp_for_backup() -> str:
    return _utc_now().strftime("%Y%m%dT%H%M%S%fZ")


def _display_timestamp(now: str | None = None) -> str:
    return now or _dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _as_posix_abs(path: os.PathLike[str] | str) -> str:
    return Path(path).expanduser().resolve().as_posix()


def _sanitize_table_cell(value: str) -> str:
    return " ".join(value.replace("|", "/").splitlines()).strip()


def _lock_metadata(lock_path: Path) -> dict:
    try:
        raw = lock_path.read_text(encoding="utf-8").strip()
    except FileNotFoundError:
        return {}
    if not raw:
        return {}
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {"raw": raw}


def _is_stale(metadata: dict, now: float | None = None) -> bool:
    heartbeat = metadata.get("heartbeat")
    if heartbeat is None:
        return False
    try:
        heartbeat_value = float(heartbeat)
    except (TypeError, ValueError):
        return False
    return (now or time.time()) - heartbeat_value > STALE_AFTER_SECONDS


class StateFileLock:
    """Advisory one-byte file lock plus JSON sidecar metadata."""

    def __init__(self, state_file: os.PathLike[str] | str, session_id: str | None = None):
        self.state_file = Path(state_file)
        self.lock_path = self.state_file.with_name(self.state_file.name + ".lock")
        self.guard_path = self.state_file.with_name(self.state_file.name + ".lock.guard")
        self.session_id = session_id or str(uuid.uuid4())
        self._handle = None

    def __enter__(self) -> "StateFileLock":
        self.lock_path.parent.mkdir(parents=True, exist_ok=True)
        self._handle = open(self.guard_path, "a+b")
        self._ensure_lock_byte()
        try:
            self._acquire_platform_lock()
        except OSError as exc:
            metadata = _lock_metadata(self.lock_path)
            owner = metadata.get("session_id", "unknown")
            self._handle.close()
            self._handle = None
            raise LockBusyError(f"{self.state_file} is locked by session {owner}") from exc

        try:
            metadata = _lock_metadata(self.lock_path)
            if metadata and _is_stale(metadata) and self.state_file.exists():
                create_backup(self.state_file)
            self._write_metadata()
            return self
        except Exception:
            self.__exit__(*sys.exc_info())
            raise

    def __exit__(self, exc_type, exc, tb) -> None:
        try:
            self._release_platform_lock()
        finally:
            if self._handle is not None:
                self._handle.close()
                self._handle = None
            with contextlib.suppress(FileNotFoundError, PermissionError):
                self.lock_path.unlink()
            with contextlib.suppress(FileNotFoundError, PermissionError):
                self.guard_path.unlink()

    def heartbeat(self) -> None:
        self._write_metadata()

    def _ensure_lock_byte(self) -> None:
        assert self._handle is not None
        self._handle.seek(0, os.SEEK_END)
        if self._handle.tell() == 0:
            self._handle.write(b"\0")
            self._handle.flush()
            os.fsync(self._handle.fileno())

    def _acquire_platform_lock(self) -> None:
        assert self._handle is not None
        self._handle.seek(0)
        if os.name == "nt":
            import msvcrt

            msvcrt.locking(self._handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            fcntl.flock(self._handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)

    def _release_platform_lock(self) -> None:
        if self._handle is None:
            return
        self._handle.seek(0)
        if os.name == "nt":
            import msvcrt

            with contextlib.suppress(OSError):
                msvcrt.locking(self._handle.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl

            with contextlib.suppress(OSError):
                fcntl.flock(self._handle.fileno(), fcntl.LOCK_UN)

    def _write_metadata(self) -> None:
        metadata = {
            "pid": os.getpid(),
            "session_id": self.session_id,
            "heartbeat": time.time(),
            "state_file": str(self.state_file.resolve()),
        }
        self.lock_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")


def create_backup(path: os.PathLike[str] | str, keep: int = 5) -> Path | None:
    source = Path(path)
    if not source.exists():
        return None
    backup_dir = source.parent / ".flow-state.bak"
    backup_dir.mkdir(parents=True, exist_ok=True)
    backup = backup_dir / f"{source.name}.{_timestamp_for_backup()}.md"
    shutil.copy2(source, backup)

    backups = sorted(
        backup_dir.glob(f"{source.name}.*.md"),
        key=lambda item: item.stat().st_mtime,
        reverse=True,
    )
    for old in backups[keep:]:
        with contextlib.suppress(FileNotFoundError):
            old.unlink()
    return backup


def atomic_write_text(path: os.PathLike[str] | str, content: str, *, backup: bool = True) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    if backup and target.exists():
        create_backup(target)

    fd, temp_name = tempfile.mkstemp(prefix=f".{target.name}.", suffix=".tmp", dir=str(target.parent), text=True)
    temp_path = Path(temp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_path, target)
    except Exception:
        with contextlib.suppress(FileNotFoundError):
            temp_path.unlink()
        raise


def update_text_locked(
    path: os.PathLike[str] | str,
    transform: Callable[[str], str],
    *,
    session_id: str | None = None,
) -> None:
    state_file = Path(path)
    with StateFileLock(state_file, session_id=session_id):
        original = _read_text(state_file)
        updated = transform(original)
        atomic_write_text(state_file, updated, backup=True)


_THREAD_LOCKS_GUARD = threading.Lock()
_THREAD_LOCKS: dict[str, threading.Lock] = {}


def _thread_lock_for(path: Path) -> threading.Lock:
    """按规范化路径返回进程内互斥锁（同路径的并发线程串行化）。"""
    key = str(path.resolve()).replace("\\", "/").lower()
    with _THREAD_LOCKS_GUARD:
        lock = _THREAD_LOCKS.get(key)
        if lock is None:
            lock = threading.Lock()
            _THREAD_LOCKS[key] = lock
        return lock


def _with_lock_retry(
    path: os.PathLike[str] | str,
    operation: Callable[[], LearningCaptureResult | int],
    *,
    session_id: str | None = None,
    timeout_seconds: float = 10.0,
    poll_seconds: float = 0.05,
) -> LearningCaptureResult | int:
    target = Path(path)
    deadline = time.time() + timeout_seconds
    # 同进程多线程先过线程锁：flock 的跨线程语义存在平台边缘案例
    # （CI ubuntu 实测并发丢行），进程内互斥交给 threading.Lock 根治，
    # 跨进程互斥仍由 StateFileLock 的文件锁承担。
    with _thread_lock_for(target):
        while True:
            try:
                with StateFileLock(target, session_id=session_id):
                    return operation()
            except (LockBusyError, PermissionError):
                if time.time() >= deadline:
                    raise
                time.sleep(poll_seconds)


def redact_sensitive_text(text: str) -> tuple[str, int]:
    redactions = 0

    def replace_kv(match: re.Match[str]) -> str:
        nonlocal redactions
        redactions += 1
        return f"{match.group(1)}{match.group(2)}<redacted>"

    def replace_url(match: re.Match[str]) -> str:
        nonlocal redactions
        redactions += 1
        return f"{match.group(1)}<redacted>{match.group(3)}"

    def replace_jdbc(match: re.Match[str]) -> str:
        nonlocal redactions
        redactions += 1
        return f"{match.group(1)}<redacted>"

    def replace_private_key(_match: re.Match[str]) -> str:
        nonlocal redactions
        redactions += 1
        return "<redacted-private-key>"

    redacted = LEARNING_PRIVATE_KEY_RE.sub(replace_private_key, text)
    redacted = LEARNING_KV_SECRET_RE.sub(replace_kv, redacted)
    redacted = LEARNING_URL_SECRET_RE.sub(replace_url, redacted)
    redacted = LEARNING_JDBC_SECRET_RE.sub(replace_jdbc, redacted)
    return redacted, redactions


def _quarter_key(now: _dt.datetime) -> str:
    quarter = ((now.month - 1) // 3) + 1
    return f"{now.year}-Q{quarter}"


def _month_key(now: _dt.datetime) -> str:
    return now.strftime("%Y%m")


def _default_learnings_template(now: _dt.datetime) -> str:
    return "\n".join(
        [
            "# Dev-Flow 学习库",
            "",
            "> 本文件由 dev-flow 自动维护，记录项目内执行经验。",
            f"> active_quarter: {_quarter_key(now)}",
            "",
            "## 归档索引",
            "",
            "| 月份 | 文件 | 说明 |",
            "|------|------|------|",
            "| — | — | — |",
            "",
            "## Phase 执行经验",
            "",
        ]
    )


def _ensure_active_quarter(content: str, now: _dt.datetime) -> str:
    quarter = _quarter_key(now)
    pattern = re.compile(r"(?m)^>\s*active_quarter:\s*\S+\s*$")
    if pattern.search(content):
        return pattern.sub(f"> active_quarter: {quarter}", content, count=1)
    lines = content.splitlines()
    insert_at = 1 if lines else 0
    lines.insert(insert_at, f"> active_quarter: {quarter}")
    return "\n".join(lines).rstrip() + "\n"


def _active_quarter(content: str) -> str | None:
    match = re.search(r"(?m)^>\s*active_quarter:\s*(\S+)\s*$", content)
    return match.group(1) if match else None


def _learning_section_heading(phase_key: str) -> str:
    return f"### [phase:{phase_key}] {PHASE_NAMES[phase_key]} Phase ({phase_key})"


def _learning_row(date: str, experience: str, trigger: str, prevention: str) -> str:
    return (
        f"| {_sanitize_table_cell(date)} | {_sanitize_table_cell(experience)} | "
        f"{_sanitize_table_cell(trigger)} | {_sanitize_table_cell(prevention)} |"
    )


def _append_learning_row(content: str, phase_key: str, row: str) -> str:
    heading_re = re.compile(rf"(?m)^###\s+\[phase:{re.escape(phase_key)}\].*$")
    match = heading_re.search(content)
    table_header = "| 日期 | 经验描述 | 触发场景 | 预防措施 |\n|------|----------|----------|----------|"
    if not match:
        section = f"\n{_learning_section_heading(phase_key)}\n{table_header}\n{row}\n"
        return content.rstrip() + "\n" + section

    section_start = match.end()
    next_heading = re.search(r"(?m)^###\s+", content[section_start:])
    section_end = section_start + next_heading.start() if next_heading else len(content)
    section = content[section_start:section_end].rstrip()
    if "| 日期 | 经验描述 | 触发场景 | 预防措施 |" not in section:
        section = section + "\n" + table_header
    section = section + "\n" + row + "\n"
    return content[:section_start] + section + content[section_end:]


def _extract_recent_learning_rows(content: str, keep: int) -> list[str]:
    rows: list[str] = []
    for line in content.splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        if set(stripped.replace("|", "").replace(" ", "")) <= {"-"}:
            continue
        if "日期" in stripped or "月份" in stripped or "—" in stripped:
            continue
        rows.append(stripped)
    return rows[-keep:]


def _archive_learnings_content(
    *,
    learnings_file: Path,
    content: str,
    now: _dt.datetime,
    reason: str,
    recent_entries: int,
) -> tuple[str, Path]:
    archive_path = learnings_file.with_name(f"learnings.archive-{_month_key(now)}.md")
    timestamp = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    existing_archive = archive_path.read_text(encoding="utf-8") if archive_path.exists() else "# Dev-Flow Learnings Archive\n"
    archive_content = (
        existing_archive.rstrip()
        + f"\n\n## Snapshot {timestamp} ({reason})\n\n"
        + content.rstrip()
        + "\n"
    )
    atomic_write_text(archive_path, archive_content, backup=False)

    recent_rows = _extract_recent_learning_rows(content, recent_entries)
    if not recent_rows:
        recent_rows = ["| — | — | — | — |"]
    main = "\n".join(
        [
            "# Dev-Flow 学习库",
            "",
            "> 本文件由 dev-flow 自动维护，记录项目内执行经验。",
            f"> active_quarter: {_quarter_key(now)}",
            "",
            "## 归档索引",
            "",
            "| 月份 | 文件 | 说明 |",
            "|------|------|------|",
            f"| {_month_key(now)} | `{archive_path.name}` | {reason}; archived at {timestamp} |",
            "",
            "## 最近学习条目",
            "",
            "| 日期 | 经验描述 | 触发场景 | 预防措施 |",
            "|------|----------|----------|----------|",
            *recent_rows,
            "",
            "## Phase 执行经验",
            "",
        ]
    )
    return main, archive_path


def _maybe_archive_learnings(
    *,
    learnings_file: Path,
    content: str,
    now: _dt.datetime,
    archive_threshold_bytes: int,
    recent_entries: int,
) -> tuple[str, Path | None]:
    if not content.strip():
        return content, None

    active = _active_quarter(content)
    current = _quarter_key(now)
    if active and active != current:
        return _archive_learnings_content(
            learnings_file=learnings_file,
            content=content,
            now=now,
            reason=f"quarter rollover {active} -> {current}",
            recent_entries=recent_entries,
        )

    if len(content.encode("utf-8")) > archive_threshold_bytes:
        return _archive_learnings_content(
            learnings_file=learnings_file,
            content=content,
            now=now,
            reason=f"size > {archive_threshold_bytes} bytes",
            recent_entries=recent_entries,
        )
    return content, None


def capture_learning(
    *,
    learnings_file: os.PathLike[str] | str,
    phase: str,
    experience: str,
    trigger: str,
    prevention: str,
    date: str | None = None,
    session_id: str | None = None,
    archive_threshold_bytes: int = LEARNINGS_ARCHIVE_BYTES,
    recent_entries: int = LEARNINGS_RECENT_ROWS,
    now: _dt.datetime | None = None,
) -> LearningCaptureResult:
    phase_key = normalize_phase(phase)
    target = Path(learnings_file)
    current_time = now or _utc_now()
    row_date = date or current_time.strftime("%Y-%m-%d")

    raw = "\n".join([experience, trigger, prevention])
    redacted, redactions = redact_sensitive_text(raw)
    safe_experience, safe_trigger, safe_prevention = redacted.split("\n", 2)
    row = _learning_row(row_date, safe_experience, safe_trigger, safe_prevention)

    def operation() -> LearningCaptureResult:
        content = target.read_text(encoding="utf-8") if target.exists() else _default_learnings_template(current_time)
        content = _ensure_active_quarter(content, current_time)
        content, archived_to = _maybe_archive_learnings(
            learnings_file=target,
            content=content,
            now=current_time,
            archive_threshold_bytes=archive_threshold_bytes,
            recent_entries=recent_entries,
        )
        content = _append_learning_row(content, phase_key, row)
        content, post_archive = _maybe_archive_learnings(
            learnings_file=target,
            content=content,
            now=current_time,
            archive_threshold_bytes=archive_threshold_bytes,
            recent_entries=recent_entries,
        )
        atomic_write_text(target, content, backup=True)
        return LearningCaptureResult(target, redactions, post_archive or archived_to)

    result = _with_lock_retry(target, operation, session_id=session_id)
    assert isinstance(result, LearningCaptureResult)
    return result


def sanitize_learnings_file(
    learnings_file: os.PathLike[str] | str,
    *,
    session_id: str | None = None,
) -> int:
    target = Path(learnings_file)

    def operation() -> int:
        if not target.exists():
            return 0
        content = target.read_text(encoding="utf-8")
        redacted, redactions = redact_sensitive_text(content)
        if redactions:
            atomic_write_text(target, redacted, backup=True)
        return redactions

    result = _with_lock_retry(target, operation, session_id=session_id)
    assert isinstance(result, int)
    return result


def normalize_phase(phase: str) -> str:
    try:
        return PHASE_KEYS[phase]
    except KeyError as exc:
        raise ValueError(f"Unknown phase: {phase}") from exc


def update_phase(
    state_file: os.PathLike[str] | str,
    phase: str,
    status: str,
    evidence: str = "",
    *,
    now: str | None = None,
    session_id: str | None = None,
) -> None:
    phase_key = normalize_phase(phase)
    if status not in VALID_STATUSES:
        raise ValueError(f"Unknown status: {status}")
    evidence = _sanitize_table_cell(evidence)
    if status in TERMINAL_STATUSES and not evidence:
        raise ValueError(f"Phase status '{status}' requires non-empty evidence")
    if status == "skipped" and not re.search(
        r"(?i)risk|accepted|blocker|not applicable|visible|reason|风险|接受|阻塞|不适用|原因",
        evidence,
    ):
        raise ValueError("Skipped phases require evidence naming reason and visible risk/acceptance")

    phase_name = PHASE_NAMES[phase_key]
    updated = _display_timestamp(now)
    replacement = f"| {phase_key} | {phase_name} | {status} | {evidence} | {updated} |"
    pattern = re.compile(rf"^\| {re.escape(phase_key)} \| [^|]+ \| [^|]+ \| [^|]* \| [^|]* \|$", re.MULTILINE)

    def transform(content: str) -> str:
        if not pattern.search(content):
            raise ValueError(f"Phase row not found for phase {phase_key}")
        return pattern.sub(replacement, content, count=1)

    update_text_locked(state_file, transform, session_id=session_id)


def parse_phase_rows(content: str) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    pattern = re.compile(r"^\| (?P<phase>\d{2}) \| (?P<name>[^|]+) \| (?P<status>[^|]+) \| (?P<evidence>[^|]*) \| (?P<updated>[^|]*) \|$", re.MULTILINE)
    for match in pattern.finditer(content):
        rows.append({key: value.strip() for key, value in match.groupdict().items()})
    return rows


def next_phase_to_run(content: str) -> dict[str, str] | None:
    rows = parse_phase_rows(content)
    for row in rows:
        if row["status"] == "in_progress":
            return row
    for row in rows:
        if row["status"] != "completed":
            return row
    return None


def extract_flow_id(content: str, fallback: str = "flow") -> str:
    match = re.search(r"(?m)^>\s*flow-id:\s*(\S+)\s*$", content)
    return match.group(1) if match else fallback


def record_checkpoint(
    *,
    flow_id: str,
    phase: str,
    task_id: str,
    state: str,
    checkpoint_dir: os.PathLike[str] | str = ".dev-flow-checkpoint",
    note: str = "",
    now: str | None = None,
) -> Path:
    phase_key = normalize_phase(phase)
    if state not in CHECKPOINT_STATES:
        raise ValueError(f"Unknown checkpoint state: {state}")

    directory = Path(checkpoint_dir)
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / f"{flow_id}.json"
    if target.exists():
        data = json.loads(target.read_text(encoding="utf-8"))
    else:
        data = {"flow_id": flow_id, "phases": {}}

    phase_data = data.setdefault("phases", {}).setdefault(phase_key, {"tasks": {}})
    tasks = phase_data.setdefault("tasks", {})
    tasks[task_id] = {
        "state": state,
        "updated": now or _utc_now().strftime("%Y-%m-%dT%H:%M:%SZ"),
        "note": note,
    }
    data["updated"] = tasks[task_id]["updated"]
    atomic_write_text(target, json.dumps(data, ensure_ascii=False, indent=2) + "\n", backup=False)
    return target


def _tail_lines(path: Path, count: int = 20) -> list[str]:
    if not path or not path.exists():
        return []
    return path.read_text(encoding="utf-8", errors="replace").splitlines()[-count:]


def _git_diff_names(cwd: Path) -> list[str]:
    try:
        result = subprocess.run(
            ["git", "diff", "--name-only"],
            cwd=str(cwd),
            check=False,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
        )
    except OSError:
        return []
    return [line for line in result.stdout.splitlines() if line.strip()]


def generate_resume(
    state_file: os.PathLike[str] | str,
    *,
    checkpoint_dir: os.PathLike[str] | str = ".dev-flow-checkpoint",
    failure_log: os.PathLike[str] | str | None = None,
    changed_files: list[str] | None = None,
    output_path: os.PathLike[str] | str | None = None,
    now_epoch: float | None = None,
) -> Path | None:
    state_path = Path(state_file).expanduser().resolve()
    content = state_path.read_text(encoding="utf-8")
    current = next_phase_to_run(content)
    if not current or current["status"] != "in_progress":
        return None

    metadata = _lock_metadata(state_path.with_name(state_path.name + ".lock"))
    if not metadata or not _is_stale(metadata, now=now_epoch):
        return None

    flow_id = extract_flow_id(content, fallback=state_path.stem.replace("-flow-state", ""))
    checkpoint_path = Path(checkpoint_dir) / f"{flow_id}.json"
    checkpoint_text = checkpoint_path.read_text(encoding="utf-8") if checkpoint_path.exists() else "{}"
    changes = changed_files if changed_files is not None else _git_diff_names(Path.cwd())
    log_tail = _tail_lines(Path(failure_log), 20) if failure_log else []
    output = Path(output_path) if output_path else state_path.parent / "RESUME.md"

    body = [
        f"# Resume {flow_id}",
        "",
        f"Current Phase: Phase {current['phase']} - {current['name']} ({current['status']})",
        "",
        "## Recovery Rule",
        "- Resume by rerunning current Phase verification, then continue unfinished tasks.",
        "- Tasks in code_done but not verified must rerun their Gate before completion.",
        "- Do not skip any verification previously claimed as required.",
        "- E2E recovery reruns the whole P0 suite.",
        "",
        "## Changed Files",
        *(f"- {item}" for item in changes),
        "",
        "## Checkpoint",
        "```json",
        checkpoint_text,
        "```",
        "",
        "## Failure Log Tail",
        "```",
        *log_tail,
        "```",
        "",
        "## Recommended Commands",
        f"- python scripts/dev_flow_state.py update-phase --state-file {state_path.as_posix()} --phase {current['phase']} --status in_progress",
        "- rerun current Phase verification gate",
        "- continue tasks that are not verified in the checkpoint",
        "",
    ]
    output.write_text("\n".join(body), encoding="utf-8", newline="\n")
    return output


def slugify(value: str) -> str:
    slug = value.strip().lower()
    slug = re.sub(r"[^0-9a-z\u4e00-\u9fff]+", "-", slug)
    slug = slug.strip("-")
    if not slug:
        slug = "flow"
    return slug[:40].strip("-") or "flow"


def create_flow_state(
    *,
    name: str,
    preset: str,
    plan_dir: os.PathLike[str] | str = "PLAN",
    template_path: os.PathLike[str] | str = "state/flow-state.md",
    date: str | None = None,
    now: str | None = None,
    primary_repo_root: os.PathLike[str] | str | None = None,
    skill_base: os.PathLike[str] | str | None = None,
) -> Path:
    if preset not in {"quick", "standard", "full"}:
        raise ValueError("preset must be quick, standard, or full")

    plan = Path(plan_dir)
    plan.mkdir(parents=True, exist_ok=True)
    template = _read_text(Path(template_path))
    flow_date = date or _dt.datetime.now().strftime("%Y%m%d")
    slug = slugify(name)
    existing_count = len(list(plan.glob(f"{flow_date}_*-flow-state.md")))
    timestamp = _display_timestamp(now)
    repo_root = Path(primary_repo_root).expanduser().resolve() if primary_repo_root else Path.cwd().resolve()
    skill_root = Path(skill_base).expanduser().resolve() if skill_base else Path(__file__).resolve().parents[1]

    for seq_num in range(existing_count + 1, 1000):
        seq = f"{seq_num:02d}"
        flow_id = f"{flow_date}_{seq}_{slug}"
        target = plan / f"{flow_id}-flow-state.md"
        content = (
            template.replace("{YYYYMMDD_NN_short-name}", flow_id)
            .replace("{YYYYMMDD_NN}", flow_id)
            .replace("{功能名称}", name)
            .replace("{YYYY-MM-DD HH:mm:ss}", timestamp)
            .replace("{日期}", timestamp)
            .replace("{quick|standard|full}", preset)
            .replace("{primary_repo_root}", repo_root.as_posix())
            .replace("{flow_state_abs_path}", target.resolve().as_posix())
            .replace("{skill_base}", skill_root.as_posix())
        )
        try:
            with open(target, "x", encoding="utf-8", newline="\n") as handle:
                handle.write(content)
            return target
        except FileExistsError:
            continue
    raise RuntimeError(f"Unable to allocate flow-state sequence for {flow_date}")


def _current_branch(cwd: Path) -> str | None:
    try:
        result = subprocess.run(
            ["git", "branch", "--show-current"],
            cwd=str(cwd),
            check=False,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
        )
    except OSError:
        return None
    branch = result.stdout.strip()
    return branch or None


def flow_link_path(primary_repo_root: os.PathLike[str] | str, branch: str) -> Path:
    return Path(primary_repo_root).expanduser().resolve() / ".worktrees" / f"{branch}.flow-link"


def write_worktree_links(
    *,
    primary_repo_root: os.PathLike[str] | str,
    worktree_root: os.PathLike[str] | str,
    branch: str,
    flow_state_abs_path: os.PathLike[str] | str,
) -> tuple[Path, Path]:
    primary = Path(primary_repo_root).expanduser().resolve()
    worktree = Path(worktree_root).expanduser().resolve()
    flow_link = flow_link_path(primary, branch)
    session_link = worktree / ".dev-flow-session.link"
    flow_link.parent.mkdir(parents=True, exist_ok=True)
    session_link.parent.mkdir(parents=True, exist_ok=True)
    flow_link.write_text(_as_posix_abs(flow_state_abs_path), encoding="utf-8", newline="\n")
    session_link.write_text(primary.as_posix(), encoding="utf-8", newline="\n")
    return flow_link, session_link


def cleanup_worktree_link(primary_repo_root: os.PathLike[str] | str, branch: str) -> None:
    link = flow_link_path(primary_repo_root, branch)
    with contextlib.suppress(FileNotFoundError):
        link.unlink()


def _resolve_plan_dir(plan_dir: os.PathLike[str] | str, cwd: Path) -> Path:
    plan = Path(plan_dir)
    return plan if plan.is_absolute() else cwd / plan


def resolve_state_file(
    state_file: os.PathLike[str] | str | None = None,
    *,
    plan_dir: os.PathLike[str] | str = "PLAN",
    cwd: os.PathLike[str] | str | None = None,
    branch: str | None = None,
) -> Path:
    if state_file:
        return Path(state_file).expanduser().resolve()

    current_dir = Path(cwd).expanduser().resolve() if cwd else Path.cwd().resolve()
    session_link = current_dir / ".dev-flow-session.link"
    if session_link.exists():
        linked = Path(session_link.read_text(encoding="utf-8").strip()).expanduser()
        if linked.is_file():
            return linked.resolve()

        primary = linked.resolve()
        branch_name = branch or _current_branch(current_dir)
        if branch_name:
            flow_link = flow_link_path(primary, branch_name)
            if flow_link.exists():
                target = Path(flow_link.read_text(encoding="utf-8").strip()).expanduser()
                return target.resolve()
        return find_latest_state_file(_resolve_plan_dir(plan_dir, primary))

    return find_latest_state_file(_resolve_plan_dir(plan_dir, current_dir))


def find_latest_state_file(plan_dir: os.PathLike[str] | str = "PLAN") -> Path:
    candidates = sorted(Path(plan_dir).glob("*-flow-state.md"), key=lambda item: item.stat().st_mtime, reverse=True)
    if not candidates:
        raise FileNotFoundError("No flow-state file found. Create one with dev-flow-new.ps1.")
    return candidates[0]


def _cmd_update_phase(args: argparse.Namespace) -> int:
    state_file = resolve_state_file(args.state_file, plan_dir=args.plan_dir, branch=args.branch)
    update_phase(state_file, args.phase, args.status, args.evidence or "", session_id=args.session_id)
    print(f"Updated phase {normalize_phase(args.phase)} -> {args.status}")
    print(f"State: {state_file}")
    return 0


def _cmd_new(args: argparse.Namespace) -> int:
    target = create_flow_state(
        name=args.name,
        preset=args.preset,
        plan_dir=args.plan_dir,
        template_path=args.template,
    )
    print(target)
    return 0


def _cmd_link_worktree(args: argparse.Namespace) -> int:
    flow_link, session_link = write_worktree_links(
        primary_repo_root=args.primary_repo_root,
        worktree_root=args.worktree_root,
        branch=args.branch,
        flow_state_abs_path=args.flow_state,
    )
    print(f"Flow link: {flow_link}")
    print(f"Session link: {session_link}")
    return 0


def _cmd_cleanup_worktree_link(args: argparse.Namespace) -> int:
    cleanup_worktree_link(args.primary_repo_root, args.branch)
    print(f"Removed flow link for {args.branch}")
    return 0


def _cmd_checkpoint(args: argparse.Namespace) -> int:
    target = record_checkpoint(
        flow_id=args.flow_id,
        phase=args.phase,
        task_id=args.task_id,
        state=args.state,
        checkpoint_dir=args.checkpoint_dir,
        note=args.note or "",
    )
    print(f"Checkpoint: {target}")
    return 0


def _cmd_resume(args: argparse.Namespace) -> int:
    state_file = resolve_state_file(args.state_file, plan_dir=args.plan_dir, branch=args.branch)
    target = generate_resume(
        state_file,
        checkpoint_dir=args.checkpoint_dir,
        failure_log=args.failure_log,
        output_path=args.output,
    )
    if target is None:
        print("No stale in_progress phase detected.")
        return 0
    print(f"Resume: {target}")
    return 0


def _cmd_capture_learning(args: argparse.Namespace) -> int:
    result = capture_learning(
        learnings_file=args.learnings_file,
        phase=args.phase,
        date=args.date,
        experience=args.experience,
        trigger=args.trigger,
        prevention=args.prevention,
        session_id=args.session_id,
        archive_threshold_bytes=args.archive_threshold_bytes,
        recent_entries=args.recent_entries,
    )
    print(f"Learning captured: {result.learnings_file}")
    if result.redactions:
        print(f"WARN: redacted {result.redactions} sensitive value(s) before writing.")
    if result.archived_to:
        print(f"Archived learnings to: {result.archived_to}")
    return 0


def _cmd_sanitize_learnings(args: argparse.Namespace) -> int:
    redactions = sanitize_learnings_file(args.learnings_file, session_id=args.session_id)
    print(f"Sensitive values redacted: {redactions}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="dev-flow state utilities")
    sub = parser.add_subparsers(dest="command", required=True)

    update = sub.add_parser("update-phase", help="Update a phase row in a flow-state file")
    update.add_argument("--state-file")
    update.add_argument("--plan-dir", default="PLAN")
    update.add_argument("--phase", required=True)
    update.add_argument("--status", required=True, choices=sorted(VALID_STATUSES))
    update.add_argument("--evidence", default="")
    update.add_argument("--session-id", default=None)
    update.add_argument("--branch", default=None)
    update.set_defaults(func=_cmd_update_phase)

    new = sub.add_parser("new", help="Create a flow-state file from the template")
    new.add_argument("--name", required=True)
    new.add_argument("--preset", default="full", choices=["quick", "standard", "full"])
    new.add_argument("--plan-dir", default="PLAN")
    new.add_argument("--template", default=str(Path(__file__).resolve().parents[1] / "state" / "flow-state.md"))
    new.set_defaults(func=_cmd_new)

    link = sub.add_parser("link-worktree", help="Write primary/worktree bidirectional session links")
    link.add_argument("--primary-repo-root", required=True)
    link.add_argument("--worktree-root", required=True)
    link.add_argument("--branch", required=True)
    link.add_argument("--flow-state", required=True)
    link.set_defaults(func=_cmd_link_worktree)

    cleanup = sub.add_parser("cleanup-worktree-link", help="Remove the primary repo flow link for a branch")
    cleanup.add_argument("--primary-repo-root", required=True)
    cleanup.add_argument("--branch", required=True)
    cleanup.set_defaults(func=_cmd_cleanup_worktree_link)

    checkpoint = sub.add_parser("checkpoint", help="Record interrupt checkpoint task state")
    checkpoint.add_argument("--flow-id", required=True)
    checkpoint.add_argument("--phase", required=True)
    checkpoint.add_argument("--task-id", required=True)
    checkpoint.add_argument("--state", required=True, choices=sorted(CHECKPOINT_STATES))
    checkpoint.add_argument("--checkpoint-dir", default=".dev-flow-checkpoint")
    checkpoint.add_argument("--note", default="")
    checkpoint.set_defaults(func=_cmd_checkpoint)

    resume = sub.add_parser("resume", help="Generate RESUME.md for stale in_progress state")
    resume.add_argument("--state-file")
    resume.add_argument("--plan-dir", default="PLAN")
    resume.add_argument("--branch", default=None)
    resume.add_argument("--checkpoint-dir", default=".dev-flow-checkpoint")
    resume.add_argument("--failure-log")
    resume.add_argument("--output")
    resume.set_defaults(func=_cmd_resume)

    capture = sub.add_parser("capture-learning", help="Append a sanitized learning row with locking and archival")
    capture.add_argument("--learnings-file", default=".dev-flow/learnings.md")
    capture.add_argument("--phase", required=True)
    capture.add_argument("--date")
    capture.add_argument("--experience", required=True)
    capture.add_argument("--trigger", required=True)
    capture.add_argument("--prevention", required=True)
    capture.add_argument("--session-id", default=None)
    capture.add_argument("--archive-threshold-bytes", type=int, default=LEARNINGS_ARCHIVE_BYTES)
    capture.add_argument("--recent-entries", type=int, default=LEARNINGS_RECENT_ROWS)
    capture.set_defaults(func=_cmd_capture_learning)

    sanitize = sub.add_parser("sanitize-learnings", help="Redact sensitive values already present in learnings.md")
    sanitize.add_argument("--learnings-file", default=".dev-flow/learnings.md")
    sanitize.add_argument("--session-id", default=None)
    sanitize.set_defaults(func=_cmd_sanitize_learnings)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
