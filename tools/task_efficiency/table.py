"""Table and index manager for incremental task efficiency caching and markdown reporting."""

from __future__ import annotations

import re
from dataclasses import asdict
from pathlib import Path
from typing import Any

from tools.task_efficiency.dashboard import generate_dashboard_html
from tools.task_efficiency.db import DEFAULT_DB_PATH, EfficiencyDatabase
from tools.task_efficiency.git_footprint import (
    compute_git_docs_tools_loc,
    compute_working_tree_docs_tools_loc,
)
from tools.task_efficiency.metrics import measure_git_commit_codebase, measure_working_tree_codebase
from tools.task_efficiency.models import TaskEfficiencyReport
from tools.task_efficiency.parsers import TranscriptAnalyzer
from tools.task_efficiency.snapshots import (
    DEFAULT_SNAPSHOTS_DIR,
    export_task_snapshot,
    hydrate_missing_snapshots,
)


class TableManager:
    """Manages incremental task metrics indexing, markdown table generation, and dashboard sync."""

    def __init__(
        self,
        *,
        repo_root: Path,
        db_path: Path | None = None,
        snapshots_dir: Path | None = None,
    ) -> None:
        """Initialize TableManager with repository root and SQLite database.

        Args:
            repo_root: Root path of git repository.
            db_path: Optional SQLite database file path.
            snapshots_dir: Optional directory for per-task JSON metric snapshots.
        """
        self.repo_root = repo_root
        self.reports_dir = repo_root / "docs" / "engineering" / "reports"
        self.table_path = self.reports_dir / "task_efficiency_table.md"
        self.dashboard_path = self.reports_dir / "task_efficiency_dashboard.html"
        self.archive_dir = repo_root / "docs" / "engineering" / "tasks" / "archive"
        self.snapshots_dir = snapshots_dir if snapshots_dir is not None else (repo_root / DEFAULT_SNAPSHOTS_DIR)

        actual_db_path = db_path if db_path is not None else (repo_root / DEFAULT_DB_PATH)
        self.db_path = actual_db_path
        self.db = EfficiencyDatabase(db_path=actual_db_path)

    def _resolve_task_frontmatter_metadata(self, *, task_id: str) -> tuple[str, str]:
        """Extract title and task_type from archived or active task markdown file.

        Args:
            task_id: Task identifier (e.g. TASK-119).

        Returns:
            Tuple of (task_title, task_type).
        """
        clean_id = task_id.upper().strip()
        num_part = clean_id[5:] if clean_id.startswith("TASK-") or clean_id.startswith("TASK_") else clean_id
        patterns = [f"*{clean_id}*.md"]
        if num_part.isdigit():
            patterns.append(f"*TASK-{int(num_part):03d}*.md")
            patterns.append(f"*TASK-{int(num_part)}*.md")

        search_dirs = (
            self.archive_dir,
            self.repo_root / "docs" / "engineering" / "tasks" / "active",
            self.repo_root / "docs" / "engineering" / "tasks" / "planned",
        )
        candidate_files = [p for sdir in search_dirs for pat in patterns for p in sdir.glob(pat)]

        for p in candidate_files:
            try:
                content = p.read_text(encoding="utf-8")
                title = task_id
                task_type = "REFACTORING"
                m_title = re.search(r"^title:\s*(.+)$", content, re.MULTILINE)
                if m_title:
                    title = m_title.group(1).strip()
                m_type = re.search(r"^task_type:\s*(\w+)", content, re.MULTILINE)
                if m_type:
                    task_type = m_type.group(1).strip()
                return title, task_type
            except OSError:
                pass
        return task_id, "REFACTORING"

    def _resolve_archive_commit_info(self, *, task_id: str) -> tuple[str | None, str | None]:
        """Find the git commit hash and commit ISO timestamp where the task archive was created.

        Args:
            task_id: Task identifier (e.g. TASK-119).

        Returns:
            Tuple of (commit_hash, commit_iso_timestamp).
        """
        import subprocess

        res = subprocess.run(
            ["git", "log", "-n", "1", "--format=%H|%cI", "--", f"*{task_id}*logs.zip"],
            cwd=self.repo_root,
            capture_output=True,
            check=False,
        )
        if res.returncode == 0 and res.stdout:
            stdout_str = res.stdout.decode("utf-8", errors="replace").strip()
            if stdout_str and "|" in stdout_str:
                chash, ctime = stdout_str.split("|", 1)
                return chash.strip(), ctime.strip()
            if stdout_str:
                return stdout_str, None

        res_head = subprocess.run(
            ["git", "log", "-n", "1", "--format=%H|%cI"],
            cwd=self.repo_root,
            capture_output=True,
            check=False,
        )
        if res_head.returncode == 0 and res_head.stdout:
            stdout_str = res_head.stdout.decode("utf-8", errors="replace").strip()
            if stdout_str and "|" in stdout_str:
                chash, ctime = stdout_str.split("|", 1)
                return chash.strip(), ctime.strip()
        return None, None

    def _resolve_companion_preparation_archive(self, *, task_id: str) -> Path | None:
        """Find companion preparation archive for a given task ID if it exists.

        Args:
            task_id: Task identifier (e.g. TASK-143).

        Returns:
            Path to companion preparation log zip if found, None otherwise.
        """
        exact = self.archive_dir / f"{task_id}-preparation-logs.zip"
        if exact.exists():
            return exact

        m = re.search(r"TASK-(\d+)", task_id)
        num_str = m.group(1) if m else task_id

        for p in self.archive_dir.glob("TASK-*-preparation-logs.zip"):
            tokens = re.split(r"[_.-]", p.name)
            if task_id in p.name or num_str in tokens:
                return p
        for p in self.archive_dir.glob("TASK-*-preparing-logs.zip"):
            tokens = re.split(r"[_.-]", p.name)
            if task_id in p.name or num_str in tokens:
                return p
        return None

    def record_task_report(
        self,
        *,
        report: TaskEfficiencyReport,
        codebase_override: dict[str, Any] | None = None,
        commit_hash: str | None = None,
        commit_timestamp: str | None = None,
        task_title: str | None = None,
        render_reports: bool = True,
    ) -> None:
        """Record or update a single task report in SQLite, persist its JSON snapshot, and optionally render reports.

        Args:
            report: Populated TaskEfficiencyReport.
            codebase_override: Optional precomputed codebase size dict.
            commit_hash: Optional commit hash override.
            commit_timestamp: Optional commit timestamp override.
            task_title: Optional task title override.
            render_reports: When True, regenerate global markdown table and HTML dashboard.
        """
        if not self.db.get_task_ids():
            hydrate_missing_snapshots(db=self.db, snapshots_dir=self.snapshots_dir)
        if not self.db.get_task_ids():
            self.sync_all(force=False, render_reports=render_reports)

        cb_dict = dict(codebase_override) if codebase_override is not None else None
        if cb_dict is None and not report.codebase_size:
            cm = measure_working_tree_codebase(repo_root=self.repo_root)
            cb_dict = asdict(cm)
        elif cb_dict is None:
            cb_dict = dict(report.codebase_size)

        if "docs_lines" not in cb_dict or "tools_lines" not in cb_dict:
            docs_loc, tools_loc = compute_working_tree_docs_tools_loc(repo_root=self.repo_root)
            cb_dict.setdefault("docs_lines", docs_loc)
            cb_dict.setdefault("tools_lines", tools_loc)

        f_title, f_type = self._resolve_task_frontmatter_metadata(task_id=report.task_id)
        actual_title = task_title if task_title else f_title

        c_hash = commit_hash
        c_time = commit_timestamp
        if not c_hash or not c_time:
            arch_hash, arch_time = self._resolve_archive_commit_info(task_id=report.task_id)
            if not c_hash:
                c_hash = arch_hash
            if not c_time:
                c_time = arch_time

        self.db.upsert_task_report(
            report=report,
            codebase_size=cb_dict,
            commit_hash=c_hash,
            commit_timestamp=c_time,
            task_title=actual_title,
            task_type=f_type,
        )
        export_task_snapshot(db=self.db, task_id=report.task_id, snapshots_dir=self.snapshots_dir)
        if render_reports:
            self.render_markdown_table()

    def sync_all(self, *, force: bool = False, render_reports: bool = True) -> int:
        """Hydrate missing tasks from JSON snapshots, then incrementally parse any archives lacking snapshots.

        Args:
            force: Recompute all tasks from archives even if already in database or snapshots.
            render_reports: When True, regenerate global markdown table and HTML dashboard.

        Returns:
            Count of newly hydrated/updated tasks.
        """
        hydrated_count = 0
        if not force:
            hydrated_count = hydrate_missing_snapshots(db=self.db, snapshots_dir=self.snapshots_dir)

        all_zips = [
            p
            for p in self.archive_dir.glob("TASK-*-logs.zip")
            if not p.name.endswith("-preparation-logs.zip") and not p.name.endswith("-preparing-logs.zip")
        ]

        all_zips.sort(key=lambda p: int(m.group(1)) if (m := re.search(r"TASK-(\d+)", p.name)) else 0)
        updated_count = 0

        for zip_path in all_zips:
            task_id_match = re.search(r"(TASK-\d+)", zip_path.name)
            task_id = task_id_match.group(1) if task_id_match else zip_path.stem

            existing_record = self.db.get_task(task_id=task_id)
            if not force and existing_record is not None:
                continue

            prep_zip = self._resolve_companion_preparation_archive(task_id=task_id)
            analyzer = TranscriptAnalyzer(archive_path=zip_path, preparation_archive_path=prep_zip)
            rep = analyzer.analyze()
            if not rep:
                continue

            c_hash, c_time = self._resolve_archive_commit_info(task_id=task_id)
            existing_cb = existing_record.get("codebase_size") if existing_record else None
            if (
                existing_cb
                and existing_cb.get("src_lines", 0) > 0
                and existing_record is not None
                and existing_record.get("commit_hash") == c_hash
            ):
                cb_dict = dict(existing_cb)
            elif c_hash:
                cm = measure_git_commit_codebase(repo_root=self.repo_root, commit_hash=c_hash)
                cb_dict = asdict(cm)
            else:
                cm = measure_working_tree_codebase(repo_root=self.repo_root)
                cb_dict = asdict(cm)

            if c_hash:
                docs_loc, tools_loc = compute_git_docs_tools_loc(commit_ref=c_hash, repo_root=self.repo_root)
            else:
                docs_loc, tools_loc = compute_working_tree_docs_tools_loc(repo_root=self.repo_root)

            cb_dict["docs_lines"] = docs_loc
            cb_dict["tools_lines"] = tools_loc

            f_title, f_type = self._resolve_task_frontmatter_metadata(task_id=task_id)

            self.db.upsert_task_report(
                report=rep,
                codebase_size=cb_dict,
                commit_hash=c_hash,
                commit_timestamp=c_time,
                task_title=f_title,
                task_type=f_type,
            )
            export_task_snapshot(db=self.db, task_id=task_id, snapshots_dir=self.snapshots_dir)
            updated_count += 1

        if render_reports:
            self.render_markdown_table()
        return hydrated_count + updated_count

    def render_markdown_table(self, *, index: dict[str, dict[str, Any]] | None = None) -> str:
        """Render markdown table from SQLite, update HTML dashboard, and write to table_path.

        Args:
            index: Ignored for backwards compatibility; queries SQLite directly.

        Returns:
            Rendered markdown string.
        """
        del index
        rendered = self.db.export_markdown_table(output_path=self.table_path)
        try:
            generate_dashboard_html(
                db_path=self.db_path,
                out_html=self.dashboard_path,
            )
        except Exception as exc:
            print(f"⚠️ Warning: Failed to regenerate dashboard HTML: {exc}")
        return rendered
