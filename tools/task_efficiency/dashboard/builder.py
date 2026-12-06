"""Dashboard builder that fetches metrics from EfficiencyDatabase and orchestrates HTML generation."""

from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any

from tools.ase_compliance.governance.spec.drift import audit_spec_drift, scan_specification_items
from tools.ase_compliance.governance.spec.e2e_coverage import SpecCoverageSummary, compute_e2e_coverage
from tools.ase_compliance.governance.spec.parser import ALLOWED_DOMAINS, SPECS_ROOT
from tools.runqa.history import load_qa_run_records
from tools.task_efficiency.dashboard.project_stats import collect_project_stats
from tools.task_efficiency.dashboard.templates import render_dashboard_html
from tools.task_efficiency.db import DEFAULT_DB_PATH, EfficiencyDatabase

USECASES_ROOT = Path("docs/product/usecases")
E2E_TESTS_ROOT = Path("tests/functional/e2e")


def classify_task_category(*, task_type: str | None = None) -> str:
    """Classify task into 'harness' or 'framework' strictly based on standardized task_type."""
    if task_type == "HARNESS_OPTIMIZATION":
        return "harness"
    return "framework"


def _collect_e2e_summaries(
    *,
    specs_root: Path,
    usecases_root: Path,
    e2e_tests_root: Path,
) -> dict[tuple[str, str], SpecCoverageSummary]:
    """Collect Spec-to-E2E coverage summaries for all contexts that define an e2e_coverage.yaml manifest."""
    summaries: dict[tuple[str, str], SpecCoverageSummary] = {}
    if not usecases_root.exists():
        return summaries
    for domain in ALLOWED_DOMAINS:
        manifest_path = usecases_root / domain / "e2e_coverage.yaml"
        if not manifest_path.is_file():
            continue
        report = compute_e2e_coverage(
            specs_dir=specs_root,
            usecases_dir=usecases_root,
            e2e_tests_dir=e2e_tests_root,
            context=domain,
        )
        for summary in report.summary_by_spec:
            summaries[domain, summary.spec_doc] = summary
    return summaries


