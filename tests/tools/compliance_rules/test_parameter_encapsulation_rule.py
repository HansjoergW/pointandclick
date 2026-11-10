"""Unit tests for ParameterEncapsulationRule (CDE-PYT-008)."""

import ast
from pathlib import Path

from rules.compliance.code.parameter_encapsulation import ParameterEncapsulationRule
from tools.ase_compliance.core.config_loader import ParameterEncapsulationConfig

from tools.ase_compliance.core.context import ASTContext, FileContext


def test_parameter_encapsulation_detects_loose_coordinates():
    code = (
        "def render_box(*, x: float, y: float):\n"
        "    pass\n"
    )
    tree = ast.parse(code, filename="src/pacframework/test.py")
    file_ctx = FileContext(
        file_path=Path("src/pacframework/test.py"),
        content=code,
        lines=code.splitlines(),
    )
    ctx = ASTContext(file_context=file_ctx, tree=tree)

    config = ParameterEncapsulationConfig(excluded_function_names=set())
    rule = ParameterEncapsulationRule(config=config)
    violations = rule.check_ast(context=ctx)

    assert len(violations) == 1
    assert "[CDE-PYT-008-C-01]" in violations[0].message
