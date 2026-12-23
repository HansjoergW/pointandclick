"""Built-in compliance rule enforcing zero positional argument invocations (CDE-PYT-001)."""

import ast
from pathlib import Path

from tools.ase_compliance.core.config_loader import KeywordOnlyConfig, get_keyword_only_config
from tools.ase_compliance.core.context import ASTContext
from tools.ase_compliance.core.rule import (
    ASTFileRule,
    CheckItem,
    RuleMetadata,
    Severity,
    Violation,
)


class KeywordOnlyCallsRule(ASTFileRule):
    """Enforces keyword-only argument invocations across production codebase (CDE-PYT-001)."""

    metadata = RuleMetadata(
        id="CDE-PYT-001",
        title="Keyword-Only Arguments Policy",
        description="Public methods and functions must be called with keyword arguments, avoiding positional params.",
        category="code",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-PYT-001-C-01",
                description="Zero unwhitelisted positional arguments in function/method calls.",
                check_type="Static",
                reference="KeywordOnlyCallsRule",
            )
        ],
        rationale=(
            "Keyword arguments make call sites unambiguous, self-documenting, and resilient to signature changes."
        ),
        bad_example="create_item('id', 'name', 10)",
        good_example="create_item(id='id', name='name', count=10)",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to Python source files under src/."""
        path_str = file_path.as_posix()
        if ".venv" in path_str or "site-packages" in path_str:
            return False
        return file_path.suffix == ".py" and ("/src/" in path_str or path_str.startswith("src/"))

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Check AST for non-whitelisted positional arguments in Call nodes."""
        try:
            config = get_keyword_only_config()
        except Exception:
            # Fallback if config loader not available in test harness
            config = KeywordOnlyConfig(
                allowed_builtins=frozenset(["len", "range", "isinstance", "issubclass"]),
                allowed_namespaces=frozenset(["arcade", "logging", "math"]),
                allowed_constructor_prefixes=("Q",),
                allowed_method_prefixes=("set", "add"),
                allowed_methods=frozenset(["append", "extend"]),
            )

        violations: list[Violation] = []

        for node in ast.walk(context.tree):
            if not isinstance(node, ast.Call) or not node.args:
                continue

            # Qualified namespace check (e.g. arcade.draw_*, math.sin)
            if (
                isinstance(node.func, ast.Attribute)
                and isinstance(node.func.value, ast.Name)
                and node.func.value.id in config.allowed_namespaces
            ):
                continue

            func_name = ""
            if isinstance(node.func, ast.Name):
                func_name = node.func.id
            elif isinstance(node.func, ast.Attribute):
                func_name = node.func.attr

            # Qt constructor or prefix whitelist
            if (
                func_name
                and config.allowed_constructor_prefixes
                and func_name.startswith(config.allowed_constructor_prefixes)
            ):
                continue

            # Method prefix whitelist
            if func_name and config.allowed_method_prefixes and func_name.startswith(config.allowed_method_prefixes):
                continue

            # Signal emission or event handlers
            if func_name == "emit" or func_name.endswith("Event"):
                continue

            if func_name not in config.allowed_builtins and func_name not in config.allowed_methods:
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset + 1,
                        message=f"Call to '{func_name}' uses {len(node.args)} positional argument(s).",
                        severity=self.metadata.default_severity,
                        suggestion=f"Pass arguments using keyword names: {func_name}(arg_name=...).",
                    )
                )

        return violations
