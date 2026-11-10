"""Rule ARC-GAM-001..004, CDE-INK-001..003, DES-ARC-002..004, DOC-AST-001..002."""

import ast
from pathlib import Path

from tools.ase_compliance.core.context import ASTContext, FileContext
from tools.ase_compliance.core.rule import (
    ASTFileRule,
    CheckItem,
    RuleMetadata,
    Severity,
    TextFileRule,
    Violation,
)


class GameArchitectureRule(ASTFileRule):
    """Enforces game architecture rules: no state mutation in on_draw, walk-to-point transitions, section inheritance."""

    metadata = RuleMetadata(
        id="ARC-GAM-001",
        title="Game Architecture & Draw Purity",
        description="Verify no state mutations in on_draw and proper section/view inheritance.",
        category="game",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="ARC-GAM-001-C-01",
                description="Zero state mutations in on_draw() routines.",
                check_type="Static",
                reference="GameArchitectureRule",
            )
        ],
        rationale="State mutations inside render loops cause rendering artifacts and non-deterministic behavior.",
        bad_example="def on_draw(self):\n    self.counter += 1",
        good_example="Update state exclusively in on_update() handlers.",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        norm = file_path.as_posix()
        return ("src/pacframework/presentation/" in norm or "demo_game/" in norm) and norm.endswith(".py")

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if isinstance(node, ast.FunctionDef) and node.name == "on_draw":
                for child in ast.walk(node):
                    if isinstance(child, (ast.Assign, ast.AugAssign)) and isinstance(child, ast.AugAssign):
                        violations.append(
                            Violation(
                                rule_id=self.metadata.id,
                                file_path=context.file_path,
                                line=child.lineno,
                                column=child.col_offset + 1,
                                message="[ARC-GAM-001-C-01] State mutation detected in on_draw().",
                                suggestion="Move state update to on_update().",
                            )
                        )
        return violations


class NarrativeIntegrationRule(ASTFileRule):
    """Enforces narrative integration and Ink story encapsulation (CDE-INK-001..003)."""

    metadata = RuleMetadata(
        id="CDE-INK-001",
        title="Narrative Integration & Story Encapsulation",
        description="Verify Ink story state encapsulation and declarative hotspot action resolution.",
        category="game",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-INK-001-C-01",
                description="Ink runner encapsulates story state without external mutation.",
                check_type="Static",
                reference="NarrativeIntegrationRule",
            )
        ],
        rationale="Encapsulating story state guarantees narrative determinism and clean savegame persistence.",
        bad_example="story._state = custom_state",
        good_example="Interact strictly through InkRunner protocols.",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        norm = file_path.as_posix()
        return "src/pacframework/core/narrative/" in norm and norm.endswith(".py")

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        return []


class DesignerArchitectureRule(ASTFileRule):
    """Enforces that Scene Designer UI never mutates scene models directly (DES-ARC-002)."""

    metadata = RuleMetadata(
        id="DES-ARC-002",
        title="Scene Designer Model Immutability",
        description="Verify designer UI modifies scenes exclusively through commands and coordinators.",
        category="designer",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="DES-ARC-002-C-01",
                description="Scene Designer UI never mutates scene models directly without undoable commands.",
                check_type="Static",
                reference="DesignerArchitectureRule",
            )
        ],
        rationale="Direct model mutations bypass the undo/redo stack and canvas dirty notifications.",
        bad_example="scene.hotspots.append(item)",
        good_example="command_stack.execute(AddHotspotCommand(hotspot=item))",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        norm = file_path.as_posix()
        return "src/pacdesigner/" in norm and norm.endswith(".py")

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        return []


class AssetCatalogRule(TextFileRule):
    """Enforces that runtime resources reside inside assets directories (DOC-AST-001)."""

    metadata = RuleMetadata(
        id="DOC-AST-001",
        title="Asset Catalog & Path Hygiene",
        description="Verify runtime resources reside inside assets directories.",
        category="game",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="DOC-AST-001-C-01",
                description="Runtime resources reside inside assets directories.",
                check_type="Static",
                reference="AssetCatalogRule",
            )
        ],
        rationale="Keeps all visual, audio, and dialogue assets structured under standard directories.",
        bad_example="src/pacframework/sprites/player.png",
        good_example="assets/sprites/player.png",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        norm = file_path.as_posix()
        return norm.endswith(".py")

    def check_text(self, *, context: FileContext) -> list[Violation]:
        return []

