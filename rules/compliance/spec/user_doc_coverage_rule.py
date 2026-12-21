"""Project-specific User Documentation Coverage rules (P-DOC-SPC-008 & P-DOC-SPC-009)."""

from __future__ import annotations

import re
from pathlib import Path

from rules.compliance.spec.support import FEATURE_HEADER_PATTERN, STATUS_ATTR_PATTERN

from tools.ase_compliance.core.context import ProjectContext
from tools.ase_compliance.core.rule import (
    CheckItem,
    ProjectRule,
    RuleMetadata,
    Severity,
    Violation,
)

FW_SPECS_DIR_REL = Path("docs/product/specs/fw")
FW_USER_DOCS_DIR_REL = Path("docs/user/framework")
FW_FEATURE_REF_PATTERN = re.compile(r"\b(F-FW-[A-Z0-9-]+-\d{3})(?!-C-\d{3})\b")

DSN_SPECS_DIR_REL = Path("docs/product/specs/dsn")
DSN_USER_DOCS_DIR_REL = Path("docs/user/designer")
DSN_FEATURE_REF_PATTERN = re.compile(r"\b(F-DSN-[A-Z0-9-]+-\d{3})(?!-C-\d{3})\b")


def _extract_implemented_features(
    *,
    workspace_root: Path,
    specs_dir_rel: Path,
    spec_glob: str,
    feature_prefix: str,
) -> dict[str, tuple[Path, int]]:
    """Extract all Status: IMPLEMENTED features matching feature_prefix and their (spec_file, line)."""
    specs_dir = workspace_root / specs_dir_rel
    if not specs_dir.is_dir():
        return {}

    implemented: dict[str, tuple[Path, int]] = {}
    for spec_file in sorted(specs_dir.glob(spec_glob)):
        lines = spec_file.read_text(encoding="utf-8").splitlines()
        feature_starts: list[tuple[int, str]] = []
        for idx, line in enumerate(lines):
            match = FEATURE_HEADER_PATTERN.match(line.strip())
            if match and match.group(1).startswith(feature_prefix):
                feature_starts.append((idx, match.group(1)))

        for pos, (start_idx, feature_id) in enumerate(feature_starts):
            end_idx = feature_starts[pos + 1][0] if pos + 1 < len(feature_starts) else len(lines)
            block_text = "\n".join(lines[start_idx:end_idx])
            status_match = STATUS_ATTR_PATTERN.search(block_text)
            if status_match and status_match.group(1).upper() == "IMPLEMENTED":
                implemented[feature_id] = (spec_file, start_idx + 1)

    return implemented


def _collect_referenced_features(
    *,
    workspace_root: Path,
    user_docs_dir_rel: Path,
    feature_ref_pattern: re.Pattern[str],
) -> dict[str, list[tuple[Path, int]]]:
    """Collect all feature ID references matching feature_ref_pattern across user_docs_dir_rel/**/*.md."""
    docs_dir = workspace_root / user_docs_dir_rel
    if not docs_dir.is_dir():
        return {}

    referenced: dict[str, list[tuple[Path, int]]] = {}
    for md_file in sorted(docs_dir.rglob("*.md")):
        for line_no, line in enumerate(md_file.read_text(encoding="utf-8").splitlines(), start=1):
            for match in feature_ref_pattern.finditer(line):
                feature_id = match.group(1)
                referenced.setdefault(feature_id, []).append((md_file, line_no))

    return referenced


def _check_user_doc_coverage(
    *,
    workspace_root: Path,
    rule_id: str,
    check_uncovered_id: str,
    check_stale_id: str,
    specs_dir_rel: Path,
    spec_glob: str,
    feature_prefix: str,
    user_docs_dir_rel: Path,
    feature_ref_pattern: re.Pattern[str],
) -> list[Violation]:
    """Validate bidirectional coverage between IMPLEMENTED spec features and a user documentation tree."""
    implemented = _extract_implemented_features(
        workspace_root=workspace_root,
        specs_dir_rel=specs_dir_rel,
        spec_glob=spec_glob,
        feature_prefix=feature_prefix,
    )
    if not implemented:
        return []

    docs_dir = workspace_root / user_docs_dir_rel
    if not docs_dir.is_dir():
        return [
            Violation(
                rule_id=rule_id,
                file_path=docs_dir,
                line=1,
                column=0,
                message=(
                    f"[{check_uncovered_id}] Missing user documentation directory '{user_docs_dir_rel.as_posix()}' "
                    f"required to document {len(implemented)} IMPLEMENTED {feature_prefix}* features."
                ),
                severity=Severity.ERROR,
            )
        ]

    referenced = _collect_referenced_features(
        workspace_root=workspace_root,
        user_docs_dir_rel=user_docs_dir_rel,
        feature_ref_pattern=feature_ref_pattern,
    )
    violations: list[Violation] = []

    for feature_id in sorted(implemented):
        if feature_id not in referenced:
            spec_file, line_no = implemented[feature_id]
            violations.append(
                Violation(
                    rule_id=rule_id,
                    file_path=spec_file,
                    line=line_no,
                    column=0,
                    message=(
                        f"[{check_uncovered_id}] IMPLEMENTED feature '{feature_id}' is not referenced in any "
                        f"user guide under '{user_docs_dir_rel.as_posix()}/'."
                    ),
                    severity=Severity.ERROR,
                )
            )

    for ref_id in sorted(referenced):
        if ref_id not in implemented:
            for md_file, line_no in referenced[ref_id]:
                violations.append(
                    Violation(
                        rule_id=rule_id,
                        file_path=md_file,
                        line=line_no,
                        column=0,
                        message=(
                            f"[{check_stale_id}] User documentation references '{ref_id}', which is not an "
                            f"IMPLEMENTED feature in '{specs_dir_rel.as_posix()}/{spec_glob}'."
                        ),
                        severity=Severity.ERROR,
                    )
                )

    return violations


