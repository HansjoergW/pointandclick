"""Unit tests for CDE-PYT-013, CDE-PYT-021, and ARC-LAY-007 built-in code rules."""

from __future__ import annotations

import ast
from pathlib import Path

from tools.ase_compliance.builtin_rules.code.naming_rules import SemanticClassSuffixRule
from tools.ase_compliance.builtin_rules.code.signature_rules import AbstractInputCollectionsRule
from tools.ase_compliance.builtin_rules.code.ui_complexity import UiMethodDecompositionRule
from tools.ase_compliance.core.context import ASTContext, FileContext


def _make_ctx(*, code: str, file_path: str) -> ASTContext:
    """Create an ASTContext for testing code rules."""
    path = Path(file_path)
    fctx = FileContext(file_path=path, content=code, lines=code.splitlines())
    return ASTContext(file_context=fctx, tree=ast.parse(code, filename=file_path))


def test_abstract_input_collections_rule() -> None:
    """Public parameters annotated with list/dict/set are flagged while Sequence/Mapping pass."""
    rule = AbstractInputCollectionsRule()
    bad = _make_ctx(
        code="def run(*, items: list[str]) -> None:\n    pass\n",
        file_path="src/pacframework/core/mod.py",
    )
    assert len(rule.check_ast(context=bad)) == 1

    good = _make_ctx(
        code="from collections.abc import Sequence\ndef run(*, items: Sequence[str]) -> None:\n    pass\n",
        file_path="src/pacframework/core/mod.py",
    )
    assert rule.check_ast(context=good) == []


def test_ui_method_decomposition_rule() -> None:
    """UI methods exceeding configured statement limit are flagged."""
    rule = UiMethodDecompositionRule(config={"max_statements": 3, "max_branches": 2})
    assert rule.applies_to(file_path=Path("src/pacdesigner/app/view.py"))
    assert not rule.applies_to(file_path=Path("src/pacframework/core/model.py"))

    bad = _make_ctx(
        code="def on_draw(self) -> None:\n    a = 1\n    b = 2\n    c = 3\n    d = 4\n",
        file_path="src/pacdesigner/app/view.py",
    )
    assert len(rule.check_ast(context=bad)) == 1

    good = _make_ctx(
        code="def on_draw(self) -> None:\n    self._draw_bg()\n",
        file_path="src/pacdesigner/app/view.py",
    )
    assert rule.check_ast(context=good) == []


def test_semantic_class_suffix_rule() -> None:
    """Subclasses of EngineError and ASTFileRule must follow semantic naming suffixes."""
    rule = SemanticClassSuffixRule()
    bad = _make_ctx(
        code="class MissingScene(EngineError):\n    pass\n",
        file_path="src/pacframework/exceptions.py",
    )
    assert len(rule.check_ast(context=bad)) == 1

    good = _make_ctx(
        code="class MissingSceneError(EngineError):\n    pass\n",
        file_path="src/pacframework/exceptions.py",
    )
    assert rule.check_ast(context=good) == []
