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
from tools.ase_compliance.core.rule import LifecycleStage, Severity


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
    stage_choices = [s.value for s in LifecycleStage]
    check_parser.add_argument(
        "--stage",
        "-s",
        dest="stage",
        choices=stage_choices,
        default=LifecycleStage.QA.value,
        help="Development lifecycle stage to execute (default: 'qa').",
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
        "--stage",
        "-s",
        dest="stage",
        choices=stage_choices,
        default=None,
        help="Filter by lifecycle stage.",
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
        "--output-dir",
        dest="output_dir",
        type=Path,
        help="Output directory to save generated markdown documentation.",
    )
    docs_parser.add_argument(
        "--split-categories",
        action="store_true",
        dest="split_categories",
        help="Save separate markdown files per category (e.g. code.md, architecture.md).",
    )
    docs_parser.add_argument(
        "--workspace-root",
        type=Path,
        default=Path(),
        help="Workspace root path.",
    )

    e2e_parser = subparsers.add_parser(
        "e2e-coverage",
        help="Report Spec-to-E2E Use Case coverage and verify e2e_coverage.yaml hashes.",
    )
    e2e_parser.add_argument(
        "--context",
        type=str,
        default="dsn",
        help="Specification/UseCase context folder (default: dsn).",
    )
    e2e_parser.add_argument(
        "--format",
        choices=["text", "json"],
        default="text",
        dest="output_format",
        help="Output format (default: text).",
    )
    e2e_parser.add_argument(
        "--only-uncovered",
        action="store_true",
        dest="only_uncovered",
        help="Include detailed list of uncovered and partial Spec items.",
    )
    e2e_parser.add_argument(
        "--workspace-root",
        type=Path,
        default=Path(),
        help="Workspace root path.",
    )

    sync_hashes_parser = subparsers.add_parser(
        "sync-spec-hashes",
        help="Recompute and update stale or placeholder 5-char feature/constraint hashes in spec files.",
    )
    sync_hashes_parser.add_argument(
        "paths",
        nargs="*",
        type=Path,
        default=[],
        help="Target spec files or directories (defaults to docs/product/specs/).",
    )
    sync_hashes_parser.add_argument(
        "--dry-run",
        action="store_true",
        dest="dry_run",
        help="Show hash updates without modifying files on disk.",
    )
    sync_hashes_parser.add_argument(
        "--workspace-root",
        type=Path,
        default=Path(),
        help="Workspace root path.",
    )

    return parser


def _handle_list_rules(
    *,
    registry: RuleRegistry,
    category: str | None,
    stage: LifecycleStage | None,
    workspace_root: Path,
) -> int:
    """Print registered rules with their built-in or custom file origin."""
    category_filter = [category] if category else None
    active_rules = registry.filter_rules(categories=category_filter, stage=stage)
    stage_label = f" for stage '{stage.value}'" if stage else ""
    print(f"Registered Compliance Rules ({len(active_rules)} found{stage_label}):")
    for r in sorted(active_rules, key=lambda r: r.metadata.id):
        info = registry.rule_info.get(r.metadata.id)
        if info and info.is_builtin:
            origin_str = "[built-in]"
        elif info and info.source_file:
            try:
                rel_source = info.source_file.relative_to(workspace_root)
            except ValueError:
                rel_source = info.source_file
            origin_str = f"[{rel_source}]"
        else:
            origin_str = "[custom]"

        stages_str = ",".join(s.value for s in r.effective_stages)
        print(f"  - [{r.metadata.id}] ({r.metadata.category} | stages: {stages_str}) {r.metadata.title} {origin_str}")
    return 0


