"""Unit tests for DOC-AST-003 YamlFlowCoordinateRule."""

from __future__ import annotations

from pathlib import Path

from tools.ase_compliance.builtin_rules.docs.yaml_rules import YamlFlowCoordinateRule
from tools.ase_compliance.core.context import FileContext


def test_yaml_flow_coordinate_rule() -> None:
    """Block-style scalar coordinate items are flagged while compact flow [x, y] passes."""
    rule = YamlFlowCoordinateRule()
    assert rule.applies_to(file_path=Path("demo_game/assets/data/scenes/room.yaml"))
    assert not rule.applies_to(file_path=Path("pyproject.toml"))

    bad_yaml = "waypoints:\n  - 100\n  - 200\n"
    bad_ctx = FileContext(
        file_path=Path("demo_game/assets/data/scenes/room.yaml"),
        content=bad_yaml,
        lines=bad_yaml.splitlines(),
    )
    assert len(rule.check_text(context=bad_ctx)) == 2

    good_yaml = "waypoints:\n  - [100, 200]\n  - [300, 400]\n"
    good_ctx = FileContext(
        file_path=Path("demo_game/assets/data/scenes/room.yaml"),
        content=good_yaml,
        lines=good_yaml.splitlines(),
    )
    assert rule.check_text(context=good_ctx) == []
