"""Unit tests for P-CDE-TST-001 (RegistryFixtureIsolationRule)."""

from __future__ import annotations

from pathlib import Path

from rules.compliance.framework.registry_fixture_rule import RegistryFixtureIsolationRule

from tools.ase_compliance.core.context import ASTContext
from tools.ase_compliance.core.registry import RuleRegistry


def test_registry_fixture_rule_metadata_and_namespace() -> None:
    """Verify P-CDE-TST-001 obeys the project-specific P- namespace contract."""
    registry = RuleRegistry()
    registry.register_rule_class(rule_cls=RegistryFixtureIsolationRule, is_builtin=False)

    rule = RegistryFixtureIsolationRule()
    assert rule.metadata.id == "P-CDE-TST-001"
    assert rule.metadata.category == "tests"
    assert [c.id for c in rule.metadata.checks] == ["P-CDE-TST-001-C-01"]


def test_registry_fixture_rule_flags_unisolated_helper_call(tmp_path: Path) -> None:
    """Flag test function calling create_drawable_element without registry initialization."""
    rule = RegistryFixtureIsolationRule()
    bad_file = tmp_path / "tests" / "functional" / "unit" / "test_drawable.py"
    bad_file.parent.mkdir(parents=True)
    bad_file.write_text(
        "from pacdesigner.canvaspane.projection.drawable_projection import create_drawable_element\n"
        "\n"
        "def test_static_drawable() -> None:\n"
        "    elem = create_drawable_element(drawing=None)\n"
        "    assert elem is not None\n",
        encoding="utf-8",
        newline="\n",
    )

    assert rule.applies_to(file_path=bad_file) is True
    ctx = ASTContext.from_file(path=bad_file)
    assert ctx is not None
    violations = rule.check_ast(context=ctx)
    assert len(violations) == 1
    assert violations[0].rule_id == "P-CDE-TST-001"
    assert violations[0].line == 4
    assert "P-CDE-TST-001-C-01" in violations[0].message


def test_registry_fixture_rule_accepts_autouse_fixture(tmp_path: Path) -> None:
    """Accept test module with @pytest.fixture(autouse=True) calling reset_canvas_projector_registries."""
    rule = RegistryFixtureIsolationRule()
    good_file = tmp_path / "tests" / "functional" / "unit" / "test_drawable_ok.py"
    good_file.parent.mkdir(parents=True)
    good_file.write_text(
        "import pytest\n"
        "from pacdesigner.canvaspane.registries import reset_canvas_projector_registries\n"
        "\n"
        "@pytest.fixture(autouse=True)\n"
        "def _ensure_projectors() -> None:\n"
        "    reset_canvas_projector_registries()\n"
        "\n"
        "def test_static_drawable() -> None:\n"
        "    create_drawable_element(drawing=None)\n",
        encoding="utf-8",
        newline="\n",
    )

    ctx = ASTContext.from_file(path=good_file)
    assert ctx is not None
    assert rule.check_ast(context=ctx) == []


def test_registry_fixture_rule_accepts_module_scoped_fixture_and_explicit_call(tmp_path: Path) -> None:
    """Accept module-scoped fixture or explicit per-test registration call."""
    rule = RegistryFixtureIsolationRule()
    module_fixture_file = tmp_path / "tests" / "functional" / "unit" / "test_module_scope.py"
    module_fixture_file.parent.mkdir(parents=True)
    module_fixture_file.write_text(
        "import pytest\n"
        "\n"
        "@pytest.fixture(scope='module')\n"
        "def _setup_projectors() -> None:\n"
        "    register_default_canvas_projectors()\n"
        "\n"
        "def test_projected_drawing() -> None:\n"
        "    create_projected_drawing(model=None)\n",
        encoding="utf-8",
        newline="\n",
    )
    mod_ctx = ASTContext.from_file(path=module_fixture_file)
    assert mod_ctx is not None
    assert rule.check_ast(context=mod_ctx) == []

    inline_call_file = tmp_path / "tests" / "functional" / "unit" / "test_inline_init.py"
    inline_call_file.write_text(
        "def test_movement_gizmo() -> None:\n"
        "    reset_canvas_projector_registries()\n"
        "    create_projected_movement_gizmo(model=None)\n",
        encoding="utf-8",
        newline="\n",
    )
    inline_ctx = ASTContext.from_file(path=inline_call_file)
    assert inline_ctx is not None
    assert rule.check_ast(context=inline_ctx) == []


def test_registry_fixture_rule_ignores_non_test_files(tmp_path: Path) -> None:
    """Verify applies_to skips non-test files and paths outside tests/functional/."""
    rule = RegistryFixtureIsolationRule()
    helper_file = tmp_path / "tests" / "functional" / "unit" / "conftest.py"
    src_file = tmp_path / "src" / "pacdesigner" / "test_like.py"
    assert rule.applies_to(file_path=helper_file) is False
    assert rule.applies_to(file_path=src_file) is False
