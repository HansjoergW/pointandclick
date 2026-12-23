"""Spec-to-E2E coverage engine validating e2e_coverage.yaml SSOT against specs and E2E tests."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from tools.ase_compliance.governance.spec.drift import SpecItem, scan_specification_items
from tools.ase_compliance.governance.spec.parser import parse_frontmatter

USECASE_MARKER_PATTERN = re.compile(r'@pytest\.mark\.usecase\(\s*["\']([^"\']+)["\']\s*\)')
VALID_MANIFEST_BUCKETS = frozenset({"covered", "implicit", "skipped"})


@dataclass(frozen=True, kw_only=True)
class UseCaseRecord:
    """Parsed metadata for a single Use Case markdown document."""

    uc_id: str
    context: str
    status: str
    path: Path
    test_file: str
    test_marker: str


@dataclass(frozen=True, kw_only=True)
class CoverageManifestEntry:
    """Single Spec-to-E2E mapping entry from e2e_coverage.yaml."""

    spec_id: str
    kind: str  # "covered", "implicit", or "skipped"
    spec_hash: str
    by_ucs: tuple[str, ...]
    reason: str


@dataclass(frozen=True, kw_only=True)
class CoverageItemStatus:
    """Computed E2E coverage status for a single Spec Feature or Constraint."""

    spec_id: str
    spec_doc: str
    item_type: str  # "feature" or "constraint"
    status: str  # "COVERED", "PARTIAL", "IMPLICIT", "SKIPPED", "UNCOVERED"
    covered_by: tuple[str, ...]
    reason: str


@dataclass(frozen=True, kw_only=True)
class IntegrityIssue:
    """Hard integrity error detected during E2E coverage validation."""

    code: str
    path: Path
    message: str


@dataclass(frozen=True, kw_only=True)
class SpecCoverageSummary:
    """Aggregated Feature and Constraint E2E coverage counts for one spec document."""

    spec_doc: str
    total_features: int
    covered_features: int
    partial_features: int
    implicit_features: int
    skipped_features: int
    uncovered_features: int
    total_constraints: int
    covered_constraints: int
    implicit_constraints: int
    skipped_constraints: int
    uncovered_constraints: int


@dataclass(frozen=True, kw_only=True)
class E2ECoverageReport:
    """Complete E2E coverage and integrity report for a specification context."""

    context: str
    items: tuple[CoverageItemStatus, ...]
    issues: tuple[IntegrityIssue, ...]
    summary_by_spec: tuple[SpecCoverageSummary, ...]


def scan_usecases(*, usecases_dir: Path, context: str | None = None) -> list[UseCaseRecord]:
    """Scan Use Case markdown documents under docs/product/usecases/<context>/."""
    if not usecases_dir.is_dir():
        return []

    search_dirs: list[tuple[str, Path]] = []
    if context is not None:
        ctx_dir = usecases_dir / context
        if ctx_dir.is_dir():
            search_dirs.append((context, ctx_dir))
    else:
        for child in sorted(usecases_dir.iterdir()):
            if child.is_dir():
                search_dirs.append((child.name, child))

    records: list[UseCaseRecord] = []
    for ctx_name, ctx_dir in search_dirs:
        for md_file in sorted(ctx_dir.glob("UC-*.md")):
            content = md_file.read_text(encoding="utf-8")
            meta, _ = parse_frontmatter(content=content)
            uc_id = str(meta.get("id", "")).strip()
            if not uc_id:
                continue
            status = str(meta.get("status", "draft")).strip().lower()
            trace = meta.get("traceability")
            test_file = ""
            test_marker = uc_id
            if isinstance(trace, dict):
                test_file = str(trace.get("test_file", "")).strip()
                raw_marker = str(trace.get("test_marker", "")).strip()
                if raw_marker:
                    test_marker = raw_marker
            records.append(
                UseCaseRecord(
                    uc_id=uc_id,
                    context=ctx_name,
                    status=status,
                    path=md_file,
                    test_file=test_file,
                    test_marker=test_marker,
                )
            )
    return records


def _parse_by_ucs(*, bucket: str, raw_by: Any) -> tuple[str, ...] | None:
    """Parse and validate the 'by' field for covered or implicit entries."""
    if bucket == "covered":
        if not isinstance(raw_by, list) or not raw_by:
            return None
        parsed = tuple(str(x).strip() for x in raw_by if isinstance(x, str) and x.strip())
        return parsed if len(parsed) == len(raw_by) else None
    if bucket == "implicit":
        if isinstance(raw_by, str) and raw_by.strip():
            return (raw_by.strip(),)
        if isinstance(raw_by, list) and raw_by:
            parsed = tuple(str(x).strip() for x in raw_by if isinstance(x, str) and x.strip())
            return parsed if len(parsed) == len(raw_by) else None
        return None
    return ()


def _parse_manifest_bucket_entries(
    *,
    top_key: str,
    bucket_val: dict[object, object],
    manifest_path: Path,
    entries: dict[str, CoverageManifestEntry],
    issues: list[IntegrityIssue],
) -> None:
    """Parse and validate entries within a single e2e_coverage.yaml bucket."""
    for spec_id, meta in bucket_val.items():
        spec_id_str = str(spec_id).strip()
        if spec_id_str in entries:
            issues.append(
                IntegrityIssue(
                    code="CONFLICTING_COVERAGE_ENTRY",
                    path=manifest_path,
                    message=(f"Spec ID '{spec_id_str}' appears in both '{entries[spec_id_str].kind}' and '{top_key}'."),
                )
            )
            continue
        if not isinstance(meta, dict):
            issues.append(
                IntegrityIssue(
                    code="INVALID_COVERAGE_SCHEMA",
                    path=manifest_path,
                    message=f"Entry '{spec_id_str}' in '{top_key}' must be a mapping.",
                )
            )
            continue

        raw_hash = meta.get("hash")
        spec_hash = str(raw_hash).strip() if isinstance(raw_hash, str) else ""
        if not spec_hash:
            issues.append(
                IntegrityIssue(
                    code="INVALID_COVERAGE_SCHEMA",
                    path=manifest_path,
                    message=f"Entry '{spec_id_str}' in '{top_key}' is missing a non-empty 'hash'.",
                )
            )
            continue

        by_ucs = _parse_by_ucs(bucket=top_key, raw_by=meta.get("by"))
        if by_ucs is None:
            issues.append(
                IntegrityIssue(
                    code="INVALID_COVERAGE_SCHEMA",
                    path=manifest_path,
                    message=f"Entry '{spec_id_str}' in '{top_key}' requires a valid non-empty 'by' UC reference.",
                )
            )
            continue

        raw_reason = meta.get("reason")
        reason = str(raw_reason).strip() if isinstance(raw_reason, str) else ""
        if top_key in ("implicit", "skipped") and not reason:
            issues.append(
                IntegrityIssue(
                    code="INVALID_COVERAGE_SCHEMA",
                    path=manifest_path,
                    message=f"Entry '{spec_id_str}' in '{top_key}' requires a non-empty 'reason'.",
                )
            )
            continue

        entries[spec_id_str] = CoverageManifestEntry(
            spec_id=spec_id_str,
            kind=top_key,
            spec_hash=spec_hash,
            by_ucs=by_ucs,
            reason=reason,
        )


def load_coverage_manifest(
    *,
    usecases_dir: Path,
    context: str,
) -> tuple[dict[str, CoverageManifestEntry], list[IntegrityIssue]]:
    """Load and schema-validate docs/product/usecases/<context>/e2e_coverage.yaml."""
    manifest_path = usecases_dir / context / "e2e_coverage.yaml"
    entries: dict[str, CoverageManifestEntry] = {}
    issues: list[IntegrityIssue] = []

    if not manifest_path.is_file():
        return entries, issues

    try:
        raw_data = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        issues.append(
            IntegrityIssue(
                code="INVALID_COVERAGE_SCHEMA",
                path=manifest_path,
                message=f"Invalid YAML syntax in {manifest_path.name}: {exc}",
            )
        )
        return entries, issues

    if raw_data is None:
        return entries, issues

    if not isinstance(raw_data, dict):
        issues.append(
            IntegrityIssue(
                code="INVALID_COVERAGE_SCHEMA",
                path=manifest_path,
                message="Top-level structure of e2e_coverage.yaml must be a YAML mapping.",
            )
        )
        return entries, issues

    for top_key, bucket_val in raw_data.items():
        if top_key not in VALID_MANIFEST_BUCKETS:
            issues.append(
                IntegrityIssue(
                    code="INVALID_COVERAGE_SCHEMA",
                    path=manifest_path,
                    message=f"Unknown top-level key '{top_key}' (allowed: covered, implicit, skipped).",
                )
            )
            continue
        if bucket_val is None:
            continue
        if not isinstance(bucket_val, dict):
            issues.append(
                IntegrityIssue(
                    code="INVALID_COVERAGE_SCHEMA",
                    path=manifest_path,
                    message=f"Bucket '{top_key}' must be a mapping of Spec ID -> metadata.",
                )
            )
            continue
        _parse_manifest_bucket_entries(
            top_key=top_key,
            bucket_val=bucket_val,
            manifest_path=manifest_path,
            entries=entries,
            issues=issues,
        )

    return entries, issues


def scan_e2e_usecase_markers(*, e2e_tests_dir: Path) -> dict[str, list[Path]]:
    """Scan E2E test modules for @pytest.mark.usecase('UC-...') markers."""
    markers: dict[str, list[Path]] = {}
    if not e2e_tests_dir.is_dir():
        return markers

    for test_file in sorted(e2e_tests_dir.rglob("test_*.py")):
        content = test_file.read_text(encoding="utf-8", errors="ignore")
        for match in USECASE_MARKER_PATTERN.finditer(content):
            uc_id = match.group(1).strip()
            markers.setdefault(uc_id, []).append(test_file)
    return markers


def _rollup_feature_status(
    *,
    feature_id: str,
    child_statuses: list[CoverageItemStatus],
    manifest_entry: CoverageManifestEntry | None,
) -> tuple[str, tuple[str, ...], str]:
    """Compute Feature status from its child Constraints (or direct manifest entry if unconstrained)."""
    if not child_statuses:
        if manifest_entry is None:
            return "UNCOVERED", (), ""
        return manifest_entry.kind.upper(), manifest_entry.by_ucs, manifest_entry.reason

    covered_by: list[str] = []
    for child in child_statuses:
        for uc_id in child.covered_by:
            if uc_id not in covered_by:
                covered_by.append(uc_id)

    statuses = {c.status for c in child_statuses}
    if statuses == {"SKIPPED"}:
        return "SKIPPED", (), "All constraints skipped for E2E."

    non_skipped = [c.status for c in child_statuses if c.status != "SKIPPED"]
    if non_skipped and all(s in {"COVERED", "IMPLICIT"} for s in non_skipped):
        status = "COVERED" if "COVERED" in non_skipped else "IMPLICIT"
        return status, tuple(covered_by), ""

    if any(s in {"COVERED", "IMPLICIT"} for s in non_skipped):
        return "PARTIAL", tuple(covered_by), ""

    if manifest_entry is not None:
        if manifest_entry.kind == "skipped":
            return "SKIPPED", (), manifest_entry.reason
        return "PARTIAL", manifest_entry.by_ucs, manifest_entry.reason

    return "UNCOVERED", (), ""


def _build_summaries(*, items: list[CoverageItemStatus]) -> tuple[SpecCoverageSummary, ...]:
    """Aggregate Feature and Constraint counts per specification document."""
    by_doc: dict[str, list[CoverageItemStatus]] = {}
    for item in items:
        by_doc.setdefault(item.spec_doc, []).append(item)

    summaries: list[SpecCoverageSummary] = []
    for spec_doc in sorted(by_doc):
        doc_items = by_doc[spec_doc]
        features = [i for i in doc_items if i.item_type == "feature"]
        constraints = [i for i in doc_items if i.item_type == "constraint"]
        summaries.append(
            SpecCoverageSummary(
                spec_doc=spec_doc,
                total_features=len(features),
                covered_features=sum(1 for f in features if f.status == "COVERED"),
                partial_features=sum(1 for f in features if f.status == "PARTIAL"),
                implicit_features=sum(1 for f in features if f.status == "IMPLICIT"),
                skipped_features=sum(1 for f in features if f.status == "SKIPPED"),
                uncovered_features=sum(1 for f in features if f.status == "UNCOVERED"),
                total_constraints=len(constraints),
                covered_constraints=sum(1 for c in constraints if c.status == "COVERED"),
                implicit_constraints=sum(1 for c in constraints if c.status == "IMPLICIT"),
                skipped_constraints=sum(1 for c in constraints if c.status == "SKIPPED"),
                uncovered_constraints=sum(1 for c in constraints if c.status == "UNCOVERED"),
            )
        )
    return tuple(summaries)


def _validate_manifest_and_markers(
    *,
    context: str,
    manifest_path: Path,
    manifest: dict[str, CoverageManifestEntry],
    spec_items: dict[str, SpecItem],
    usecases: list[UseCaseRecord],
    marker_map: dict[str, list[Path]],
    issues: list[IntegrityIssue],
) -> None:
    """Validate manifest entries, approved use cases, and E2E pytest markers."""
    uc_by_id = {uc.uc_id: uc for uc in usecases}
    for entry in manifest.values():
        spec_item = spec_items.get(entry.spec_id)
        if spec_item is None:
            issues.append(
                IntegrityIssue(
                    code="UNKNOWN_SPEC_ID",
                    path=manifest_path,
                    message=f"Spec ID '{entry.spec_id}' in e2e_coverage.yaml does not exist in specs/{context}/.",
                )
            )
        elif entry.spec_hash != spec_item.spec_hash:
            issues.append(
                IntegrityIssue(
                    code="SPEC_HASH_MISMATCH",
                    path=manifest_path,
                    message=(
                        f"Spec drift on '{entry.spec_id}' ({entry.kind}): "
                        f"manifest hash '{entry.spec_hash}' != spec hash '{spec_item.spec_hash}'."
                    ),
                )
            )
        for uc_id in entry.by_ucs:
            if uc_id not in uc_by_id:
                issues.append(
                    IntegrityIssue(
                        code="UNKNOWN_UC_ID",
                        path=manifest_path,
                        message=f"Entry '{entry.spec_id}' references unknown Use Case '{uc_id}'.",
                    )
                )

    for uc in usecases:
        if uc.status == "approved" and uc.test_marker not in marker_map:
            issues.append(
                IntegrityIssue(
                    code="MISSING_E2E_TEST_MARKER",
                    path=uc.path,
                    message=f"Approved Use Case '{uc.uc_id}' has no matching @pytest.mark.usecase('{uc.test_marker}').",
                )
            )

    uc_prefix = f"UC-{context.upper()}-"
    for marker_id, test_files in sorted(marker_map.items()):
        if marker_id.startswith(uc_prefix) and marker_id not in uc_by_id:
            issues.append(
                IntegrityIssue(
                    code="ORPHAN_TEST_MARKER",
                    path=test_files[0],
                    message=f"E2E test marker '{marker_id}' has no corresponding document in usecases/{context}/.",
                )
            )


def compute_e2e_coverage(
    *,
    specs_dir: Path,
    usecases_dir: Path,
    e2e_tests_dir: Path,
    context: str = "dsn",
) -> E2ECoverageReport:
    """Compute Spec-to-E2E coverage and integrity issues for a context."""
    ctx_specs_dir = specs_dir / context
    manifest_path = usecases_dir / context / "e2e_coverage.yaml"
    spec_items: dict[str, SpecItem] = (
        scan_specification_items(specs_dir=ctx_specs_dir, repo_root=specs_dir) if ctx_specs_dir.is_dir() else {}
    )
    usecases = scan_usecases(usecases_dir=usecases_dir, context=context)
    manifest, issues = load_coverage_manifest(usecases_dir=usecases_dir, context=context)
    marker_map = scan_e2e_usecase_markers(e2e_tests_dir=e2e_tests_dir)

    _validate_manifest_and_markers(
        context=context,
        manifest_path=manifest_path,
        manifest=manifest,
        spec_items=spec_items,
        usecases=usecases,
        marker_map=marker_map,
        issues=issues,
    )

    constraint_statuses: dict[str, CoverageItemStatus] = {}
    for item_id, spec_item in sorted(spec_items.items()):
        if spec_item.kind != "constraint":
            continue
        entry = manifest.get(item_id)
        status = entry.kind.upper() if entry is not None else "UNCOVERED"
        covered_by = entry.by_ucs if entry is not None else ()
        reason = entry.reason if entry is not None else ""
        constraint_statuses[item_id] = CoverageItemStatus(
            spec_id=item_id,
            spec_doc=Path(spec_item.spec_path).stem,
            item_type="constraint",
            status=status,
            covered_by=covered_by,
            reason=reason,
        )

    all_statuses: list[CoverageItemStatus] = []
    for item_id, spec_item in sorted(spec_items.items()):
        if spec_item.kind != "feature":
            continue
        prefix = f"{item_id}-C-"
        children = [cs for cid, cs in constraint_statuses.items() if cid.startswith(prefix)]
        feat_status, covered_by, reason = _rollup_feature_status(
            feature_id=item_id,
            child_statuses=children,
            manifest_entry=manifest.get(item_id),
        )
        all_statuses.append(
            CoverageItemStatus(
                spec_id=item_id,
                spec_doc=Path(spec_item.spec_path).stem,
                item_type="feature",
                status=feat_status,
                covered_by=covered_by,
                reason=reason,
            )
        )
        all_statuses.extend(children)

    return E2ECoverageReport(
        context=context,
        items=tuple(all_statuses),
        issues=tuple(issues),
        summary_by_spec=_build_summaries(items=all_statuses),
    )


def format_coverage_report(
    *,
    report: E2ECoverageReport,
    fmt: str = "text",
    only_uncovered: bool = False,
) -> str:
    """Format an E2ECoverageReport as human-readable text or JSON."""
    filtered_items = (
        [i for i in report.items if i.status in {"UNCOVERED", "PARTIAL"}] if only_uncovered else list(report.items)
    )

    if fmt == "json":
        payload = {
            "context": report.context,
            "summary_by_spec": [
                {
                    "spec_doc": s.spec_doc,
                    "features": {
                        "total": s.total_features,
                        "covered": s.covered_features,
                        "partial": s.partial_features,
                        "implicit": s.implicit_features,
                        "skipped": s.skipped_features,
                        "uncovered": s.uncovered_features,
                    },
                    "constraints": {
                        "total": s.total_constraints,
                        "covered": s.covered_constraints,
                        "implicit": s.implicit_constraints,
                        "skipped": s.skipped_constraints,
                        "uncovered": s.uncovered_constraints,
                    },
                }
                for s in report.summary_by_spec
            ],
            "issues": [{"code": i.code, "path": str(i.path), "message": i.message} for i in report.issues],
            "items": [
                {
                    "spec_id": i.spec_id,
                    "spec_doc": i.spec_doc,
                    "item_type": i.item_type,
                    "status": i.status,
                    "covered_by": list(i.covered_by),
                    "reason": i.reason,
                }
                for i in filtered_items
            ],
        }
        return json.dumps(payload, indent=2)

    lines: list[str] = [f"E2E Coverage Report (context: {report.context})", "=" * 72]
    lines.append(
        f"{'Spec Document':<26} | {'Features (Cov/Part/Imp/Skip/Unc)':<32} | {'Constraints (Cov/Imp/Skip/Unc)'}"
    )
    lines.append("-" * 72)
    for s in report.summary_by_spec:
        f_col = (
            f"{s.covered_features}/{s.partial_features}/{s.implicit_features}/"
            f"{s.skipped_features}/{s.uncovered_features} (of {s.total_features})"
        )
        c_col = (
            f"{s.covered_constraints}/{s.implicit_constraints}/"
            f"{s.skipped_constraints}/{s.uncovered_constraints} (of {s.total_constraints})"
        )
        lines.append(f"{s.spec_doc:<26} | {f_col:<32} | {c_col}")

    if report.issues:
        lines.append("")
        lines.append(f"Integrity Issues ({len(report.issues)}):")
        for issue in report.issues:
            lines.append(f"  [ERROR] {issue.code}: {issue.message} ({issue.path})")

    if only_uncovered:
        lines.append("")
        lines.append(f"Uncovered / Partial Items ({len(filtered_items)}):")
        for item in filtered_items:
            lines.append(f"  [{item.status:<9}] {item.spec_id} ({item.spec_doc})")

    return "\n".join(lines)
