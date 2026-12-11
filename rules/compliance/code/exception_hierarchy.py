"""Project-specific compliance rule verifying Point & Click Exception Hierarchy (P-CDE-PYT-002)."""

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


class PacExceptionHierarchyRule(ASTFileRule):
    """Enforces that all custom framework exceptions inherit from EngineError (P-CDE-PYT-002)."""

    metadata = RuleMetadata(
        id="P-CDE-PYT-002",
        title="PAC Exception Hierarchy Enforcement",
        description="All custom exceptions defined in pacframework must inherit from EngineError.",
        category="code",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-CDE-PYT-002-C-01",
                description="Custom exceptions inherit from EngineError or a subclass thereof.",
                check_type="Static",
                reference="PacExceptionHierarchyRule",
            )
        ],
        rationale="A unified exception hierarchy guarantees catching engine-level errors reliably without broad except.",
        bad_example="class MyCustomError(Exception): pass",
        good_example="class MyCustomError(EngineError): pass",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to pacframework exceptions.py and any module defining custom Error classes."""
        path_str = file_path.as_posix()
        if ".venv" in path_str or "site-packages" in path_str:
            return False
        return file_path.suffix == ".py" and ("/src/pacframework/" in path_str or path_str.startswith("src/pacframework/"))

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Check AST for exception classes directly subclassing Exception instead of EngineError."""
        violations: list[Violation] = []

        for node in ast.walk(context.tree):
            if not isinstance(node, ast.ClassDef):
                continue

            # Check if this class definition appears to be an Exception class
            is_error_name = node.name.endswith("Error") or node.name.endswith("Exception")
            if not is_error_name:
                continue

            # EngineError is the root exception class itself
            if node.name in {"EngineError", "PacError"}:
                continue

            for base in node.bases:
                base_name = ""
                if isinstance(base, ast.Name):
                    base_name = base.id
                elif isinstance(base, ast.Attribute):
                    base_name = base.attr

                if base_name in {"Exception", "BaseException"}:
                    violations.append(
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset + 1,
                            message=f"Exception class '{node.name}' directly inherits from '{base_name}'.",
                            severity=self.metadata.default_severity,
                            suggestion="Inherit from 'EngineError' (or a subclass of EngineError) instead.",
                        )
                    )

        return violations

