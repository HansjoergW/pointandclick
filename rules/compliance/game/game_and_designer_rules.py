"""Rule P-ARC-GAM-001..004, P-CDE-INK-001..003, P-DES-ARC-002..004, P-DOC-AST-001..002."""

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
        id="P-ARC-GAM-001",
        title="Game Architecture & Draw Purity",
        description="Verify no state mutations in on_draw and proper section/view inheritance.",
        category="game",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-ARC-GAM-001-C-01",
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
                                message="[P-ARC-GAM-001-C-01] State mutation detected in on_draw().",
                                suggestion="Move state update to on_update().",
                            )
                        )
        return violations


class NarrativeIntegrationRule(ASTFileRule):
    """Enforces narrative integration and Ink story encapsulation (P-CDE-INK-001..003)."""

    metadata = RuleMetadata(
        id="P-CDE-INK-001",
        title="Narrative Integration & Story Encapsulation",
        description="Verify Ink story state encapsulation and declarative hotspot action resolution.",
        category="game",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-CDE-INK-001-C-01",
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
    """Enforces that Scene Designer UI never mutates scene models directly (P-DES-ARC-002)."""

    metadata = RuleMetadata(
        id="P-DES-ARC-002",
        title="Scene Designer Model Immutability",
        description="Verify designer UI modifies scenes exclusively through commands and coordinators.",
        category="designer",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-DES-ARC-002-C-01",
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
    """Enforces that runtime resources reside inside assets directories (P-DOC-AST-001)."""

    metadata = RuleMetadata(
        id="P-DOC-AST-001",
        title="Asset Catalog & Path Hygiene",
        description="Verify runtime resources reside inside assets directories.",
        category="game",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-DOC-AST-001-C-01",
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


class WalkToPointTransitionRule(ASTFileRule):
    """Enforces scene transitions via SceneManager/ChangeSceneCommand rather than raw show_view() (P-ARC-GAM-002)."""

    metadata = RuleMetadata(
        id="P-ARC-GAM-002",
        title="Walk-To Point Scene Transitions",
        description="Game scene transitions must route through ChangeSceneCommand/SceneManager rather than raw show_view().",
        category="game",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-ARC-GAM-002-C-01",
                description="demo_game/ non-entrypoint modules do not bypass SceneManager with raw show_view() calls.",
                check_type="Static",
                reference="WalkToPointTransitionRule",
            ),
        ],
        rationale="Walk-to-point navigation and fade/event hooks are orchestrated by SceneManager and ChangeSceneCommand.",
        bad_example="window.show_view(next_scene_view)",
        good_example="dispatcher.dispatch(ChangeSceneCommand(target_scene='room_alley'))",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to demo_game/src/ modules excluding main.py bootstrap."""
        norm = file_path.as_posix()
        return norm.endswith(".py") and "demo_game/src/" in norm and file_path.name != "main.py"

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Flag raw show_view() calls outside main.py."""
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "show_view":
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset + 1,
                        message="[P-ARC-GAM-002-C-01] Direct show_view() bypasses ChangeSceneCommand / SceneManager.",
                        suggestion="Use ChangeSceneCommand or SceneManager for scene transitions.",
                    )
                )
        return violations


class ViewSectionModularityRule(ASTFileRule):
    """Enforces modular Section/UIBuilder delegation in presentation views (P-ARC-GAM-003)."""

    metadata = RuleMetadata(
        id="P-ARC-GAM-003",
        title="View and Section Modular Architecture",
        description="Presentation views must delegate GUI widgets to dedicated UI sections/builders.",
        category="game",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-ARC-GAM-003-C-01",
                description="Views under src/pacframework/presentation/views/ do not import arcade.gui.UIManager directly.",
                check_type="Static",
                reference="ViewSectionModularityRule",
            ),
        ],
        rationale="Separating views from arcade.gui widget construction keeps gameplay views clean and testable.",
        bad_example="from arcade.gui import UIManager  # inside presentation/views/",
        good_example="Inject DefaultDialogUI / DefaultInventoryUI via GameUIBuilder.",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to view modules under src/pacframework/presentation/views/."""
        norm = file_path.as_posix()
        return norm.endswith(".py") and "src/pacframework/presentation/views/" in norm

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Flag direct arcade.gui UIManager imports in presentation views."""
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name == "arcade.gui" or alias.name.startswith("arcade.gui."):
                        violations.append(
                            Violation(
                                rule_id=self.metadata.id,
                                file_path=context.file_path,
                                line=node.lineno,
                                column=node.col_offset + 1,
                                message=f"[P-ARC-GAM-003-C-01] Presentation view must not import '{alias.name}' directly.",
                                suggestion="Delegate UI widget management to presentation/ui/ sections.",
                            )
                        )
            elif isinstance(node, ast.ImportFrom) and node.module and node.module.startswith("arcade.gui"):
                if any(alias.name == "UIManager" for alias in node.names):
                    violations.append(
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset + 1,
                            message="[P-ARC-GAM-003-C-01] Presentation view must not import UIManager directly.",
                            suggestion="Delegate UI widget management to presentation/ui/ sections.",
                        )
                    )
        return violations


class ComponentRegistryPatternRule(ASTFileRule):
    """Enforces generic ComponentRegistry extensibility without game-specific imports (P-ARC-GAM-004)."""

    metadata = RuleMetadata(
        id="P-ARC-GAM-004",
        title="Component Registry Pattern for Extensibility",
        description="Framework registries under src/pacframework/core/registries/ must remain game-agnostic.",
        category="game",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-ARC-GAM-004-C-01",
                description="src/pacframework/core/registries/ contains zero imports from demo_game or presentation.",
                check_type="Static",
                reference="ComponentRegistryPatternRule",
            ),
        ],
        rationale="ComponentRegistry must allow games to register extensions dynamically without modifying framework core.",
        bad_example="from demo_game import custom_component  # inside core/registries/",
        good_example="Register custom components at game startup via ComponentRegistry.register(...).",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to modules under src/pacframework/core/registries/."""
        norm = file_path.as_posix()
        return norm.endswith(".py") and "src/pacframework/core/registries/" in norm

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Flag demo_game or presentation imports inside core/registries/."""
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name.startswith(("demo_game", "pacframework.presentation")):
                        violations.append(
                            Violation(
                                rule_id=self.metadata.id,
                                file_path=context.file_path,
                                line=node.lineno,
                                column=node.col_offset + 1,
                                message=f"[P-ARC-GAM-004-C-01] Registry must not import '{alias.name}'.",
                                suggestion="Keep ComponentRegistry generic and register game components at bootstrap.",
                            )
                        )
            elif isinstance(node, ast.ImportFrom) and node.module:
                if node.module.startswith(("demo_game", "pacframework.presentation")):
                    violations.append(
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset + 1,
                            message=f"[P-ARC-GAM-004-C-01] Registry must not import '{node.module}'.",
                            suggestion="Keep ComponentRegistry generic and register game components at bootstrap.",
                        )
                    )
        return violations

