"""Rule CDE-PYT-013: Abstract input collections in public function signatures."""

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

MUTABLE_COLLECTION_NAMES: frozenset[str] = frozenset({"list", "dict", "set", "List", "Dict", "Set"})


def _extract_subscript_root(*, annotation: ast.expr | None) -> str | None:
    """Return top-level type name if annotation is a subscripted collection or bare collection."""
    if annotation is None:
        return None
    if isinstance(annotation, ast.Name):
        return annotation.id
    if isinstance(annotation, ast.Subscript) and isinstance(annotation.value, ast.Name):
        return annotation.value.id
    return None


class AbstractInputCollectionsRule(ASTFileRule):
    """Recommends abstract collection protocols over concrete mutable types in public input parameters (CDE-PYT-013)."""

    metadata = RuleMetadata(
        id="CDE-PYT-013",
        title="Abstract Input Collections in Signatures",
        description=(
            "Public function and method input parameters should accept "
            "Sequence/Mapping/AbstractSet rather than list/dict/set."
        ),
        category="code",
        default_severity=Severity.WARNING,
        checks=[
            CheckItem(
                id="CDE-PYT-013-C-01",
                description=(
                    "Public API input parameters prefer abstract collection protocols over concrete mutable types."
                ),
                check_type="Static",
                reference="AbstractInputCollectionsRule",
            ),
        ],
        rationale="Accepting Sequence or Mapping prevents accidental caller mutation and widens API compatibility.",
        bad_example="def process(*, items: list[str]) -> None: ...",
        good_example="def process(*, items: Sequence[str]) -> None: ...",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to Python source files under src/."""
        norm = file_path.as_posix()
        return norm.endswith(".py") and (norm.startswith("src/") or "/src/" in norm)

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Inspect public function/method signatures for concrete mutable input collection annotations."""
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            if node.name.startswith("_"):
                continue

            all_args = [*node.args.posonlyargs, *node.args.args, *node.args.kwonlyargs]
            for arg in all_args:
                if arg.arg in {"self", "cls"}:
                    continue
                root_name = _extract_subscript_root(annotation=arg.annotation)
                if root_name in MUTABLE_COLLECTION_NAMES:
                    violations.append(
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=context.file_path,
                            line=arg.lineno,
                            column=arg.col_offset + 1,
                            severity=Severity.WARNING,
                            message=(
                                f"[CDE-PYT-013-C-01] Parameter '{arg.arg}' in '{node.name}' "
                                f"uses concrete '{root_name}'."
                            ),
                            suggestion="Use Sequence, Mapping, Iterable, or AbstractSet for read-only inputs.",
                        )
                    )
        return violations
