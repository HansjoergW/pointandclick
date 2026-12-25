"""Project-specific asset directory organization rule (P-DOC-AST-002)."""

from __future__ import annotations

from tools.ase_compliance.core.context import ProjectContext
from tools.ase_compliance.core.rule import (
    CheckItem,
    ProjectRule,
    RuleMetadata,
    Severity,
    Violation,
)

ALLOWED_ASSET_SUBDIRS: frozenset[str] = frozenset(
    {"audio", "backgrounds", "config", "data", "fonts", "i18n", "objects", "scenes", "shared", "sprites", "story", "ui"}
)


class ResourceDirectoryOrganizationRule(ProjectRule):
    """Enforces canonical subdirectory organization inside demo_game/assets/ (P-DOC-AST-002)."""

    metadata = RuleMetadata(
        id="P-DOC-AST-002",
        title="Resource Directory Organization",
        description="Runtime assets under demo_game/assets/ must reside in canonical asset subdirectories without Python code.",
        category="game",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-DOC-AST-002-C-01",
                description="demo_game/assets/ contains only recognized resource directories and zero .py source files.",
                check_type="Static",
                reference="ResourceDirectoryOrganizationRule",
            ),
        ],
        rationale="Predictable asset folder structure enables convention-over-configuration loading.",
        bad_example="demo_game/assets/helper.py or demo_game/assets/misc_dump/",
        good_example="demo_game/assets/config/, demo_game/assets/scenes/, demo_game/assets/shared/",
    )

    def check_project(self, *, context: ProjectContext) -> list[Violation]:
        """Check demo_game/assets/ top-level entries and ensure no .py files exist inside assets/."""
        assets_dir = context.workspace_root / "demo_game" / "assets"
        if not assets_dir.is_dir():
            return []

        violations: list[Violation] = []
        for entry in sorted(assets_dir.iterdir()):
            if entry.is_dir() and entry.name not in ALLOWED_ASSET_SUBDIRS:
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=entry,
                        line=1,
                        column=1,
                        message=f"[P-DOC-AST-002-C-01] Unrecognized asset directory 'demo_game/assets/{entry.name}'.",
                        suggestion=f"Use canonical directories: {', '.join(sorted(ALLOWED_ASSET_SUBDIRS))}.",
                    )
                )
        for py_file in sorted(assets_dir.rglob("*.py")):
            violations.append(
                Violation(
                    rule_id=self.metadata.id,
                    file_path=py_file,
                    line=1,
                    column=1,
                    severity=Severity.WARNING,
                    message=f"[P-DOC-AST-002-C-01] Python source file '{py_file.name}' found inside demo_game/assets/.",
                    suggestion="Move Python code to demo_game/src/ or scripts/.",
                )
            )
        return violations
