"""Unit tests for P-DES-ARC-006 (InspectorUndoCommandRule)."""

from __future__ import annotations

from pathlib import Path

from rules.compliance.designer.inspector_undo_command_rule import InspectorUndoCommandRule

from tools.ase_compliance.core.context import ASTContext
from tools.ase_compliance.core.registry import RuleRegistry


def test_inspector_undo_command_rule_metadata_and_namespace() -> None:
    """Verify P-DES-ARC-006 obeys the project-specific P- namespace contract."""
    registry = RuleRegistry()
    registry.register_rule_class(rule_cls=InspectorUndoCommandRule, is_builtin=False)

    rule = InspectorUndoCommandRule()
    assert rule.metadata.id == "P-DES-ARC-006"
    assert rule.metadata.category == "designer"
    assert [c.id for c in rule.metadata.checks] == [
        "P-DES-ARC-006-C-01",
        "P-DES-ARC-006-C-02",
    ]


def test_flags_raw_document_context_mutators_in_inspector(tmp_path: Path) -> None:
    """Flag raw update_*, add_*, delete_*, remove_*, move_* calls on DocumentContext in inspector modules."""
    rule = InspectorUndoCommandRule()
    bad_file = tmp_path / "src" / "pacdesigner" / "inspector" / "bad_inspector.py"
    bad_file.parent.mkdir(parents=True)
    bad_file.write_text(
        "class BadInspector:\n"
        "    def _commit(self) -> None:\n"
        "        self._context.update_drawing_properties(drawing_id='d1')\n"
        "        self._context.update_drawing_hotspot(drawing_id='d1')\n"
        "        context.delete_hotspot(hotspot_id='h1')\n"
        "        self.context.add_walkbox(walkbox=wb)\n",
        encoding="utf-8",
        newline="\n",
    )

    assert rule.applies_to(file_path=bad_file) is True
    ctx = ASTContext.from_file(path=bad_file)
    assert ctx is not None
    violations = rule.check_ast(context=ctx)
    assert len(violations) == 4
    assert all(v.rule_id == "P-DES-ARC-006" for v in violations)
    assert [v.line for v in violations] == [3, 4, 5, 6]
    assert all("P-DES-ARC-006-C-01" in v.message for v in violations)


def test_flags_direct_undo_stack_push_in_inspector(tmp_path: Path) -> None:
    """Flag direct .undo_stack.push(...) calls in inspector modules."""
    rule = InspectorUndoCommandRule()
    bad_file = tmp_path / "src" / "pacdesigner" / "inspector" / "bad_push.py"
    bad_file.parent.mkdir(parents=True)
    bad_file.write_text(
        "class BadPushInspector:\n"
        "    def _commit(self, cmd: object) -> None:\n"
        "        self._context.undo_stack.push(cmd)\n",
        encoding="utf-8",
        newline="\n",
    )

    ctx = ASTContext.from_file(path=bad_file)
    assert ctx is not None
    violations = rule.check_ast(context=ctx)
    assert len(violations) == 1
    assert violations[0].rule_id == "P-DES-ARC-006"
    assert violations[0].line == 3
    assert "P-DES-ARC-006-C-02" in violations[0].message


def test_accepts_push_command_and_ignores_outside_inspector(tmp_path: Path) -> None:
    """Accept context.push_command(command=...) and non-context mutators, and skip non-inspector files."""
    rule = InspectorUndoCommandRule()
    good_file = tmp_path / "src" / "pacdesigner" / "inspector" / "good_inspector.py"
    good_file.parent.mkdir(parents=True)
    good_file.write_text(
        "class GoodInspector:\n"
        "    def _commit(self, cmd: object) -> None:\n"
        "        self._context.push_command(command=cmd)\n"
        "        self._context.drawing_changed.emit('d1')\n"
        "        self._layout.add_widget(self._spin)\n"
        "        self._helper.update_preview()\n",
        encoding="utf-8",
        newline="\n",
    )

    ctx = ASTContext.from_file(path=good_file)
    assert ctx is not None
    assert rule.check_ast(context=ctx) == []

    outside_file = tmp_path / "src" / "pacdesigner" / "commands" / "drawing_commands.py"
    assert rule.applies_to(file_path=outside_file) is False
