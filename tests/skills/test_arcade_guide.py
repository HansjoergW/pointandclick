"""Tests for the inspect_arcade CLI introspection tool and arcade-guide skill integrity."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

# Dynamically import inspect_arcade from .agents/skills/arcade-guide/scripts/
SCRIPT_PATH = Path(".agents/skills/arcade-guide/scripts/inspect_arcade.py").resolve()
assert SCRIPT_PATH.exists(), f"inspect_arcade.py not found at {SCRIPT_PATH}"

spec = importlib.util.spec_from_file_location("inspect_arcade", SCRIPT_PATH)
assert spec is not None
assert spec.loader is not None
inspect_arcade = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inspect_arcade)


def test_resolve_symbol_valid_function() -> None:
    """Verify that a standard arcade function resolves correctly."""
    obj, name, parent = inspect_arcade.resolve_symbol(symbol_path="arcade.draw_rect_filled")
    assert callable(obj)
    assert name == "draw_rect_filled"
    assert parent.__name__ == "arcade"


def test_resolve_symbol_nested_class() -> None:
    """Verify that a nested class like Camera2D resolves correctly."""
    obj, name, parent = inspect_arcade.resolve_symbol(symbol_path="arcade.camera.Camera2D")
    assert isinstance(obj, type)
    assert name == "Camera2D"
    assert "camera" in parent.__name__


def test_resolve_symbol_empty_raises() -> None:
    """Verify that empty symbol paths raise ValueError."""
    with pytest.raises(ValueError, match="Symbol path cannot be empty"):
        inspect_arcade.resolve_symbol(symbol_path="   ")


def test_inspect_symbol_signature_and_types() -> None:
    """Verify that inspect_symbol generates signature, parameter list, and type annotations."""
    report = inspect_arcade.inspect_symbol(symbol_path="arcade.draw_rect_filled")
    assert "SYMBOL: arcade.draw_rect_filled" in report
    assert "TYPE:   function/callable" in report
    assert "draw_rect_filled(rect" in report
    assert "rect" in report
    assert "Rect" in report


def test_inspect_symbol_doc_and_source() -> None:
    """Verify that --doc and --source provide the expected contents."""
    report_doc = inspect_arcade.inspect_symbol(symbol_path="arcade.draw_rect_filled", show_doc=True)
    assert "DOCSTRING (FULL):" in report_doc
    assert "The rectangle to draw" in report_doc

    report_source = inspect_arcade.inspect_symbol(symbol_path="arcade.draw_rect_filled", show_source=True)
    assert "SOURCE CODE:" in report_source
    assert "def draw_rect_filled(" in report_source


def test_inspect_symbol_list_members() -> None:
    """Verify that list_members lists public attributes/classes of a module."""
    report = inspect_arcade.inspect_symbol(symbol_path="arcade.types", list_members=True)
    assert "PUBLIC MEMBERS:" in report
    assert "Rect" in report
    assert "Point2" in report or "Color" in report or "LRBT" in report