def _handle_docs(
    *,
    registry: RuleRegistry,
    category: str | None,
    output_dir: Path | None,
    split_categories: bool,
) -> int:
    """Render and print/write markdown documentation for rules."""
    category_filter = [category] if category else None
    active_rules = registry.filter_rules(categories=category_filter)

    if output_dir:
        output_dir.mkdir(parents=True, exist_ok=True)
        if split_categories:
            rendered_files = DiagnosticReporter.render_category_guidelines(rules=active_rules)
            for filename, content in rendered_files.items():
                file_path = output_dir / filename
                file_path.write_text(content, encoding="utf-8", newline="\n")
                print(f"Generated category documentation: {file_path}")
            return 0
        else:
            file_path = output_dir / "rules_catalog.md"
            md_content = DiagnosticReporter.render_markdown_documentation(rules=active_rules)
            file_path.write_text(md_content + "\n", encoding="utf-8", newline="\n")
            print(f"Generated unified documentation: {file_path}")
            return 0

    doc_md = DiagnosticReporter.render_markdown_documentation(rules=active_rules)
    print(doc_md)
    return 0


def _handle_check(
    *,
    args: argparse.Namespace,
    workspace_root: Path,
    registry: RuleRegistry,
    config: ComplianceConfig,
) -> int:
    """Run check command against target files and format results."""
    categories = args.categories.split(",") if args.categories else None
    rule_ids: list[str] | None = None
    if args.rule:
        rule_ids = [args.rule.strip()]
    elif args.rules:
        rule_ids = [r.strip() for r in args.rules.split(",")]

    stage = LifecycleStage(getattr(args, "stage", LifecycleStage.QA.value))
    active_rules = registry.filter_rules(categories=categories, rule_ids=rule_ids, stage=stage)
    targets = [t.resolve() for t in args.targets] if args.targets else [workspace_root]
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
        stage=stage,
    )
    elapsed = time.perf_counter() - start_time

    output_format = args.format or config.format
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

    return 1 if any(v.severity == Severity.ERROR for v in violations) else 0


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
        raw_stage = getattr(parsed_args, "stage", None)
        stage_filter = LifecycleStage(raw_stage) if raw_stage else None
        return _handle_list_rules(
            registry=registry,
            category=getattr(parsed_args, "category", None),
            stage=stage_filter,
            workspace_root=workspace_root,
        )

    if parsed_args.command == "docs":
        return _handle_docs(
            registry=registry,
            category=getattr(parsed_args, "category", None),
            output_dir=getattr(parsed_args, "output_dir", None),
            split_categories=getattr(parsed_args, "split_categories", False),
        )

    if parsed_args.command == "check":
        return _handle_check(
            args=parsed_args,
            workspace_root=workspace_root,
            registry=registry,
            config=config,
        )

    if parsed_args.command == "e2e-coverage":
        from tools.ase_compliance.governance.spec.e2e_coverage import (
            compute_e2e_coverage,
            format_coverage_report,
        )

        report = compute_e2e_coverage(
            specs_dir=workspace_root / "docs" / "product" / "specs",
            usecases_dir=workspace_root / "docs" / "product" / "usecases",
            e2e_tests_dir=workspace_root / "tests" / "functional" / "e2e",
            context=parsed_args.context,
        )
        print(
            format_coverage_report(
                report=report,
                fmt=parsed_args.output_format,
                only_uncovered=parsed_args.only_uncovered,
            )
        )
        return 1 if report.issues else 0

    if parsed_args.command == "sync-spec-hashes":
        from tools.ase_compliance.governance.spec.hasher import sync_spec_hashes

        try:
            updates = sync_spec_hashes(
                targets=parsed_args.paths,
                workspace_root=workspace_root,
                dry_run=parsed_args.dry_run,
            )
        except FileNotFoundError as exc:
            print(str(exc), file=sys.stderr)
            return 1

        if not updates:
            print("All specification hashes are already up to date.")
            return 0

        prefix = "[DRY-RUN] " if parsed_args.dry_run else ""
        for item in updates:
            print(f"{prefix}{item.file_path}: {item.spec_id} ({item.old_hash} -> {item.new_hash})")
        touched_files = len({item.file_path for item in updates})
        action = "Would sync" if parsed_args.dry_run else "Synced"
        print(f"{action} {len(updates)} hash(es) across {touched_files} file(s).")
        return 0

    return 0


def main() -> None:
    """Standard console main entrypoint."""
    sys.exit(run_cli(args=sys.argv[1:]))


if __name__ == "__main__":
    main()