def _compute_spec_stats(
    *,
    specs_root: Path = SPECS_ROOT,
    usecases_root: Path = USECASES_ROOT,
    e2e_tests_root: Path = E2E_TESTS_ROOT,
) -> dict[str, Any]:
    """Compute specification document, feature, constraint, and E2E coverage statistics."""
    spec_files = (
        sorted(
            p
            for domain in ALLOWED_DOMAINS
            if (specs_root / domain).exists()
            for p in (specs_root / domain).glob("*.md")
            if p.name != "README.md"
        )
        if specs_root.exists()
        else []
    )
    draft_statuses = {"DRAFT", "PLANNED", "DEFINED"}

    features = {"total": 0, "draft_planned": 0, "implemented": 0, "tested": 0, "e2e_covered": 0, "e2e_implicit": 0}
    constraints = {"total": 0, "draft_planned": 0, "implemented": 0, "tested": 0, "e2e_covered": 0, "e2e_implicit": 0}
    documents: list[dict[str, Any]] = []

    e2e_summaries = _collect_e2e_summaries(
        specs_root=specs_root,
        usecases_root=usecases_root,
        e2e_tests_root=e2e_tests_root,
    )

    drift_by_doc: dict[tuple[Path, str], set[str]] = {}
    if specs_root.exists():
        spec_items = scan_specification_items(specs_dir=specs_root)
        for rec in audit_spec_drift(spec_items=spec_items):
            key = (Path(rec.spec_path).resolve(), rec.kind)
            drift_by_doc.setdefault(key, set()).add(rec.item_id)

    feature_block_re = re.compile(r"^###\s+(F-[A-Z0-9-]+)\b", re.MULTILINE)
    status_re = re.compile(r"-\s+\*\*Status:\*\*\s*`?([A-Z_]+)`?", re.IGNORECASE)
    tested_re = re.compile(r"-\s+\*\*Tested:\*\*\s*`?(true|false)`?", re.IGNORECASE)
    hash_pending_re = re.compile(r"-\s+\*\*Hash:\*\*\s*`?pending`?", re.IGNORECASE)
    constraint_row_re = re.compile(
        r"^\|\s*`?((?:F-[A-Z0-9-]+-)?C-\d+)`?\s*\|[^|]*\|\s*`?([A-Z_]+)`?\s*\|\s*`?(true|false)`?\s*\|(.*)$",
        re.MULTILINE | re.IGNORECASE,
    )

    for spec_path in spec_files:
        content = spec_path.read_text(encoding="utf-8")
        f_drift_ids = set(drift_by_doc.get((spec_path.resolve(), "feature"), set()))
        c_drift_ids = set(drift_by_doc.get((spec_path.resolve(), "constraint"), set()))
        doc_f = {"total": 0, "drift": 0, "draft_defined": 0, "implemented_untested": 0, "implemented_tested": 0}
        doc_c = {"total": 0, "drift": 0, "draft_defined": 0, "implemented_untested": 0, "implemented_tested": 0}

        matches = list(feature_block_re.finditer(content))
        for idx, match in enumerate(matches):
            end = matches[idx + 1].start() if idx + 1 < len(matches) else len(content)
            block = content[match.start() : end]
            feature_id = match.group(1)
            if hash_pending_re.search(block):
                f_drift_ids.add(feature_id)
            features["total"] += 1
            doc_f["total"] += 1
            st_m = status_re.search(block)
            status = st_m.group(1).upper() if st_m else "DRAFT"
            ts_m = tested_re.search(block)
            is_tested = bool(ts_m and ts_m.group(1).lower() == "true")
            if is_tested:
                features["tested"] += 1
            if status in draft_statuses:
                features["draft_planned"] += 1
                doc_f["draft_defined"] += 1
            elif status == "IMPLEMENTED":
                features["implemented"] += 1
                if is_tested:
                    doc_f["implemented_tested"] += 1
                else:
                    doc_f["implemented_untested"] += 1

        for c_m in constraint_row_re.finditer(content):
            constraint_id = c_m.group(1)
            if "pending" in c_m.group(4).lower():
                c_drift_ids.add(constraint_id)
            constraints["total"] += 1
            doc_c["total"] += 1
            status = c_m.group(2).upper()
            is_tested = c_m.group(3).lower() == "true"
            if is_tested:
                constraints["tested"] += 1
            if status in draft_statuses:
                constraints["draft_planned"] += 1
                doc_c["draft_defined"] += 1
            elif status == "IMPLEMENTED":
                constraints["implemented"] += 1
                if is_tested:
                    doc_c["implemented_tested"] += 1
                else:
                    doc_c["implemented_untested"] += 1

        doc_f["drift"] = len(f_drift_ids)
        doc_c["drift"] = len(c_drift_ids)

        summary = e2e_summaries.get((spec_path.parent.name, spec_path.stem))
        e2e_f: dict[str, int] | None = None
        e2e_c: dict[str, int] | None = None
        if summary is not None:
            features["e2e_covered"] += summary.covered_features
            features["e2e_implicit"] += summary.implicit_features
            constraints["e2e_covered"] += summary.covered_constraints
            constraints["e2e_implicit"] += summary.implicit_constraints
            e2e_f = {
                "total": summary.total_features,
                "covered": summary.covered_features,
                "implicit": summary.implicit_features,
                "skipped": summary.skipped_features,
                "partial_uncovered": summary.partial_features + summary.uncovered_features,
            }
            e2e_c = {
                "total": summary.total_constraints,
                "covered": summary.covered_constraints,
                "implicit": summary.implicit_constraints,
                "skipped": summary.skipped_constraints,
                "partial_uncovered": summary.uncovered_constraints,
            }

        documents.append(
            {
                "name": spec_path.name,
                "domain": spec_path.parent.name.upper(),
                "features": doc_f,
                "constraints": doc_c,
                "e2e_features": e2e_f,
                "e2e_constraints": e2e_c,
            }
        )

    return {
        "spec_docs": len(spec_files),
        "features": features,
        "constraints": constraints,
        "documents": documents,
    }


