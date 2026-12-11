"""Unit tests for the P-CDE-E2E-007 E2E fidelity compliance rule."""

from __future__ import annotations

from pathlib import Path

from rules.compliance.code.e2e_fidelity_rules import E2EFidelityRule

from tools.ase_compliance.core.context import ASTContext
from tools.ase_compliance.core.registry import RuleRegistry


def _write_e2e_file(*, tmp_path: Path, rel_path: str, content: str) -> Path:
    """Create a synthetic E2E python file under tmp_path."""
    target = tmp_path / rel_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8", newline="\n")
    return target


def test_e2e_fidelity_rule_metadata_and_namespace_registration() -> None:
    """Verify P-CDE-E2E-007 registers cleanly as a project rule with P- prefixed checks."""
    registry = RuleRegistry()
    registry.register_rule_class(rule_cls=E2EFidelityRule, is_builtin=False)

    rule = E2EFidelityRule()
    assert rule.metadata.id == "P-CDE-E2E-007"
    assert rule.metadata.category == "tests"
    check_ids = [item.id for item in rule.metadata.checks]
    assert check_ids == [
        "P-CDE-E2E-007-C-001",
        "P-CDE-E2E-007-C-002",
        "P-CDE-E2E-007-C-003",
    ]


def test_e2e_fidelity_detects_backend_command_and_undo_bypasses(tmp_path: Path) -> None:
    """Verify C-001 flags push_command() and undo_stack.undo()/redo()."""
    rule = E2EFidelityRule()
    bad_file = _write_e2e_file(
        tmp_path=tmp_path,
        rel_path="tests/functional/e2e/pacdesigner/test_bad_undo.py",
        content=(
            "def test_bad(ctx):\n    ctx.push_command(cmd)\n    ctx.undo_stack.undo()\n    ctx.undo_stack.redo()\n"
        ),
    )

    assert rule.applies_to(file_path=bad_file) is True
    ctx = ASTContext.from_file(path=bad_file)
    assert ctx is not None
    violations = rule.check_ast(context=ctx)
    assert len(violations) == 3
    assert all(v.rule_id == "P-CDE-E2E-007" for v in violations)
    assert all("P-CDE-E2E-007-C-001" in v.message for v in violations)


def test_e2e_fidelity_detects_private_handler_and_state_mutations(tmp_path: Path) -> None:
    """Verify C-002 flags private handlers, manipulator access, eventFilter, _set_dirty, and _preview_config."""
    rule = E2EFidelityRule()
    bad_file = _write_e2e_file(
        tmp_path=tmp_path,
        rel_path="tests/functional/e2e/pacdesigner/support/bad_driver.py",
        content=(
            "class BadDriver:\n"
            "    def mutate(self, win, insp, canvas, doc):\n"
            "        insp._on_add_component()\n"
            "        win._create_scenery_hotspot()\n"
            "        win._delete_drawing()\n"
            "        win._add_layer()\n"
            "        win._prompt_add_drawing()\n"
            "        canvas._manipulator._selected_indices.add(0)\n"
            "        win._undo_filter.eventFilter(insp, ev)\n"
            "        doc._set_dirty(True)\n"
            "        win._preview_config = cfg\n"
        ),
    )

    assert rule.applies_to(file_path=bad_file) is True
    ctx = ASTContext.from_file(path=bad_file)
    assert ctx is not None
    violations = rule.check_ast(context=ctx)
    assert len(violations) == 9
    assert all("P-CDE-E2E-007-C-002" in v.message for v in violations)


def test_e2e_fidelity_detects_framework_runtime_bypasses(tmp_path: Path) -> None:
    """Verify C-003 flags direct Ink, registry, inventory UI, and dialog trigger bypasses."""
    rule = E2EFidelityRule()
    bad_file = _write_e2e_file(
        tmp_path=tmp_path,
        rel_path="tests/functional/e2e/pacframework/support/bad_fw_driver.py",
        content=(
            "def bypass(ctx, view, ui):\n"
            "    ctx.story.choose_choice_index(0)\n"
            "    ctx.ink_event_registry.dispatch('evt')\n"
            "    ctx.hotspot_action_registry.dispatch('hs')\n"
            "    ui.inventory_ui.select_item('item.key')\n"
            "    view.trigger_dialog_or_knot('start')\n"
        ),
    )

    ctx = ASTContext.from_file(path=bad_file)
    assert ctx is not None
    violations = rule.check_ast(context=ctx)
    assert len(violations) == 5
    assert all("P-CDE-E2E-007-C-003" in v.message for v in violations)


def test_e2e_fidelity_respects_allowlist_and_ignores_non_e2e_paths(tmp_path: Path) -> None:
    """Verify allowlisted files and non-E2E files are skipped by applies_to()."""
    rule = E2EFidelityRule(
        config={
            "allowlist": [
                "tests/functional/e2e/pacdesigner/test_legacy.py",
            ]
        }
    )
    allowlisted = _write_e2e_file(
        tmp_path=tmp_path,
        rel_path="tests/functional/e2e/pacdesigner/test_legacy.py",
        content="ctx.undo_stack.undo()\n",
    )
    non_e2e = _write_e2e_file(
        tmp_path=tmp_path,
        rel_path="tests/functional/unit/test_unit.py",
        content="ctx.undo_stack.undo()\n",
    )

    assert rule.applies_to(file_path=allowlisted) is False
    assert rule.applies_to(file_path=non_e2e) is False


def test_e2e_fidelity_allows_clean_ui_driven_e2e_and_cutscene_editor_suite(tmp_path: Path) -> None:
    """Verify zero false positives on UI-driven E2E code and live test_e2e_cutscene_editor.py."""
    rule = E2EFidelityRule()
    clean_file = _write_e2e_file(
        tmp_path=tmp_path,
        rel_path="tests/functional/e2e/pacdesigner/test_clean.py",
        content=(
            "def test_clean(designer_driver):\n"
            "    designer_driver.step('Step 1: Undo via action')\n"
            "    designer_driver.undo()\n"
            "    designer_driver.redo()\n"
        ),
    )
    clean_ctx = ASTContext.from_file(path=clean_file)
    assert clean_ctx is not None
    assert rule.check_ast(context=clean_ctx) == []

    cutscene_e2e = Path("tests/functional/e2e/pacdesigner/test_e2e_cutscene_editor.py")
    if cutscene_e2e.exists():
        assert rule.applies_to(file_path=cutscene_e2e) is True
        cutscene_ctx = ASTContext.from_file(path=cutscene_e2e)
        assert cutscene_ctx is not None
        assert rule.check_ast(context=cutscene_ctx) == []
