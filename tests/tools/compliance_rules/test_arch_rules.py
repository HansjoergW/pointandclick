"""Unit tests for migrated architecture rules (P-ARC-LAY-002, P-ARC-LAY-011)."""

import ast
from pathlib import Path

from rules.compliance.architecture.game_isolation import FrameworkGameIsolationRule
from rules.compliance.architecture.reactive_encapsulation import ReactiveEncapsulationRule

from tools.ase_compliance.core.context import ASTContext, FileContext


def _make_ast_context(content: str, file_path: str = "src/pacframework/test_mod.py") -> ASTContext:
    f_path = Path(file_path)
    file_ctx = FileContext(file_path=f_path, content=content, lines=content.splitlines())
    tree = ast.parse(content, filename=file_path)
    return ASTContext(file_context=file_ctx, tree=tree)


def test_reactive_encapsulation_rule() -> None:
    rule = ReactiveEncapsulationRule()
    assert rule.applies_to(file_path=Path("src/pacframework/views/game_view.py"))
    assert not rule.applies_to(file_path=Path("src/pacframework/presentation/coordinators/scene_coordinator.py"))

    bad_ctx = _make_ast_context("ctx.scene_coordinator.change_scene('intro')")
    violations = rule.check_ast(context=bad_ctx)
    assert len(violations) == 1
    assert violations[0].rule_id == "P-ARC-LAY-011"

    good_ctx = _make_ast_context("event_bus.publish(SceneChangeEvent(scene_id='intro'))")
    assert not rule.check_ast(context=good_ctx)


def test_framework_game_isolation_rule() -> None:
    rule = FrameworkGameIsolationRule()
    assert rule.applies_to(file_path=Path("src/pacframework/core/engine.py"))
    assert not rule.applies_to(file_path=Path("demo_game/src/game/main.py"))

    bad_ctx1 = _make_ast_context("import demo_game.src.game.main")
    assert len(rule.check_ast(context=bad_ctx1)) == 1

    bad_ctx2 = _make_ast_context("from demo_game.assets import scenes")
    assert len(rule.check_ast(context=bad_ctx2)) == 1

    bad_ctx3 = _make_ast_context("DEFAULT_PATH = 'demo_game/assets/data'")
    assert len(rule.check_ast(context=bad_ctx3)) == 1

    good_ctx = _make_ast_context("from pacframework.core.engine.game_config import GameConfig")
    assert not rule.check_ast(context=good_ctx)