class FrameworkUserDocCoverageRule(ProjectRule):
    """Ensures every IMPLEMENTED F-FW-* feature is documented under docs/user/framework/ (P-DOC-SPC-008)."""

    metadata = RuleMetadata(
        id="P-DOC-SPC-008",
        title="Framework User Documentation Spec Coverage Anti-Drift",
        description=(
            "Every Status: IMPLEMENTED F-FW-* feature in docs/product/specs/fw/FW-*.md must be referenced in "
            "docs/user/framework/, and no stale or unimplemented F-FW-* IDs may appear in user documentation."
        ),
        category="spec",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-DOC-SPC-008-C-01",
                description=(
                    "Every Status: IMPLEMENTED F-FW-* feature in docs/product/specs/fw/FW-*.md is referenced at "
                    "least once under docs/user/framework/."
                ),
                check_type="Static",
                reference="FrameworkUserDocCoverageRule",
            ),
            CheckItem(
                id="P-DOC-SPC-008-C-02",
                description=(
                    "Every F-FW-* feature ID referenced under docs/user/framework/ resolves to an existing "
                    "Status: IMPLEMENTED feature in docs/product/specs/fw/FW-*.md."
                ),
                check_type="Static",
                reference="FrameworkUserDocCoverageRule",
            ),
        ],
        rationale=(
            "Prevents framework user documentation from silently drifting behind newly implemented FW-* "
            "specifications or referencing retired/draft feature IDs."
        ),
        bad_example="F-FW-AUDIO-004 implemented in FW-AUDIO.md without any reference in docs/user/framework/",
        good_example="| `F-FW-AUDIO-004` | Headless AudioDriver |  # in docs/user/framework/game-developer/...",
    )

    def check_project(self, *, context: ProjectContext) -> list[Violation]:
        """Validate that all IMPLEMENTED F-FW-* features are covered by docs/user/framework/ without stale IDs."""
        return _check_user_doc_coverage(
            workspace_root=context.workspace_root,
            rule_id=self.metadata.id,
            check_uncovered_id="P-DOC-SPC-008-C-01",
            check_stale_id="P-DOC-SPC-008-C-02",
            specs_dir_rel=FW_SPECS_DIR_REL,
            spec_glob="FW-*.md",
            feature_prefix="F-FW-",
            user_docs_dir_rel=FW_USER_DOCS_DIR_REL,
            feature_ref_pattern=FW_FEATURE_REF_PATTERN,
        )


class DesignerUserDocCoverageRule(ProjectRule):
    """Ensures every IMPLEMENTED F-DSN-* feature is documented under docs/user/designer/ (P-DOC-SPC-009)."""

    metadata = RuleMetadata(
        id="P-DOC-SPC-009",
        title="Scene Designer User Documentation Spec Coverage Anti-Drift",
        description=(
            "Every Status: IMPLEMENTED F-DSN-* feature in docs/product/specs/dsn/DSN-*.md must be referenced in "
            "docs/user/designer/, and no stale or unimplemented F-DSN-* IDs may appear in user documentation."
        ),
        category="spec",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-DOC-SPC-009-C-01",
                description=(
                    "Every Status: IMPLEMENTED F-DSN-* feature in docs/product/specs/dsn/DSN-*.md is referenced at "
                    "least once under docs/user/designer/."
                ),
                check_type="Static",
                reference="DesignerUserDocCoverageRule",
            ),
            CheckItem(
                id="P-DOC-SPC-009-C-02",
                description=(
                    "Every F-DSN-* feature ID referenced under docs/user/designer/ resolves to an existing "
                    "Status: IMPLEMENTED feature in docs/product/specs/dsn/DSN-*.md."
                ),
                check_type="Static",
                reference="DesignerUserDocCoverageRule",
            ),
        ],
        rationale=(
            "Prevents Scene Designer user documentation from silently drifting behind newly implemented DSN-* "
            "specifications or referencing retired/defined/draft feature IDs."
        ),
        bad_example="F-DSN-CANVAS-017 implemented in DSN-CANVAS.md without any reference in docs/user/designer/",
        good_example=(
            "| `F-DSN-CANVAS-017` | Static Positional Audio Emitter |  "
            "# in docs/user/designer/canvas-and-manipulation.md"
        ),
    )

    def check_project(self, *, context: ProjectContext) -> list[Violation]:
        """Validate that all IMPLEMENTED F-DSN-* features are covered by docs/user/designer/ without stale IDs."""
        return _check_user_doc_coverage(
            workspace_root=context.workspace_root,
            rule_id=self.metadata.id,
            check_uncovered_id="P-DOC-SPC-009-C-01",
            check_stale_id="P-DOC-SPC-009-C-02",
            specs_dir_rel=DSN_SPECS_DIR_REL,
            spec_glob="DSN-*.md",
            feature_prefix="F-DSN-",
            user_docs_dir_rel=DSN_USER_DOCS_DIR_REL,
            feature_ref_pattern=DSN_FEATURE_REF_PATTERN,
        )