def generate_dashboard_html(
    *,
    db_path: Path = DEFAULT_DB_PATH,
    index_path: Path = Path("docs/engineering/reports/task_efficiency_index.json"),
    out_html: Path = Path("docs/engineering/reports/task_efficiency_dashboard.html"),
) -> None:
    """Generate standalone interactive dashboard HTML directly from EfficiencyDatabase or JSON index."""
    tasks_records: list[dict[str, Any]] = []

    if db_path.exists():
        db = EfficiencyDatabase(db_path=db_path)
        tasks_records = db.get_dashboard_dataset()
    elif index_path.exists():
        index_data: dict[str, dict[str, Any]] = json.loads(index_path.read_text(encoding="utf-8"))

        def _sort_key(item: tuple[str, dict[str, Any]]) -> str:
            ts = str(item[1].get("commit_timestamp") or "")
            return ts if ts else f"9999-{item[0]}"

        sorted_items = sorted(index_data.items(), key=_sort_key)
        for tid, row in sorted_items:
            raw_ts = str(row.get("commit_timestamp") or "")
            date_str = raw_ts[:10] if len(raw_ts) >= 10 else "-"
            title = str(row.get("task_title") or tid)
            cs = row.get("codebase_size") or {}
            task_type = str(row.get("task_type") or "REFACTORING")
            category = classify_task_category(task_type=task_type)
            lines_add = row.get("lines_added", 0)
            lines_del = row.get("lines_deleted", 0)
            total_churn = lines_add + lines_del

            tasks_records.append(
                {
                    "task_id": tid,
                    "label": f"{tid} ({date_str})",
                    "title": title,
                    "date": date_str,
                    "task_type": task_type,
                    "category": category,
                    "total_churn": total_churn,
                    "src_lines": cs.get("src_lines", 0),
                    "test_lines": cs.get("test_lines", 0),
                    "src_avg_loc": round(cs.get("src_avg_lines_per_module", 0.0), 1),
                    "test_avg_loc": round(cs.get("test_avg_lines_per_module", 0.0), 1),
                    "total_tools": row.get("total_tool_calls", 0),
                    "prep_tools": row.get("prep_tool_calls", 0),
                    "impl_tools": row.get("impl_tool_calls", 0),
                    "total_steps": row.get("total_steps", 0),
                    "lines_added": lines_add,
                    "lines_deleted": lines_del,
                    "net_lines": row.get("net_lines_changed", 0),
                    "read_write_ratio": round(row.get("read_to_write_ratio", 0.0), 1),
                    "re_edits": row.get("re_edited_files_count", 0),
                    "failed_cmds": row.get("failed_commands_count", 0),
                    "failed_edits": row.get("failed_edits_count", 0),
                    "ast_to_view_ratio": round(float(row.get("ast_to_view_ratio", 0.0)), 2),
                    "orientation_calls": row.get("orientation_tool_calls_before_first_edit", 0),
                    "prep_orient": row.get("prep_orientation_calls", 0),
                    "impl_orient": row.get(
                        "impl_orientation_calls", row.get("orientation_tool_calls_before_first_edit", 0)
                    ),
                    "has_separate_prep_log": bool(row.get("has_separate_prep_log", False)),
                    "commit_hash": str(row.get("commit_hash") or "-")[:7],
                    "docs_lines": cs.get("docs_lines"),
                    "tools_lines": cs.get("tools_lines"),
                    "prep_active_duration_s": row.get("prep_active_duration_s"),
                    "impl_active_duration_s": row.get("impl_active_duration_s"),
                    "prep_input_tokens": row.get("prep_input_tokens"),
                    "prep_output_tokens": row.get("prep_output_tokens"),
                    "prep_cache_read_tokens": row.get("prep_cache_read_tokens"),
                    "impl_input_tokens": row.get("impl_input_tokens"),
                    "impl_output_tokens": row.get("impl_output_tokens"),
                    "impl_cache_read_tokens": row.get("impl_cache_read_tokens"),
                    "impl_tokens_per_100_churn": row.get("impl_tokens_per_100_churn"),
                    "total_tokens_per_100_churn": row.get("total_tokens_per_100_churn"),
                    "shared_session_overlap_steps": int(row.get("shared_session_overlap_steps") or 0),
                }
            )
    else:
        raise FileNotFoundError(f"Neither SQLite database ({db_path}) nor index ({index_path}) found.")

    milestones = [
        {"id": "TASK-082", "name": "Guidelines & Clean Arch", "color": "#10b981"},
        {"id": "TASK-095", "name": "AST Refactoring Tooling", "color": "#f59e0b"},
        {"id": "TASK-120", "name": "Codebase Index", "color": "#8b5cf6"},
        {"id": "TASK-123", "name": "inspect-ast CLI", "color": "#06b6d4"},
        {"id": "TASK-140", "name": "Token-Optimized QA Runner", "color": "#38bdf8"},
    ]

    json_payload = json.dumps(
        {
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "tasks": tasks_records,
            "milestones": milestones,
            "spec_stats": _compute_spec_stats(),
            "project_stats": collect_project_stats(),
            "qa_runs": load_qa_run_records(),
        }
    ).replace("</", "<\\/")

    html_content = render_dashboard_html(json_payload=json_payload)
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(html_content, encoding="utf-8", newline="\n")
