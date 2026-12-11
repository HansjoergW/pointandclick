"""Rule: P-DES-ARC-003 Flow Coordinates Persistence & Scene Asset Integrity."""

import re
from pathlib import Path

import yaml

from tools.ase_compliance.core.context import FileContext, ProjectContext
from tools.ase_compliance.core.rule import (
    BaseRule,
    CheckItem,
    RuleMetadata,
    Severity,
    Violation,
)


class ScenePersistenceRule(BaseRule):
    """Enforces compact flow sequence formatting and referenced asset existence in scene YAML files."""

    metadata = RuleMetadata(
        id="P-DES-ARC-003",
        title="Flow Coordinates Persistence & Scene Asset Integrity",
        description=(
            "Scene YAML coordinate lists must use compact flow sequences, "
            "and referenced background assets must exist on disk."
        ),
        category="designer",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-DES-ARC-003-C-01",
                description="Coordinate lists in YAML use compact flow sequence style [x, y].",
                check_type="Static",
                reference="ScenePersistenceRule.check_text",
            ),
            CheckItem(
                id="P-DES-ARC-003-C-02",
                description="Background images referenced in scene files exist in demo_game/assets/.",
                check_type="Static",
                reference="ScenePersistenceRule.check_project",
            ),
        ],
        rationale="Keeps scene definitions human-readable and prevents runtime asset loading errors.",
        bad_example="waypoints:\n  - 100\n  - 200",
        good_example="waypoints:\n  - [100, 200]",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to YAML scene files."""
        path_str = file_path.as_posix()
        return file_path.suffix in {".yaml", ".yml"} and "scenes" in path_str

    def check_text(self, *, context: FileContext) -> list[Violation]:
        """Check for uncompact multiline block sequence coordinates."""
        violations: list[Violation] = []
        multiline_coord_pattern = re.compile(r"^\s*-\s*-?\d+(\.\d+)?\s*$")

        for line_no, line in enumerate(context.lines, start=1):
            if multiline_coord_pattern.match(line):
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=line_no,
                        column=1,
                        message="Coordinate item appears as multiline block sequence instead of flow format '[x, y]'.",
                        severity=self.metadata.default_severity,
                        suggestion="Use flow sequence format '[<x>, <y>]'.",
                    )
                )
        return violations

    def check_project(self, *, context: ProjectContext) -> list[Violation]:
        """Verify referenced background assets exist under demo_game/assets/."""
        violations: list[Violation] = []
        scenes_rel = self.config.get("scenes_dir", "demo_game/assets/data/scenes")
        scenes_dir = context.workspace_root / scenes_rel
        assets_dir = context.workspace_root / "demo_game" / "assets"

        if not scenes_dir.exists():
            return []

        for scene_file in scenes_dir.glob("*.yaml"):
            try:
                data = yaml.safe_load(scene_file.read_text(encoding="utf-8"))
            except Exception:
                continue

            if not isinstance(data, dict):
                continue

            bg = data.get("background", {})
            if isinstance(bg, dict):
                image_rel = bg.get("image")
                if image_rel and isinstance(image_rel, str):
                    expected_asset = assets_dir / image_rel
                    if not expected_asset.exists():
                        violations.append(
                            Violation(
                                rule_id=self.metadata.id,
                                file_path=scene_file,
                                line=1,
                                column=1,
                                message=f"Referenced background asset '{image_rel}' does not exist under {assets_dir}.",
                                severity=self.metadata.default_severity,
                                suggestion=f"Verify that '{image_rel}' is placed in {assets_dir}.",
                            )
                        )

        return violations
