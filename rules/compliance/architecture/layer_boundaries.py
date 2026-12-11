"""Project-specific architecture layer boundary rules (P-ARC-LAY-003, 004, 008, 010, 014)."""

from __future__ import annotations

import ast
from pathlib import Path

from tools.ase_compliance.core.context import ASTContext
from tools.ase_compliance.core.rule import (
    ASTFileRule,
    CheckItem,
    RuleMetadata,
    Severity,
    Violation,
)


def _iter_imported_modules(*, tree: ast.AST) -> list[tuple[int, int, str]]:
    """Return (line, col, module_name) tuples for all Import and ImportFrom nodes."""
    imports: list[tuple[int, int, str]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append((node.lineno, node.col_offset + 1, alias.name))
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.append((node.lineno, node.col_offset + 1, node.module))
    return imports


class GenericResourceLoadingRule(ASTFileRule):
    """Enforces generic resource loading without hardcoded game scene filenames in pacframework (P-ARC-LAY-003)."""

    metadata = RuleMetadata(
        id="P-ARC-LAY-003",
        title="Generic Resource Loading",
        description="Framework code in src/pacframework/ must not hardcode game-specific scene or asset filenames.",
        category="architecture",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-ARC-LAY-003-C-01",
                description="src/pacframework/ contains no hardcoded demo_game asset or room_*.yaml paths.",
                check_type="Static",
                reference="GenericResourceLoadingRule",
            ),
        ],
        rationale="The engine framework must load all scenes and assets declaratively from GameConfig.",
        bad_example='load_scene("assets/data/scenes/room_street.yaml")',
        good_example="load_scene(config.starting_scene)",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to Python modules under src/pacframework/."""
        norm = file_path.as_posix()
        return norm.endswith(".py") and ("src/pacframework/" in norm or norm.startswith("src/pacframework/"))

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Flag hardcoded game scene paths in pacframework."""
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                val = node.value.replace("\\", "/")
                if "assets/data/scenes/room_" in val or "demo_game/assets/" in val:
                    violations.append(
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset + 1,
                            message=f"[P-ARC-LAY-003-C-01] Hardcoded game resource path '{node.value}' in framework.",
                            suggestion="Resolve resource paths dynamically via AssetConfig / GameConfig.",
                        )
                    )
        return violations


class ModelEntityRendererSeparationRule(ASTFileRule):
    """Enforces separation between core scene models/entities and Arcade/rendering layers (P-ARC-LAY-004)."""

    metadata = RuleMetadata(
        id="P-ARC-LAY-004",
        title="Separation of Model, Entity, Drawable, and Renderer",
        description="Core scene models and entities under src/pacframework/core/scene/ must not import Arcade or rendering.",
        category="architecture",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-ARC-LAY-004-C-01",
                description="src/pacframework/core/scene/ does not import arcade or pacframework.rendering.",
                check_type="Static",
                reference="ModelEntityRendererSeparationRule",
            ),
        ],
        rationale="Headless data models and entities must remain decoupled from OpenGL/Arcade rendering.",
        bad_example="import arcade  # inside src/pacframework/core/scene/models.py",
        good_example="from pacframework.core.navigation.geometry import Point",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to Python modules under src/pacframework/core/scene/."""
        norm = file_path.as_posix()
        return norm.endswith(".py") and ("src/pacframework/core/scene/" in norm or norm.startswith("src/pacframework/core/scene/"))

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Flag arcade or rendering imports inside core/scene/."""
        violations: list[Violation] = []
        for line, col, mod in _iter_imported_modules(tree=context.tree):
            if mod == "arcade" or mod.startswith(("arcade.", "pacframework.rendering", "pacframework.presentation")):
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=line,
                        column=col,
                        message=f"[P-ARC-LAY-004-C-01] Core scene module must not import '{mod}'.",
                        suggestion="Keep rendering and Arcade dependencies in presentation/rendering layers.",
                    )
                )
        return violations


