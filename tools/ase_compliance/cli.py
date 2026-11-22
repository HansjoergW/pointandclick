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
            # Group rules by category
            categories_map: dict[str, list] = {}
            for r in active_rules:
                cat = r.metadata.category
                categories_map.setdefault(cat, []).append(r)

            for cat, rules in sorted(categories_map.items()):
                file_path = output_dir / f"{cat}.md"
                frontmatter = f"---\nid: GDL-{cat.upper()}\ntitle: {cat.capitalize()} Guidelines\ntype: guideline\nstatus: active\ndescription: Automatically generated compliance guidelines for category {cat}.\ntags: [guidelines, compliance, {cat}]\n---\n\n"
                md_content = DiagnosticReporter.render_markdown_documentation(rules=rules)
                file_path.write_text(frontmatter + md_content + "\n", encoding="utf-8")
                print(f"Generated category documentation: {file_path}")
            return 0
        else:
            file_path = output_dir / "rules_catalog.md"
            md_content = DiagnosticReporter.render_markdown_documentation(rules=active_rules)
            file_path.write_text(md_content + "\n", encoding="utf-8")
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

    return 0


def main() -> None:
    """Standard console main entrypoint."""
    sys.exit(run_cli(args=sys.argv[1:]))


if __name__ == "__main__":
    main()
