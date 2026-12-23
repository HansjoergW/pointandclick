"""Rule ARC-LAY-007: Generic configurable semantic class naming suffixes."""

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

DEFAULT_SUFFIX_MAP: dict[str, tuple[str, ...]] = {
    "Exception": ("Error", "Exception"),
    "EngineError": ("Error",),
    "BaseRule": ("Rule",),
    "ASTFileRule": ("Rule",),
    "TextFileRule": ("Rule",),
    "ProjectRule": ("Rule",),
}


def _base_name(*, base: ast.expr) -> str | None:
    """Extract simple base class identifier from an ast.ClassDef base expression."""
    if isinstance(base, ast.Name):
        return base.id
    if isinstance(base, ast.Attribute):
        return base.attr
    return None


class SemanticClassSuffixRule(ASTFileRule):
    """Enforces semantic class naming suffixes based on inherited base classes (ARC-LAY-007)."""

    metadata = RuleMetadata(
        id="ARC-LAY-007",
        title="Semantic Class Naming Suffixes",
        description="Classes inheriting from key architectural base types must follow consistent semantic suffixes.",
        category="architecture",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="ARC-LAY-007-C-01",
                description=(
                    "Subclasses of configured base classes use matching semantic suffixes (e.g. *Error, *Rule)."
                ),
                check_type="Static",
                reference="SemanticClassSuffixRule",
            ),
        ],
        rationale="Consistent suffixes communicate architectural role at a glance without inspecting implementations.",
        bad_example="class InvalidScene(EngineError): pass",
        good_example="class InvalidSceneError(EngineError): pass",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to Python modules under src/, rules/, and tools/."""
        norm = file_path.as_posix()
        return norm.endswith(".py") and (norm.startswith(("src/", "rules/", "tools/")) or "/src/" in norm)

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Verify class names match configured base-class suffix conventions."""
        suffix_map = dict(DEFAULT_SUFFIX_MAP)
        raw = self.config.get("suffix_mappings")
        if isinstance(raw, dict):
            for k, v in raw.items():
                if isinstance(k, str) and isinstance(v, list) and all(isinstance(s, str) for s in v):
                    suffix_map[k] = tuple(v)

        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if not isinstance(node, ast.ClassDef):
                continue
            for base in node.bases:
                bname = _base_name(base=base)
                if bname and bname in suffix_map:
                    expected = suffix_map[bname]
                    if not node.name.endswith(expected):
                        violations.append(
                            Violation(
                                rule_id=self.metadata.id,
                                file_path=context.file_path,
                                line=node.lineno,
                                column=node.col_offset + 1,
                                message=(
                                    f"[ARC-LAY-007-C-01] Class '{node.name}' inherits '{bname}' "
                                    f"but does not end with {', '.join(expected)}."
                                ),
                                suggestion=f"Rename '{node.name}' to end with {expected[0]}.",
                            )
                        )
        return violations
