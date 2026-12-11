"""Unit tests for pacframework E2E compliance rules (CDE-FW-E2E)."""

from __future__ import annotations

import ast
from pathlib import Path

from rules.compliance.framework.e2e_rules import FrameworkE2ETestingRule

from tools.ase_compliance.core.context import ASTContext, FileContext


def _make_ast_context(*, path_str: str, snippet: str) -> ASTContext:
    path = Path(path_str)
    file_ctx = FileContext(file_path=path, content=snippet, lines=snippet.splitlines())
    tree = ast.parse(snippet, filename=str(path))
    return ASTContext(file_context=file_ctx, tree=tree)


def test_framework_e2e_rule_applies_only_to_pacframework_e2e_tests() -> None:
    rule = FrameworkE2ETestingRule()
    assert rule.applies_to(file_path=Path("tests/functional/e2e/pacframework/test_e2e_fw_walk.py")) is True
    assert rule.applies_to(file_path=Path("tests/functional/e2e/pacframework/support/gameplay_driver.py")) is False
    assert rule.applies_to(file_path=Path("tests/functional/e2e/pacdesigner/test_e2e_walkbox.py")) is False


def test_framework_e2e_rule_clean_passes() -> None:
    rule = FrameworkE2ETestingRule()
    snippet = """
import pytest

@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-001")
def test_walk_and_interact(gameplay_driver):
    gameplay_driver.step("Step 1: Click hotspot")
    gameplay_driver.click_hotspot(hotspot_id="npc_character")
    gameplay_driver.advance_until(predicate=lambda d: d.is_dialog_active)
"""
    context = _make_ast_context(
        path_str="tests/functional/e2e/pacframework/test_e2e_fw_walk.py",
        snippet=snippet,
    )
    assert not rule.check_ast(context=context)


def test_framework_e2e_rule_detects_all_violations() -> None:
    rule = FrameworkE2ETestingRule()
    snippet = """
import arcade
import time

def test_bad_e2e(view):
    win = arcade.Window(visible=False)
    time.sleep(0.5)
    path = "demo_game/assets/data/scenes/room_street.yaml"
    view.scene_section.on_mouse_press(100, 100, 1, 0)
    view.on_update(2.0)
"""
    context = _make_ast_context(
        path_str="tests/functional/e2e/pacframework/test_e2e_fw_walk.py",
        snippet=snippet,
    )
    violations = rule.check_ast(context=context)
    rule_ids = {v.rule_id for v in violations}
    messages = [v.message for v in violations]
    assert "P-CDE-FW-E2E-001" in rule_ids
    assert "P-CDE-FW-E2E-002" in rule_ids
    assert "P-CDE-FW-E2E-003" in rule_ids
    assert "P-CDE-FW-E2E-004" in rule_ids
    assert any("arcade" in m for m in messages)
    assert any("time.sleep" in m for m in messages)
    assert any("scene_section" in m for m in messages)
    assert any("on_update" in m for m in messages)
    assert any("no driver.step" in m for m in messages)
    assert any("missing @pytest.mark.e2e" in m for m in messages)
    assert any("missing @pytest.mark.usecase" in m for m in messages)
    assert any("demo_game" in m for m in messages)
