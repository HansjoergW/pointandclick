"""Project-specific pytest-xdist registry fixture isolation rule (P-CDE-TST-001)."""

from __future__ import annotations

import ast
from pathlib import Path

from tools.ase_compliance.core.context import ASTContext
from tools.ase_compliance.core.rule import (
    ASTFileRule,
    CheckItem,
    RuleMetadata,
    Severity,
    Violation,
)

REGISTRY_BACKED_HELPERS: frozenset[str] = frozenset(
    {
        "create_drawable_element",
        "create_projected_drawing",
        "create_projected_movement_gizmo",
    }
)
REGISTRY_INIT_CALLS: frozenset[str] = frozenset(
    {
        "reset_canvas_projector_registries",
        "register_default_canvas_projectors",
    }
)
MODULE_SCOPES: frozenset[str] = frozenset({"module", "package", "session"})


def _get_called_name(*, call: ast.Call) -> str | None:
    """Return the unqualified function or method name invoked by an AST Call node."""
    if isinstance(call.func, ast.Name):
        return call.func.id
    if isinstance(call.func, ast.Attribute):
        return call.func.attr
    return None


def _has_registry_init_call(*, node: ast.AST) -> bool:
    """Return True if any AST call inside node invokes a registry init/reset function."""
    for child in ast.walk(node):
        if isinstance(child, ast.Call) and _get_called_name(call=child) in REGISTRY_INIT_CALLS:
            return True
    return False


def _is_pytest_fixture_decorator(*, decorator: ast.expr) -> bool:
    """Return True if decorator is @pytest.fixture or @fixture (bare or called)."""
    target = decorator.func if isinstance(decorator, ast.Call) else decorator
    if isinstance(target, ast.Attribute) and target.attr == "fixture":
        return True
    return isinstance(target, ast.Name) and target.id == "fixture"


def _is_autouse_or_module_fixture(*, func: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    """Return True if func is decorated as an autouse or module/package/session-scoped pytest fixture."""
    for dec in func.decorator_list:
        if not _is_pytest_fixture_decorator(decorator=dec) or not isinstance(dec, ast.Call):
            continue
        for kw in dec.keywords:
            if kw.arg == "autouse" and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                return True
            if kw.arg == "scope" and isinstance(kw.value, ast.Constant) and kw.value.value in MODULE_SCOPES:
                return True
    return False


def _collect_local_init_fixtures(*, tree: ast.AST) -> set[str]:
    """Return names of @pytest.fixture functions in tree that initialize/reset projector registries."""
    fixture_names: set[str] = set()
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        if any(_is_pytest_fixture_decorator(decorator=dec) for dec in node.decorator_list):
            if _has_registry_init_call(node=node):
                fixture_names.add(node.name)
    return fixture_names


def _func_arg_names(*, func: ast.FunctionDef | ast.AsyncFunctionDef) -> set[str]:
    """Return all positional and keyword-only parameter names of a function."""
    names = {arg.arg for arg in func.args.args}
    names.update(arg.arg for arg in func.args.kwonlyargs)
    return names


class RegistryFixtureIsolationRule(ASTFileRule):
    """Enforces self-contained registry initialization in pytest-xdist unit tests (P-CDE-TST-001)."""

    metadata = RuleMetadata(
        id="P-CDE-TST-001",
        title="Self-Contained Registry Fixtures for pytest-xdist Worker Isolation",
        description=(
            "Unit test modules invoking global-registry-backed canvas projector helpers must explicitly "
            "initialize or reset registries via an autouse/module fixture or per-test call."
        ),
        category="tests",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-CDE-TST-001-C-01",
                description=(
                    "Test files under tests/functional/ calling canvas projector helpers declare an "
                    "autouse/module fixture or explicit per-test registry reset/registration call."
                ),
                check_type="Static",
                reference="RegistryFixtureIsolationRule",
            ),
        ],
        rationale=(
            "Under pytest-xdist parallel workers, tests relying on collection-order side effects fail "
            "when executed in an isolated worker with an empty global projector registry."
        ),
        bad_example="def test_proj() -> None:\n    elem = create_drawable_element(...)  # relies on prior module",
        good_example=(
            "@pytest.fixture(autouse=True)\n"
            "def _ensure_projectors() -> None:\n"
            "    reset_canvas_projector_registries()"
        ),
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to pytest test modules under tests/functional/."""
        path_str = file_path.as_posix()
        return file_path.suffix == ".py" and "tests/functional/" in path_str and file_path.name.startswith("test_")

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Flag test functions invoking registry-backed helpers without explicit registry initialization."""
        for node in ast.walk(context.tree):
            if (
                isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                and _is_autouse_or_module_fixture(func=node)
                and _has_registry_init_call(node=node)
            ):
                return []

        local_init_fixtures = _collect_local_init_fixtures(tree=context.tree)
        module_has_any_init = _has_registry_init_call(node=context.tree)
        violations: list[Violation] = []

        for node in ast.walk(context.tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            helper_calls = [
                child
                for child in ast.walk(node)
                if isinstance(child, ast.Call) and _get_called_name(call=child) in REGISTRY_BACKED_HELPERS
            ]
            if not helper_calls:
                continue

            is_test_func = node.name.startswith("test_")
            if not is_test_func and module_has_any_init:
                continue

            if _has_registry_init_call(node=node):
                continue

            if _func_arg_names(func=node) & local_init_fixtures:
                continue

            first_call = helper_calls[0]
            helper_name = _get_called_name(call=first_call)
            violations.append(
                Violation(
                    rule_id=self.metadata.id,
                    file_path=context.file_path,
                    line=first_call.lineno,
                    column=first_call.col_offset,
                    severity=Severity.ERROR,
                    message=(
                        f"[P-CDE-TST-001-C-01] Function '{node.name}' calls '{helper_name}(...)' without an "
                        "autouse/module registry fixture or explicit reset_canvas_projector_registries()."
                    ),
                    suggestion=(
                        "Add '@pytest.fixture(autouse=True)' calling reset_canvas_projector_registries() "
                        "at module level for pytest-xdist worker isolation."
                    ),
                )
            )

        return violations
