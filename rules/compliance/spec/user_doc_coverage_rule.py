"""Project-specific Framework User Documentation Coverage rule (P-DOC-SPC-008)."""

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
USER_DOCS_DIR_REL = Path("docs/user/framework")
FW_FEATURE_REF_PATTERN = re.compile(r"\b(F-FW-[A-Z0-9-]+-\d{3})(?!-C-\d{3})\b")


def _extract_implemented_fw_features(*, workspace_root: Path) -> dict[str, tuple[Path, int]]:
    """Extract all Status: IMPLEMENTED F-FW-* features and their (spec_file, line) from docs/product/specs/fw/."""
    specs_dir = workspace_root / FW_SPECS_DIR_REL
    if not specs_dir.is_dir():
        return {}

    implemented: dict[str, tuple[Path, int]] = {}
    for spec_file in sorted(specs_dir.glob("FW-*.md")):
        lines = spec_file.read_text(encoding="utf-8").splitlines()
        feature_starts: list[tuple[int, str]] = []
        for idx, line in enumerate(lines):
            match = FEATURE_HEADER_PATTERN.match(line.strip())
            if match and match.group(1).startswith("F-FW-"):
                feature_starts.append((idx, match.group(1)))

        for pos, (start_idx, feature_id) in enumerate(feature_starts):
            end_idx = feature_starts[pos + 1][0] if pos + 1 < len(feature_starts) else len(lines)
            block_text = "\n".join(lines[start_idx:end_idx])
            status_match = STATUS_ATTR_PATTERN.search(block_text)
            if status_match and status_match.group(1).upper() == "IMPLEMENTED":
                implemented[feature_id] = (spec_file, start_idx + 1)

    return implemented


def _collect_referenced_fw_features(*, workspace_root: Path) -> dict[str, list[tuple[Path, int]]]:
    """Collect all F-FW-* feature ID references across docs/user/framework/**/*.md."""
    docs_dir = workspace_root / USER_DOCS_DIR_REL
    if not docs_dir.is_dir():
        return {}

    referenced: dict[str, list[tuple[Path, int]]] = {}
    for md_file in sorted(docs_dir.rglob("*.md")):
        for line_no, line in enumerate(md_file.read_text(encoding="utf-8").splitlines(), start=1):
            for match in FW_FEATURE_REF_PATTERN.finditer(line):
                feature_id = match.group(1)
                referenced.setdefault(feature_id, []).append((md_file, line_no))

    return referenced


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
        workspace_root = context.workspace_root
        implemented = _extract_implemented_fw_features(workspace_root=workspace_root)
        if not implemented:
            return []

        docs_dir = workspace_root / USER_DOCS_DIR_REL
        if not docs_dir.is_dir():
            return [
                Violation(
                    rule_id=self.metadata.id,
                    file_path=docs_dir,
                    line=1,
                    column=0,
                    message=(
                        f"[P-DOC-SPC-008-C-01] Missing user documentation directory '{USER_DOCS_DIR_REL.as_posix()}' "
                        f"required to document {len(implemented)} IMPLEMENTED F-FW-* features."
                    ),
                    severity=Severity.ERROR,
                )
            ]

        referenced = _collect_referenced_fw_features(workspace_root=workspace_root)
        violations: list[Violation] = []

        for feature_id in sorted(implemented):
            if feature_id not in referenced:
                spec_file, line_no = implemented[feature_id]
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=spec_file,
                        line=line_no,
                        column=0,
                        message=(
                            f"[P-DOC-SPC-008-C-01] IMPLEMENTED feature '{feature_id}' is not referenced in any "
                            f"user guide under '{USER_DOCS_DIR_REL.as_posix()}/'."
                        ),
                        severity=Severity.ERROR,
                    )
                )

        for ref_id in sorted(referenced):
            if ref_id not in implemented:
                for md_file, line_no in referenced[ref_id]:
                    violations.append(
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=md_file,
                            line=line_no,
                            column=0,
                            message=(
                                f"[P-DOC-SPC-008-C-02] User documentation references '{ref_id}', which is not an "
                                f"IMPLEMENTED feature in '{FW_SPECS_DIR_REL.as_posix()}/FW-*.md'."
                            ),
                            severity=Severity.ERROR,
                        )
                    )

        return violations
