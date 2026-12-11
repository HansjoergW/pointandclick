"""Unit tests for WP4 project architecture, game, narrative, and asset rules."""

from __future__ import annotations

import ast
from pathlib import Path

from rules.compliance.architecture.layer_boundaries import (
    BidirectionalIsolationRule,
    CliLayerDecouplingRule,
    CoreEventLocalizationRule,
    GenericResourceLoadingRule,
    ModelEntityRendererSeparationRule,
)
from rules.compliance.game.asset_rules import ResourceDirectoryOrganizationRule
from rules.compliance.game.game_and_designer_rules import (
    ComponentRegistryPatternRule,
    ViewSectionModularityRule,
    WalkToPointTransitionRule,
)
from rules.compliance.game.narrative_rules import HotspotActionRoutingRule, InkKnotValidationRule

from tools.ase_compliance.core.context import ASTContext, FileContext, ProjectContext


def _ctx(*, code: str, file_path: str) -> ASTContext:
    """Build an ASTContext for testing project rules."""
    path = Path(file_path)
    fctx = FileContext(file_path=path, content=code, lines=code.splitlines())
    return ASTContext(file_context=fctx, tree=ast.parse(code, filename=file_path))


def test_architecture_layer_boundary_rules() -> None:
    """Verify P-ARC-LAY-003, 004, 008, 010, and 014."""
    assert (
        len(
            GenericResourceLoadingRule().check_ast(
                context=_ctx(
                    code='SCENE = "assets/data/scenes/room_street.yaml"\n',
                    file_path="src/pacframework/core/scene/loader.py",
                )
            )
        )
        == 1
    )
    assert (
        len(
            ModelEntityRendererSeparationRule().check_ast(
                context=_ctx(
                    code="import arcade\n",
                    file_path="src/pacframework/core/scene/models.py",
                )
            )
        )
        == 1
    )
    assert (
        len(
            CliLayerDecouplingRule().check_ast(
                context=_ctx(
                    code="import click\n",
                    file_path="src/pacframework/core/engine/config.py",
                )
            )
        )
        == 1
    )
    assert (
        len(
            CoreEventLocalizationRule().check_ast(
                context=_ctx(
                    code="class CustomEvent(BaseEvent):\n    pass\n",
                    file_path="src/pacframework/presentation/views/gameplay.py",
                )
            )
        )
        == 1
    )
    assert (
        len(
            BidirectionalIsolationRule().check_ast(
                context=_ctx(
                    code="from pacframework.presentation.views import gameplay_view\n",
                    file_path="src/pacframework/core/scene/scene_manager.py",
                )
            )
        )
        == 1
    )


def test_game_narrative_and_asset_rules(tmp_path: Path) -> None:
    """Verify P-ARC-GAM-002..004, P-CDE-INK-002..003, and P-DOC-AST-002."""
    assert (
        len(
            WalkToPointTransitionRule().check_ast(
                context=_ctx(
                    code="window.show_view(other_view)\n",
                    file_path="demo_game/src/game/scenes.py",
                )
            )
        )
        == 1
    )
    assert (
        len(
            ViewSectionModularityRule().check_ast(
                context=_ctx(
                    code="from arcade.gui import UIManager\n",
                    file_path="src/pacframework/presentation/views/gameplay_view.py",
                )
            )
        )
        == 1
    )
    assert (
        len(
            ComponentRegistryPatternRule().check_ast(
                context=_ctx(
                    code="from demo_game import custom\n",
                    file_path="src/pacframework/core/registries/registry.py",
                )
            )
        )
        == 1
    )
    assert (
        len(
            HotspotActionRoutingRule().check_ast(
                context=_ctx(
                    code="import bink\n",
                    file_path="demo_game/src/game/hotspots.py",
                )
            )
        )
        == 1
    )

    story_dir = tmp_path / "demo_game" / "assets" / "story"
    story_dir.mkdir(parents=True)
    (story_dir / "bad.json").write_text("{not valid", encoding="utf-8", newline="\n")
    (tmp_path / "demo_game" / "assets" / "stray_dir").mkdir()
    pctx = ProjectContext(workspace_root=tmp_path, all_files=[])
    assert len(InkKnotValidationRule().check_project(context=pctx)) == 1
    assert len(ResourceDirectoryOrganizationRule().check_project(context=pctx)) == 1
