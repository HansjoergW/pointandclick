"""Analyze task execution efficiency and transcript log metrics from archived task zip files."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from tools.task_efficiency.dashboard import generate_dashboard_html
from tools.task_efficiency.db import DEFAULT_DB_PATH, EfficiencyDatabase
from tools.task_efficiency.models import TaskEfficiencyReport
from tools.task_efficiency.parsers import TranscriptAnalyzer
from tools.task_efficiency.renderers import format_report_json, format_report_markdown
from tools.task_efficiency.snapshots import (
    DEFAULT_SNAPSHOTS_DIR,
    export_all_snapshots,
    hydrate_missing_snapshots,
    remove_sqlite_files,
)
from tools.task_efficiency.table import TableManager

__all__ = [
    "DEFAULT_DB_PATH",
    "EfficiencyDatabase",
    "TableManager",
    "TaskEfficiencyReport",
    "TranscriptAnalyzer",
    "find_archive_path",
    "format_report_json",
    "format_report_markdown",
    "generate_dashboard_html",
    "main",
]


def find_archive_path(*, archive_dir: Path, task_id: str) -> Path | None:
    """Locate matching zip archive for a given task ID.

    Args:
        archive_dir: Directory containing archived task files.
        task_id: Task ID (e.g. TASK-119 or 119).

    Returns:
        Path to matching zip file, or None if not found.
    """
    clean_id = task_id.upper().strip()
    num_part = clean_id[5:] if clean_id.startswith("TASK-") or clean_id.startswith("TASK_") else clean_id

    candidates = [f"TASK-{num_part}"]
    if num_part.isdigit():
        candidates.append(f"TASK-{int(num_part):03d}")
        candidates.append(f"TASK-{int(num_part)}")

    for cand in candidates:
        exact = archive_dir / f"{cand}-logs.zip"
        if exact.exists():
            return exact

    for cand in candidates:
        for match in archive_dir.glob(f"*{cand}*logs.zip"):
            return match
        for match in archive_dir.glob(f"*{cand}*.zip"):
            return match

    return None


def _sort_key_by_task_num(*, archive_path: Path) -> int:
    """Extract task number for sorting.

    Args:
        archive_path: Path to archive.

    Returns:
        Integer task number.
    """
    match = re.search(r"TASK-(\d+)", archive_path.name)
    return int(match.group(1)) if match else 0


def get_recent_archives(*, archive_dir: Path, count: int) -> list[Path]:
    """Retrieve the N most recent task zip archives sorted by task number.

    Args:
        archive_dir: Directory containing archives.
        count: Maximum number of recent archives to return.

    Returns:
        List of archive paths.
    """
    all_zips = list(archive_dir.glob("TASK-*-logs.zip"))
    all_zips.sort(key=lambda p: _sort_key_by_task_num(archive_path=p), reverse=True)
    return all_zips[:count]


def parse_args(*, argv: list[str]) -> argparse.Namespace:
    """Parse command-line arguments.

    Args:
        argv: Command-line arguments list.

    Returns:
        Parsed Namespace object.
    """
    parser = argparse.ArgumentParser(
        description="Audit archived conversation logs (transcript.jsonl) for efficiency metrics and friction."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--task", type=str, help="Specific task ID to analyze (e.g. TASK-119)")
    group.add_argument("--recent", type=int, help="Analyze the last N archived tasks (e.g. 5)")
    group.add_argument("--all", action="store_true", help="Analyze all archived tasks")
    group.add_argument(
        "--sync-table",
        action="store_true",
        help="Incrementally sync task_efficiency SQLite database and task_efficiency_table.md",
    )
    group.add_argument(
        "--bootstrap-db",
        action="store_true",
        help="Bootstrap or rebuild SQLite database from task_efficiency_index.json or archive logs",
    )
    group.add_argument(
        "--query-hotspots",
        action="store_true",
        help="Query top inspected file hotspots across all tasks from SQLite database",
    )
    group.add_argument(
        "--query-tools",
        action="store_true",
        help="Query aggregate tool distribution by task type from SQLite database",
    )
    group.add_argument(
        "--dashboard",
        action="store_true",
        help="Generate the visual HTML task efficiency dashboard",
    )
    group.add_argument(
        "--export-snapshots",
        action="store_true",
        help="Export all tasks from SQLite database to per-task JSON snapshots",
    )
    group.add_argument(
        "--rebuild-db",
        action="store_true",
        help="Delete local SQLite database and re-hydrate it from per-task JSON snapshots",
    )

    parser.add_argument(
        "--db-path",
        type=Path,
        default=None,
        help="Optional path to SQLite database (default: build/task_efficiency.db)",
    )
    parser.add_argument(
        "--task-type",
        type=str,
        default=None,
        help="Optional task type filter for --query-tools (e.g. HARNESS_OPTIMIZATION)",
    )

    parser.add_argument(
        "--force",
        action="store_true",
        help="Force recomputation of all tasks when syncing table",
    )
    parser.add_argument(
        "--snapshot-only",
        action="store_true",
        help="Skip global markdown table and HTML dashboard rendering during --sync-table",
    )
    parser.add_argument(
        "--archive-dir",
        type=Path,
        default=Path("docs/engineering/tasks/archive"),
        help="Directory containing task archives (default: docs/engineering/tasks/archive)",
    )
    parser.add_argument("--json", action="store_true", help="Output results as raw JSON")
    parser.add_argument("--output-file", type=Path, default=None, help="Optional output file path")

    return parser.parse_args(argv)


def _resolve_target_archives(*, args: argparse.Namespace, archive_dir: Path) -> list[Path]:
    """Resolve target archives based on CLI arguments.

    Args:
        args: Parsed CLI options.
        archive_dir: Directory holding task archives.

    Returns:
        List of target archive paths.
    """
    if args.task:
        found = find_archive_path(archive_dir=archive_dir, task_id=args.task)
        if not found:
            sys.stderr.write(f"Archive for task '{args.task}' not found in {archive_dir}\n")
            return []
        return [found]
    if args.recent:
        return get_recent_archives(archive_dir=archive_dir, count=args.recent)
    if args.all:
        return get_recent_archives(archive_dir=archive_dir, count=9999)
    return []


def _ensure_db_hydrated(*, db: EfficiencyDatabase, snapshots_dir: Path) -> None:
    """Auto-hydrate an empty local SQLite cache from committed per-task JSON snapshots."""
    if not db.get_task_ids():
        hydrate_missing_snapshots(db=db, snapshots_dir=snapshots_dir)


def _handle_snapshot_actions(*, args: argparse.Namespace, repo_root: Path, db_path: Path) -> int | None:
    """Handle snapshot export and disposable SQLite DB rebuild CLI actions."""
    snapshots_dir = repo_root / DEFAULT_SNAPSHOTS_DIR
    if args.export_snapshots:
        db = EfficiencyDatabase(db_path=db_path)
        count = export_all_snapshots(db=db, snapshots_dir=snapshots_dir)
        print(f"Exported {count} task snapshots to: {snapshots_dir}")
        return 0

    if args.rebuild_db:
        remove_sqlite_files(db_path=db_path)
        db = EfficiencyDatabase(db_path=db_path)
        count = hydrate_missing_snapshots(db=db, snapshots_dir=snapshots_dir, force=True)
        print(f"Rebuilt SQLite cache ({count} tasks) at: {db_path}")
        return 0

    return None


def _handle_query_actions(*, args: argparse.Namespace, db_path: Path, snapshots_dir: Path) -> int | None:
    """Handle analytical query and dashboard generation CLI actions."""
    if args.query_hotspots:
        db = EfficiencyDatabase(db_path=db_path)
        _ensure_db_hydrated(db=db, snapshots_dir=snapshots_dir)
        hotspots = db.query_top_inspected_files(limit=20)
        print("\nTop 20 Inspected File Hotspots Across Tasks:")
        print(f"{'Inspections':<12} {'Tasks':<8} File Path")
        print("-" * 70)
        for fpath, total_insp, tcount in hotspots:
            print(f"{total_insp:<12} {tcount:<8} {fpath}")
        return 0

    if args.query_tools:
        db = EfficiencyDatabase(db_path=db_path)
        _ensure_db_hydrated(db=db, snapshots_dir=snapshots_dir)
        tools = db.query_tool_distribution(task_type=args.task_type)
        header = f"Tool Usage (Task Type: {args.task_type})" if args.task_type else "Tool Usage (All Task Types)"
        print(f"\n{header}:")
        print(f"{'Tool Name':<30} Total Invocations")
        print("-" * 50)
        for tname, tcount in tools.items():
            print(f"{tname:<30} {tcount}")
        return 0

    if args.dashboard:
        db = EfficiencyDatabase(db_path=db_path)
        _ensure_db_hydrated(db=db, snapshots_dir=snapshots_dir)
        default_out = Path("docs/engineering/reports/task_efficiency_dashboard.html")
        out_file = args.output_file if args.output_file else default_out
        generate_dashboard_html(db_path=db_path, out_html=out_file)
        return 0

    return None


def _handle_database_actions(*, args: argparse.Namespace) -> int | None:
    """Handle database synchronization, bootstrapping, and analytical queries.

    Args:
        args: Parsed CLI options.

    Returns:
        Exit code if an action was handled, or None to proceed.
    """
    repo_root = Path.cwd()
    db_path = args.db_path if args.db_path else (repo_root / DEFAULT_DB_PATH)
    snapshots_dir = repo_root / DEFAULT_SNAPSHOTS_DIR

    snapshot_result = _handle_snapshot_actions(args=args, repo_root=repo_root, db_path=db_path)
    if snapshot_result is not None:
        return snapshot_result

    if args.sync_table:
        mgr = TableManager(repo_root=repo_root, db_path=db_path, snapshots_dir=snapshots_dir)
        render_reports = not args.snapshot_only
        count = mgr.sync_all(force=args.force, render_reports=render_reports)
        if render_reports:
            print(f"Synced {count} tasks into database and table: {mgr.table_path}")
        else:
            print(f"Synced {count} tasks into database and snapshots: {mgr.snapshots_dir}")
        return 0

    if args.bootstrap_db:
        db = EfficiencyDatabase(db_path=db_path)
        count = hydrate_missing_snapshots(db=db, snapshots_dir=snapshots_dir, force=True)
        if count > 0:
            print(f"Bootstrapped {count} tasks from snapshots ({snapshots_dir}) into {db_path}")
            return 0
        json_index = repo_root / "docs" / "engineering" / "reports" / "task_efficiency_index.json"
        if json_index.exists():
            count = db.bootstrap_from_json(json_path=json_index)
            print(f"Bootstrapped {count} tasks from {json_index} into {db_path}")
        else:
            mgr = TableManager(repo_root=repo_root, db_path=db_path, snapshots_dir=snapshots_dir)
            count = mgr.sync_all(force=True)
            print(f"Rebuilt {count} tasks from archive logs into {db_path}")
        return 0

    return _handle_query_actions(args=args, db_path=db_path, snapshots_dir=snapshots_dir)


def main(*, argv: list[str] | None = None) -> int:
    """Main execution entry point.

    Args:
        argv: Optional list of CLI arguments (defaults to sys.argv[1:]).

    Returns:
        Process exit code (0 for success).
    """
    args = parse_args(argv=sys.argv[1:] if argv is None else argv)
    archive_dir: Path = args.archive_dir

    if not archive_dir.exists():
        sys.stderr.write(f"Archive directory not found: {archive_dir}\n")
        return 1

    db_action_result = _handle_database_actions(args=args)
    if db_action_result is not None:
        return db_action_result

    targets = _resolve_target_archives(args=args, archive_dir=archive_dir)
    if not targets:
        sys.stderr.write("No matching task archives found to analyze.\n")
        return 1

    reports: list[TaskEfficiencyReport] = []
    for archive_path in targets:
        analyzer = TranscriptAnalyzer(archive_path=archive_path)
        rep = analyzer.analyze()
        if rep:
            reports.append(rep)

    if not reports:
        sys.stderr.write("No valid transcripts could be extracted from targets.\n")
        return 1

    output_str = format_report_json(reports=reports) if args.json else format_report_markdown(reports=reports)

    if args.output_file:
        args.output_file.parent.mkdir(parents=True, exist_ok=True)
        args.output_file.write_text(output_str, encoding="utf-8", newline="\n")
        print(f"Report saved to: {args.output_file}")
    else:
        print(output_str)

    return 0


if __name__ == "__main__":
    sys.exit(main())
