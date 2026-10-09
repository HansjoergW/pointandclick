"""Table and index manager for incremental task efficiency caching and markdown reporting."""

from __future__ import annotations

import json
import re
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any

from codebase_metrics import measure_git_commit_codebase, measure_working_tree_codebase
from log_parser import TranscriptAnalyzer
from models import TaskEfficiencyReport


class TableManager:
    """Manages incremental task metrics indexing and markdown table generation."""

    def __init__(self, *, repo_root: Path) -> None:
        """Initialize TableManager with repository root.

        Args:
            repo_root: Root path of git repository.
        """
        self.repo_root = repo_root
        self.reports_dir = repo_root / "docs" / "engineering" / "reports"
        self.index_path = self.reports_dir / "task_efficiency_index.json"
        self.table_path = self.reports_dir / "task_efficiency_table.md"
        self.archive_dir = repo_root / "docs" / "engineering" / "tasks" / "archive"

    def load_index(self) -> dict[str, dict[str, Any]]:
        """Load persistent index from JSON file or return empty dict.

        Returns:
            Dictionary mapping task_id to report dict.
        """
        if not self.index_path.exists():
            return {}
        try:
            data = json.loads(self.index_path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except (json.JSONDecodeError, OSError):
            pass
        return {}

    def save_index(self, *, index: dict[str, dict[str, Any]]) -> None:
        """Save index to JSON file.

        Args:
            index: Dictionary mapping task_id to report dict.
        """
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        self.index_path.write_text(json.dumps(index, indent=2), encoding="utf-8")

    def _resolve_task_frontmatter_metadata(self, *, task_id: str) -> tuple[str, str]:
        """Extract title and task_type from archived or active task markdown file.

        Args:
            task_id: Task identifier (e.g. TASK-119).

        Returns:
            Tuple of (task_title, task_type).
        """
        import re

        clean_id = task_id.upper().strip()
        num_part = clean_id[5:] if clean_id.startswith("TASK-") or clean_id.startswith("TASK_") else clean_id
        patterns = [f"*{clean_id}*.md"]
        if num_part.isdigit():
            patterns.append(f"*TASK-{int(num_part):03d}*.md")
            patterns.append(f"*TASK-{int(num_part)}*.md")

        for search_dir in (
            self.archive_dir,
            self.repo_root / "docs" / "engineering" / "tasks" / "active",
            self.repo_root / "docs" / "engineering" / "tasks" / "planned",
        ):
            for pat in patterns:
                for p in search_dir.glob(pat):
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

    def _resolve_task_title(self, *, task_id: str) -> str:
        """Extract title from archived or active task markdown file.

        Args:
            task_id: Task identifier (e.g. TASK-119).

        Returns:
            Task title string.
        """
        title, _ = self._resolve_task_frontmatter_metadata(task_id=task_id)
        return title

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

        # Fallback: if archive was just created/committed on current branch, query HEAD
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

        Handles exact matches (e.g. TASK-143-preparation-logs.zip) and grouped
        archives (e.g. TASK-115_117_118-preparation-logs.zip).

        Args:
            task_id: Task identifier (e.g. TASK-143).

        Returns:
            Path to companion preparation log zip if found, None otherwise.
        """
        exact = self.archive_dir / f"{task_id}-preparation-logs.zip"
        if exact.exists():
            return exact

        # Extract number if format is TASK-117
        m = re.search(r"TASK-(\d+)", task_id)
        num_str = m.group(1) if m else task_id

        # Search for compound archives containing task_id or num_str, e.g. TASK-115_117_118-preparation-logs.zip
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
    ) -> None:
        """Record or update a single task report in the index and regenerate markdown table.

        Args:
            report: Populated TaskEfficiencyReport.
            codebase_override: Optional precomputed codebase size dict.
            commit_hash: Optional commit hash override.
            commit_timestamp: Optional commit timestamp override.
            task_title: Optional task title override.
        """
        index = self.load_index()
        rep_dict = asdict(report)

        if codebase_override is not None:
            rep_dict["codebase_size"] = codebase_override
        elif not rep_dict.get("codebase_size"):
            # If not provided, measure working tree
            cm = measure_working_tree_codebase(repo_root=self.repo_root)
            rep_dict["codebase_size"] = asdict(cm)

        # Populate commit, title and task_type metadata
        f_title, f_type = self._resolve_task_frontmatter_metadata(task_id=report.task_id)
        if task_title:
            rep_dict["task_title"] = task_title
        elif "task_title" not in rep_dict or not rep_dict["task_title"]:
            rep_dict["task_title"] = f_title

        rep_dict["task_type"] = f_type

        if commit_hash:
            rep_dict["commit_hash"] = commit_hash
        if commit_timestamp:
            rep_dict["commit_timestamp"] = commit_timestamp

        if not rep_dict.get("commit_hash") or not rep_dict.get("commit_timestamp"):
            c_hash, c_time = self._resolve_archive_commit_info(task_id=report.task_id)
            if c_hash and not rep_dict.get("commit_hash"):
                rep_dict["commit_hash"] = c_hash
            if c_time and not rep_dict.get("commit_timestamp"):
                rep_dict["commit_timestamp"] = c_time

        index[report.task_id] = rep_dict
        self.save_index(index=index)
        self.render_markdown_table(index=index)

    def sync_all(self, *, force: bool = False) -> int:
        """Scan archives and incrementally populate missing tasks in index.

        Args:
            force: Recompute all tasks even if already in index.

        Returns:
            Count of newly added/updated tasks.
        """
        index = self.load_index()
        # Collect execution archives, ignoring separate preparation logs (e.g. TASK-143-preparation-logs.zip)
        all_zips = [
            p
            for p in self.archive_dir.glob("TASK-*-logs.zip")
            if not p.name.endswith("-preparation-logs.zip") and not p.name.endswith("-preparing-logs.zip")
        ]

        def _sort_key(p: Path) -> int:
            import re

            m = re.search(r"TASK-(\d+)", p.name)
            return int(m.group(1)) if m else 0

        all_zips.sort(key=_sort_key)
        updated_count = 0

        for zip_path in all_zips:
            task_id_match = re.search(r"(TASK-\d+)", zip_path.name)
            task_id = task_id_match.group(1) if task_id_match else zip_path.stem

            prep_zip = self._resolve_companion_preparation_archive(task_id=task_id)
            analyzer = TranscriptAnalyzer(archive_path=zip_path, preparation_archive_path=prep_zip)

            if not force and task_id in index:
                # Refresh title and task_type from frontmatter to ensure synchronicity
                f_title, f_type = self._resolve_task_frontmatter_metadata(task_id=task_id)
                cur_row = index[task_id]
                if cur_row.get("task_title") != f_title or cur_row.get("task_type") != f_type:
                    cur_row["task_title"] = f_title
                    cur_row["task_type"] = f_type
                    updated_count += 1
                continue

            rep = analyzer.analyze()
            if not rep:
                continue

            # Resolve codebase size at archive commit or working tree
            c_hash, c_time = self._resolve_archive_commit_info(task_id=task_id)
            if c_hash:
                cm = measure_git_commit_codebase(repo_root=self.repo_root, commit_hash=c_hash)
            else:
                cm = measure_working_tree_codebase(repo_root=self.repo_root)

            rep_dict = asdict(rep)
            rep_dict["codebase_size"] = asdict(cm)
            f_title, f_type = self._resolve_task_frontmatter_metadata(task_id=task_id)
            rep_dict["task_title"] = f_title
            rep_dict["task_type"] = f_type
            rep_dict["commit_hash"] = c_hash or ""
            rep_dict["commit_timestamp"] = c_time or ""

            index[task_id] = rep_dict
            updated_count += 1

        self.save_index(index=index)
        self.render_markdown_table(index=index)
        return updated_count

    def render_markdown_table(self, *, index: dict[str, dict[str, Any]]) -> str:
        """Render markdown table from index and write to table_path.

        Args:
            index: Dictionary mapping task_id to report dict.

        Returns:
            Rendered markdown string.
        """

        def _sort_by_completion(tid: str) -> tuple[str, int]:
            import re

            row = index.get(tid, {})
            c_time = str(row.get("commit_timestamp") or "")
            m = re.search(r"(\d+)", tid)
            t_num = int(m.group(1)) if m else 0
            # Sort primary by ISO commit timestamp descending, fallback to task number
            return c_time, t_num

        sorted_task_ids = sorted(index.keys(), key=_sort_by_completion, reverse=True)

        lines: list[str] = [
            "---",
            "id: DOC-TASK-EFFICIENCY-GROWTH-TABLE",
            "title: Task Execution Efficiency and Codebase Growth Table",
            "type: general",
            "status: approved",
            "description: Chronological and cumulative metrics index tracking task execution efficiency, code churn, and codebase growth.",
            "tags: [report, metrics, efficiency, token-optimization, codebase-growth, task-audit]",
            "---",
            "",
            "# Task Efficiency & Codebase Growth Table",
            "",
            f"Total Tasks Tracked: **{len(sorted_task_ids)}** (Chronologically sorted by completion date)",
            "",
            (
                "| Date | Task | Title | Steps | Tools (Prep/Impl) | Impl Orient | Added | Deleted | Net | "
                "Read/Write | Re-Edits | src Modules (LOC) | tests/func (LOC) | Commit |"
            ),
            (
                "| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |"
            ),
        ]

        for tid in sorted_task_ids:
            row = index[tid]
            raw_date = str(row.get("commit_timestamp") or "")
            date_str = raw_date[:10] if len(raw_date) >= 10 else "-"
            title = str(row.get("task_title") or tid)
            # Truncate title if overly long for clean markdown tables
            if len(title) > 40:
                title = f"{title[:37]}..."

            steps = f"{row.get('total_steps', 0)} ({row.get('user_turns', 0)}/{row.get('planner_turns', 0)})"
            tools = row.get("total_tool_calls", 0)
            prep_tools = row.get("prep_tool_calls", 0)
            impl_tools = row.get("impl_tool_calls", tools)
            tools_str = f"{tools} ({prep_tools}/{impl_tools})"
            impl_orient = row.get("impl_orientation_calls", row.get("orientation_tool_calls_before_first_edit", 0))

            added = f"+{row.get('lines_added', 0)}"
            deleted = f"-{row.get('lines_deleted', 0)}"
            net = row.get("net_lines_changed", 0)
            net_str = f"+{net}" if net >= 0 else str(net)
            rw = f"{row.get('read_to_write_ratio', 0.0):.1f}:1"
            re_edits = row.get("re_edited_files_count", 0)

            cs = row.get("codebase_size", {})
            src_str = f"{cs.get('src_files', 0)} ({cs.get('src_lines', 0)})"
            test_str = f"{cs.get('test_files', 0)} ({cs.get('test_lines', 0)})"

            chash = str(row.get("commit_hash") or "")
            chash_short = f"`{chash[:7]}`" if chash else "-"

            lines.append(
                f"| {date_str} | `{tid}` | {title} | {steps} | {tools_str} | {impl_orient} | {added} | {deleted} | {net_str} | "
                f"{rw} | {re_edits} | {src_str} | {test_str} | {chash_short} |"
            )

        lines.append("")
        content = "\n".join(lines)
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        self.table_path.write_text(content, encoding="utf-8")

        # Automatically update the interactive HTML dashboard as well
        try:
            skill_scripts_dir = Path(__file__).resolve().parent
            if str(skill_scripts_dir) not in sys.path:
                sys.path.insert(0, str(skill_scripts_dir))
            from generate_efficiency_dashboard import generate_dashboard_html

            generate_dashboard_html(
                index_path=self.index_path,
                out_html=self.reports_dir / "task_efficiency_dashboard.html",
            )
        except Exception:
            pass

        return content