class CliLayerDecouplingRule(ASTFileRule):
    """Enforces that core and presentation layers never import CLI frameworks or paccli (P-ARC-LAY-008)."""

    metadata = RuleMetadata(
        id="P-ARC-LAY-008",
        title="CLI Layer Decoupling",
        description="Core and presentation layers must never import click, paccli, or pacframework.cli.",
        category="architecture",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-ARC-LAY-008-C-01",
                description="src/pacframework/core/ and presentation/ do not import click or CLI packages.",
                check_type="Static",
                reference="CliLayerDecouplingRule",
            ),
        ],
        rationale="Runtime engine execution must not depend on developer CLI tooling.",
        bad_example="import click  # inside src/pacframework/core/",
        good_example="Keep all CLI commands inside src/paccli/ or src/pacframework/cli/.",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to core and presentation modules under src/pacframework/."""
        norm = file_path.as_posix()
        return norm.endswith(".py") and (
            "src/pacframework/core/" in norm or "src/pacframework/presentation/" in norm
        )

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Flag CLI imports in core/presentation."""
        violations: list[Violation] = []
        for line, col, mod in _iter_imported_modules(tree=context.tree):
            if mod == "click" or mod.startswith(("click.", "paccli", "pacframework.cli")):
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=line,
                        column=col,
                        message=f"[P-ARC-LAY-008-C-01] Engine runtime module must not import CLI package '{mod}'.",
                        suggestion="Move CLI interactions to src/paccli/.",
                    )
                )
        return violations


class CoreEventLocalizationRule(ASTFileRule):
    """Enforces that framework domain events are defined under core/events/ (P-ARC-LAY-010)."""

    metadata = RuleMetadata(
        id="P-ARC-LAY-010",
        title="Localization of Framework Events in Core",
        description="All framework Event dataclasses/subclasses must reside under src/pacframework/core/events/.",
        category="architecture",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-ARC-LAY-010-C-01",
                description="Event subclasses in src/pacframework/ are defined strictly inside core/events/.",
                check_type="Static",
                reference="CoreEventLocalizationRule",
            ),
        ],
        rationale="Centralizing Event definitions in core/events/ prevents circular imports between subsystems.",
        bad_example="class CustomRequestedEvent(BaseEvent): ...  # inside presentation/",
        good_example="Define events in src/pacframework/core/events/ and subscribe via EventBus.",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to src/pacframework/ modules outside core/events/."""
        norm = file_path.as_posix()
        return (
            norm.endswith(".py")
            and ("src/pacframework/" in norm or norm.startswith("src/pacframework/"))
            and "src/pacframework/core/events/" not in norm
        )

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Flag Event subclasses defined outside core/events/."""
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if not isinstance(node, ast.ClassDef):
                continue
            base_names = {
                b.id if isinstance(b, ast.Name) else b.attr
                for b in node.bases
                if isinstance(b, (ast.Name, ast.Attribute))
            }
            if "BaseEvent" in base_names or "DomainEvent" in base_names:
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset + 1,
                        message=f"[P-ARC-LAY-010-C-01] Event '{node.name}' must be defined in src/pacframework/core/events/.",
                        suggestion="Move this event definition to src/pacframework/core/events/.",
                    )
                )
        return violations


class BidirectionalIsolationRule(ASTFileRule):
    """Enforces downward-only dependency flow: core/ never imports presentation/ or builder/ (P-ARC-LAY-014)."""

    metadata = RuleMetadata(
        id="P-ARC-LAY-014",
        title="Bidirectional Dependency Isolation",
        description="src/pacframework/core/ must never import presentation, rendering, or builder layers.",
        category="architecture",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-ARC-LAY-014-C-01",
                description="src/pacframework/core/ has zero imports from presentation, rendering, or builder.",
                check_type="Static",
                reference="BidirectionalIsolationRule",
            ),
        ],
        rationale="Downward-only dependency flow eliminates bidirectional coupling and circular imports.",
        bad_example="from pacframework.presentation.views import PACGameplayView  # inside core/",
        good_example="Publish a domain event from core/ and handle it in presentation/coordinators/.",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to Python modules under src/pacframework/core/."""
        norm = file_path.as_posix()
        return norm.endswith(".py") and ("src/pacframework/core/" in norm or norm.startswith("src/pacframework/core/"))

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Flag upward imports from core/ to presentation/rendering/builder."""
        forbidden = ("pacframework.presentation", "pacframework.rendering", "pacframework.builder")
        violations: list[Violation] = []
        for line, col, mod in _iter_imported_modules(tree=context.tree):
            if mod.startswith(forbidden):
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=line,
                        column=col,
                        message=f"[P-ARC-LAY-014-C-01] Core module must not import upward package '{mod}'.",
                        suggestion="Invert dependency via protocols or EventBus events.",
                    )
                )
        return violations
