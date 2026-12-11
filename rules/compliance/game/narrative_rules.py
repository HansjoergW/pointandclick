"""Project-specific narrative and Ink integration rules (P-CDE-INK-002, P-CDE-INK-003)."""

from __future__ import annotations

import ast
from pathlib import Path

from tools.ase_compliance.core.context import ASTContext, ProjectContext
from tools.ase_compliance.core.rule import (
    ASTFileRule,
    CheckItem,
    ProjectRule,
    RuleMetadata,
    Severity,
    Violation,
)


class HotspotActionRoutingRule(ASTFileRule):
    """Enforces that game code routes Ink narrative calls through NarrativeCoordinator/InkRunner (P-CDE-INK-002)."""

    metadata = RuleMetadata(
        id="P-CDE-INK-002",
        title="Hotspot Action Routing",
        description="Game application code in demo_game/ must not import bink directly; route through pacframework.",
        category="game",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-CDE-INK-002-C-01",
                description="demo_game/src/ does not import bink directly outside pacframework narrative runner.",
                check_type="Static",
                reference="HotspotActionRoutingRule",
            ),
        ],
        rationale="Routing narrative evaluation through InkRunner/NarrativeCoordinator preserves EventBus state sync.",
        bad_example="import bink  # inside demo_game/src/",
        good_example="Use InkRunner and NarrativeCoordinator from pacframework.",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to Python modules under demo_game/src/."""
        norm = file_path.as_posix()
        return norm.endswith(".py") and ("demo_game/src/" in norm or norm.startswith("demo_game/src/"))

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Flag direct bink imports inside demo_game/src/."""
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name == "bink" or alias.name.startswith("bink."):
                        violations.append(
                            Violation(
                                rule_id=self.metadata.id,
                                file_path=context.file_path,
                                line=node.lineno,
                                column=node.col_offset + 1,
                                message=f"[P-CDE-INK-002-C-01] Direct import of '{alias.name}' in demo_game is forbidden.",
                                suggestion="Route Ink actions through pacframework's NarrativeCoordinator / InkRunner.",
                            )
                        )
            elif isinstance(node, ast.ImportFrom) and node.module and (
                node.module == "bink" or node.module.startswith("bink.")
            ):
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset + 1,
                        message=f"[P-CDE-INK-002-C-01] Direct import from '{node.module}' in demo_game is forbidden.",
                        suggestion="Route Ink actions through pacframework's NarrativeCoordinator / InkRunner.",
                    )
                )
        return violations


class InkKnotValidationRule(ProjectRule):
    """Validates that Ink story assets referenced by demo_game exist and are non-empty (P-CDE-INK-003)."""

    metadata = RuleMetadata(
        id="P-CDE-INK-003",
        title="Ink Knot Validation",
        description="Compiled Ink story files under demo_game/assets/story/ must be valid non-empty JSON.",
        category="game",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-CDE-INK-003-C-01",
                description="Compiled .json story files under demo_game/assets/story/ parse as valid JSON objects.",
                check_type="Static",
                reference="InkKnotValidationRule",
            ),
        ],
        rationale="Corrupt or empty compiled Ink story JSON files cause runtime failures on first hotspot interaction.",
        bad_example="demo_game/assets/story/main_story.json contains invalid JSON",
        good_example="Compile .ink sources with inklecate into valid JSON story files.",
    )

    def check_project(self, *, context: ProjectContext) -> list[Violation]:
        """Validate all .json story files under demo_game/assets/story/."""
        import json

        story_dir = context.workspace_root / "demo_game" / "assets" / "story"
        if not story_dir.is_dir():
            return []

        violations: list[Violation] = []
        for json_file in sorted(story_dir.glob("*.json")):
            try:
                parsed = json.loads(json_file.read_text(encoding="utf-8"))
                if not isinstance(parsed, dict) or not parsed:
                    violations.append(
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=json_file,
                            line=1,
                            column=1,
                            message=f"[P-CDE-INK-003-C-01] Ink story '{json_file.name}' is empty or not a JSON object.",
                            suggestion="Recompile the .ink story using scripts/compile_ink.py.",
                        )
                    )
            except json.JSONDecodeError as exc:
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=json_file,
                        line=1,
                        column=1,
                        message=f"[P-CDE-INK-003-C-01] Invalid JSON in Ink story '{json_file.name}': {exc}",
                        suggestion="Recompile the .ink story using scripts/compile_ink.py.",
                    )
                )
        return violations
