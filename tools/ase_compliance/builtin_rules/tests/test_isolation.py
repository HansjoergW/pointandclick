"""Rule CDE-TST-007: Generic test resource isolation enforcement."""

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

DEFAULT_TEST_ROOTS: tuple[str, ...] = ("tests/functional",)
DEFAULT_FORBIDDEN_PREFIXES: tuple[str, ...] = ("demo_game", "localtools")
DEFAULT_ALLOWED_RESOURCE_ROOTS: tuple[str, ...] = ("tests/functional", "tests/support")


def _contains_forbidden_path(
    *,
    value: str,
    forbidden_prefixes: tuple[str, ...],
    allowed_roots: tuple[str, ...],
) -> str | None:
    """Return matching forbidden prefix if value references an external resource path."""
    normalized = value.replace("\\", "/").lstrip("./")
    if any(normalized == root or normalized.startswith(f"{root}/") for root in allowed_roots):
        return None
    for prefix in forbidden_prefixes:
        if normalized == prefix or normalized.startswith(f"{prefix}/") or f"/{prefix}/" in normalized:
            return prefix
    return None


class TestResourceIsolationRule(ASTFileRule):
    """Enforces that functional tests only define or reference isolated test resources (CDE-TST-007)."""

    __test__ = False

    metadata = RuleMetadata(
        id="CDE-TST-007",
        title="Test Resource Isolation",
        description=(
            "Functional, unit, integration, and E2E tests must define or generate their own isolated "
            "resources under tests/functional/ or tmp_path and must not reference application or tool directories."
        ),
        category="tests",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-TST-007-C-01",
                description=(
                    "Tests under tests/functional/ do not import from forbidden external packages (e.g. demo_game)."
                ),
                check_type="Static",
                reference="TestResourceIsolationRule",
            ),
            CheckItem(
                id="CDE-TST-007-C-02",
                description=(
                    "Tests under tests/functional/ do not reference external resource paths "
                    "(e.g. demo_game/, localtools/)."
                ),
                check_type="Static",
                reference="TestResourceIsolationRule",
            ),
        ],
        rationale="Tests coupled to demo_game or external asset directories break when game content evolves.",
        bad_example='scene_path = REPO_ROOT / "demo_game/assets/data/scenes/room_street.yaml"',
        good_example='scene_path = tmp_path / "assets/data/scenes/room_test.yaml"',
    )

    def _get_test_roots(self) -> tuple[str, ...]:
        raw = self.config.get("test_roots")
        if isinstance(raw, list) and all(isinstance(x, str) for x in raw):
            return tuple(x.rstrip("/") for x in raw)
        return DEFAULT_TEST_ROOTS

    def _get_forbidden_prefixes(self) -> tuple[str, ...]:
        raw = self.config.get("forbidden_prefixes")
        if isinstance(raw, list) and all(isinstance(x, str) for x in raw):
            return tuple(x.strip("/") for x in raw)
        return DEFAULT_FORBIDDEN_PREFIXES

    def _get_allowed_resource_roots(self) -> tuple[str, ...]:
        raw = self.config.get("allowed_resource_roots")
        if isinstance(raw, list) and all(isinstance(x, str) for x in raw):
            return tuple(x.strip("/") for x in raw)
        return DEFAULT_ALLOWED_RESOURCE_ROOTS

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to Python files under configured functional test roots."""
        norm = file_path.as_posix()
        if not norm.endswith(".py"):
            return False
        return any(norm.startswith(f"{root}/") or f"/{root}/" in norm for root in self._get_test_roots())

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Inspect imports and string literals for references to forbidden external resource roots."""
        violations: list[Violation] = []
        forbidden = self._get_forbidden_prefixes()
        allowed_roots = self._get_allowed_resource_roots()

        for node in ast.walk(context.tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    top_pkg = alias.name.split(".", 1)[0]
                    if top_pkg in forbidden:
                        violations.append(
                            Violation(
                                rule_id=self.metadata.id,
                                file_path=context.file_path,
                                line=node.lineno,
                                column=node.col_offset + 1,
                                message=(
                                    f"[CDE-TST-007-C-01] Forbidden external import '{alias.name}' in isolated test."
                                ),
                                suggestion="Use synthetic fixtures under tests/functional/ or tmp_path instead.",
                            )
                        )
            elif isinstance(node, ast.ImportFrom) and node.module:
                top_pkg = node.module.split(".", 1)[0]
                if top_pkg in forbidden:
                    violations.append(
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset + 1,
                            message=(f"[CDE-TST-007-C-01] Forbidden external import '{node.module}' in isolated test."),
                            suggestion="Use synthetic fixtures under tests/functional/ or tmp_path instead.",
                        )
                    )
            elif isinstance(node, ast.Constant) and isinstance(node.value, str):
                matched = _contains_forbidden_path(
                    value=node.value,
                    forbidden_prefixes=forbidden,
                    allowed_roots=allowed_roots,
                )
                if matched is not None:
                    violations.append(
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset + 1,
                            message=(
                                f"[CDE-TST-007-C-02] Reference to external resource '{node.value}' "
                                f"(prefix '{matched}') is forbidden in isolated tests."
                            ),
                            suggestion="Define synthetic resources under tests/functional/ or tmp_path.",
                        )
                    )

        return violations
