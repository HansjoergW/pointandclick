"""Unit tests for CDE-TST-007 TestResourceIsolationRule."""

from __future__ import annotations

import ast
from pathlib import Path

from tools.ase_compliance.builtin_rules.tests.test_isolation import TestResourceIsolationRule
from tools.ase_compliance.core.context import ASTContext, FileContext


def _make_ctx(*, code: str, file_path: str = "tests/functional/e2e/pacdesigner/test_demo.py") -> ASTContext:
    """Create an ASTContext for testing TestResourceIsolationRule."""
    path = Path(file_path)
    fctx = FileContext(file_path=path, content=code, lines=code.splitlines())
    return ASTContext(file_context=fctx, tree=ast.parse(code, filename=file_path))


def test_resource_isolation_flags_demo_game_and_localtools() -> None:
    """External demo_game imports and resource path strings are flagged."""
    rule = TestResourceIsolationRule()
    assert rule.applies_to(file_path=Path("tests/functional/unit/test_scene.py"))
    assert not rule.applies_to(file_path=Path("tests/tools/test_cli.py"))

    bad_code = (
        "from demo_game.src.game import main\n"
        'SCENE = "demo_game/assets/data/scenes/room_street.yaml"\n'
        'LPC_DIR = "localtools/lpc-spritesheets"\n'
    )
    violations = rule.check_ast(context=_make_ctx(code=bad_code))
    assert len(violations) == 3
    assert any("CDE-TST-007-C-01" in v.message for v in violations)
    assert any("CDE-TST-007-C-02" in v.message for v in violations)


def test_resource_isolation_allows_synthetic_sandbox_paths() -> None:
    """Synthetic relative paths inside tmp_path or tests/functional/ pass cleanly."""
    rule = TestResourceIsolationRule()
    good_code = (
        "from pathlib import Path\n"
        'scene_path = tmp_path / "assets/data/scenes/room_test.yaml"\n'
        'bg_path = "assets/backgrounds/room_test.png"\n'
    )
    assert rule.check_ast(context=_make_ctx(code=good_code)) == []
