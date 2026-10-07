"""Compliance tests for keyword-only argument invocations across the codebase."""

import ast
from pathlib import Path

import pytest

from tests.compliance.support.config_loader import KeywordOnlyConfig, get_keyword_only_config

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
SRC_DIR = PROJECT_ROOT / "src"


class PositionalCallChecker(ast.NodeVisitor):
    """AST visitor that detects positional arguments in non-whitelisted calls."""

    def __init__(self, file_path: Path, config: KeywordOnlyConfig):
        self.file_path = file_path
        self.config = config
        self.errors: list[str] = []

    def visit_Call(self, node: ast.Call) -> None:
        """Inspects Call node for positional arguments unless explicitly whitelisted."""
        if not node.args:
            self.generic_visit(node)
            return

        # Check if call is qualified by an allowed namespace (e.g. arcade.draw_*, logging.info, math.sin)
        if (
            isinstance(node.func, ast.Attribute)
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id in self.config.allowed_namespaces
        ):
            self.generic_visit(node)
            return

        func_name = ""
        if isinstance(node.func, ast.Name):
            func_name = node.func.id
        elif isinstance(node.func, ast.Attribute):
            func_name = node.func.attr

        # Check if constructor starts with an allowed prefix (e.g. 'Q' for PySide6 Qt classes)
        if func_name and func_name.startswith(self.config.allowed_constructor_prefixes):
            self.generic_visit(node)
            return

        # Check if whitelisted in builtins or methods
        if (
            func_name not in self.config.allowed_builtins
            and func_name not in self.config.allowed_methods
        ):
            self.errors.append(
                f"[CDE-PYT-007] {self.file_path}:{node.lineno} in call to '{func_name}'\n"
                f"  Problem: Call uses {len(node.args)} positional arg(s). Guideline mandates keyword-only calls.\n"
                f"  Fix: Pass arguments with explicit keyword names (e.g. {func_name}(arg_name=...)).\n"
                f"       If '{func_name}' is a third-party method (e.g. Arcade, PIL, Qt) without keyword support,\n"
                f"       add '{func_name}' to pyproject.toml under [tool.compliance.keyword_only_calls]."
            )

        self.generic_visit(node)


@pytest.mark.compliance(rule="CDE-PYT-007", check="CDE-PYT-007-C-02")
def test_all_calls_use_keyword_arguments() -> None:
    """Verifies that all function and method invocations in src/ use explicit keyword arguments."""
    all_errors: list[str] = []
    config = get_keyword_only_config()

    for py_file in SRC_DIR.rglob("*.py"):
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
            checker = PositionalCallChecker(
                file_path=py_file.relative_to(PROJECT_ROOT),
                config=config,
            )
            checker.visit(tree)
            all_errors.extend(checker.errors)
        except SyntaxError as e:
            all_errors.append(f"Syntax error in {py_file}: {e}")

    assert not all_errors, "Found positional call violations:\n\n" + "\n\n".join(all_errors[:50])
