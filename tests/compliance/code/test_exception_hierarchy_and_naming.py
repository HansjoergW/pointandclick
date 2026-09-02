"""Compliance tests for CDE-PYT-011 and CDE-PYT-012."""

import ast
import importlib
import inspect
from pathlib import Path

import pytest

from pacframework.exceptions import EngineError

PROJECT_ROOT = Path(__file__).resolve().parents[3]
EXCEPTIONS_FILE = PROJECT_ROOT / "src" / "pacframework" / "exceptions.py"


@pytest.mark.compliance(rule="CDE-PYT-011", check="CDE-PYT-011-C-01")
def test_custom_exceptions_naming_and_inheritance() -> None:
    """Verifies that all custom exceptions defined in pacframework.exceptions end with Error and inherit EngineError."""
    module = importlib.import_module("pacframework.exceptions")
    classes = inspect.getmembers(module, inspect.isclass)

    violations: list[str] = []
    for name, cls in classes:
        # Only inspect classes defined inside pacframework.exceptions module
        if cls.__module__ != "pacframework.exceptions":
            continue

        if not name.endswith("Error"):
            violations.append(f"Class '{name}' does not end with 'Error' suffix.")

        if not issubclass(cls, EngineError):
            violations.append(f"Class '{name}' does not inherit from 'EngineError'.")

    assert not violations, "Exception naming/hierarchy violations:\n" + "\n".join(violations)
