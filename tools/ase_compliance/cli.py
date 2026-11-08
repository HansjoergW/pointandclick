"""CLI entrypoint for ase-compliance static analysis tool."""

import argparse
import sys
import time
from collections.abc import Sequence
from pathlib import Path

from tools.ase_compliance.core.config import ComplianceConfig
from tools.ase_compliance.core.engine import ComplianceEngine
from tools.ase_compliance.core.registry import RuleRegistry
from tools.ase_compliance.core.reporter import DiagnosticReporter
from tools.ase_compliance.core.rule import Severity


def create_parser() -> argparse.ArgumentParser:
    """Create command-line argument parser for ase-compliance."""
    parser = argparse.ArgumentParser(
        prog="ase-compliance",
        description="Lightweight, token-optimized static analysis engine for ASE workflows.",
    )
    subparsers = parser.add_subparsers(dest="command", help="Sub-commands")

    # Command: check
    check_parser = subparsers.add_parser("check", help="Run compliance checks against target paths.")
    check_parser.add_argument(
        "targets",
        nargs="*",
        type=Path,
        help="Target files or directories to inspect (default: workspace root).",
    )
    check_parser.add_argument(
        "--category",
        "-c",
        dest="categories",
        type=str,
        help="Comma-separated category filter (e.g. 'code,architecture').",
    )
    check_parser.add_argument(
        "--rule",
        "-r",
        dest="rule",
        type=str,
        help="Single rule ID to run (e.g. 'CDE-PYT-018').",
    )
    check_parser.add_argument(
        "--rules",
        dest="rules",
        type=str,
        help="Comma-separated rule IDs to run.",
    )
    check_parser.add_argument(
        "--format",
        "-f",
        choices=["text", "json"],
        default="text",
        help="Output format: 'text' (compiler diagnostics) or 'json'.",
    )
    check_parser.add_argument(
        "--workspace-root",
        type=Path,
        default=Path(),
        help="Workspace root path (default: current directory).",
    )

    # Command: list-rules
    list_parser = subparsers.add_parser("list-rules", help="List all registered compliance rules.")
    list_parser.add_argument(
        "--category",
        "-c",
        dest="category",
        type=str,
        help="Filter by category.",
    )
    list_parser.add_argument(
        "--workspace-root",
        type=Path,
        default=Path(),
        help="Workspace root path.",
    )

    # Command: docs
    docs_parser = subparsers.add_parser("docs", help="Render Markdown guideline documentation.")
    docs_parser.add_argument(
        "--category",
        "-c",
        dest="category",
        type=str,
        help="Filter by category.",
    )
    docs_parser.add_argument(
        "--workspace-root",
        type=Path,
        default=Path(),
        help="Workspace root path.",
    )

    return parser


def run_cli(*, args: Sequence[str] | None = None) -> int:
    """Execute the CLI application, returning status exit code."""
    parser = create_parser()
    parsed_args = parser.parse_args(args)

    if not parsed_args.command:
        parser.print_help()
        return 0

    workspace_root = parsed_args.workspace_root.resolve()
    config = ComplianceConfig.load_from_workspace(workspace_root=workspace_root)
    registry = RuleRegistry(config=config)

    builtin_dir = (Path(__file__).parent / "builtin_rules").resolve()
    registry.discover_all(builtin_dir=builtin_dir)

    if parsed_args.command == "list-rules":
        category_filter = [parsed_args.category] if getattr(parsed_args, "category", None) else None
        active_rules = registry.filter_rules(categories=category_filter)
        print(f"Registered Compliance Rules ({len(active_rules)} found):")
        for r in sorted(active_rules, key=lambda r: r.metadata.id):
            print(f"  - [{r.metadata.id}] ({r.metadata.category}) {r.metadata.title}")
        return 0

    if parsed_args.command == "docs":
        category_filter = [parsed_args.category] if getattr(parsed_args, "category", None) else None
        active_rules = registry.filter_rules(categories=category_filter)
        doc_md = DiagnosticReporter.render_markdown_documentation(rules=active_rules)
        print(doc_md)
        return 0

    if parsed_args.command == "check":
        categories = parsed_args.categories.split(",") if parsed_args.categories else None
        rule_ids: list[str] | None = None
        if parsed_args.rule:
            rule_ids = [parsed_args.rule.strip()]
        elif parsed_args.rules:
            rule_ids = [r.strip() for r in parsed_args.rules.split(",")]

        active_rules = registry.filter_rules(categories=categories, rule_ids=rule_ids)
        targets = [t.resolve() for t in parsed_args.targets] if parsed_args.targets else [workspace_root]
        is_single_file = len(targets) == 1 and targets[0].is_file()

        start_time = time.perf_counter()
        engine = ComplianceEngine(
            workspace_root=workspace_root,
            registry=registry,
            config=config,
        )
        violations = engine.run_checks(
            targets=targets,
            rules=active_rules,
            is_single_file_target=is_single_file,
        )
        elapsed = time.perf_counter() - start_time

        output_format = parsed_args.format or config.format
        if output_format == "json":
            print(DiagnosticReporter.format_json(violations=violations))
        else:
            if violations:
                print(DiagnosticReporter.format_text(violations=violations))
                error_count = sum(1 for v in violations if v.severity == Severity.ERROR)
                warning_count = sum(1 for v in violations if v.severity == Severity.WARNING)
                msg = f"\n[FAIL] {len(violations)} violations ({error_count} errors, {warning_count} warnings)"
                print(f"{msg} in {elapsed:.3f}s.")
            else:
                print(f"[PASS] 0 violations found ({len(active_rules)} rules) in {elapsed:.3f}s.")

        has_blocking_errors = any(v.severity == Severity.ERROR for v in violations)
        return 1 if has_blocking_errors else 0

    return 0


def main() -> None:
    """Standard console main entrypoint."""
    sys.exit(run_cli(args=sys.argv[1:]))


if __name__ == "__main__":
    main()
