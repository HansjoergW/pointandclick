"""Project-specific Designer BaseCommand live UI-wiring rule (P-DES-ARC-005)."""

from __future__ import annotations

import ast
from pathlib import Path

from tools.ase_compliance.core.context import ProjectContext
from tools.ase_compliance.core.rule import (
    CheckItem,
    ProjectRule,
    RuleMetadata,
    Severity,
    Violation,
)


def _inherits_base_command(*, cls_node: ast.ClassDef) -> bool:
    """Return True if cls_node directly inherits from BaseCommand."""
    for base in cls_node.bases:
        if isinstance(base, ast.Name) and base.id == "BaseCommand":
            return True
        if isinstance(base, ast.Attribute) and base.attr == "BaseCommand":
            return True
    return False


class DesignerCommandWiringRule(ProjectRule):
    """Verifies every concrete BaseCommand subclass has at least one live UI caller in src/pacdesigner/ (P-DES-ARC-005)."""

    metadata = RuleMetadata(
        id="P-DES-ARC-005",
        title="Designer Command Live UI-Wiring Completeness",
        description=(
            "Every concrete BaseCommand subclass under src/pacdesigner/commands/ must be referenced by at least "
            "one live UI module in src/pacdesigner/ outside commands/."
        ),
        category="designer",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-DES-ARC-005-C-01",
                description="All concrete BaseCommand subclasses in src/pacdesigner/commands/ have live UI callers.",
                check_type="Static",
                reference="DesignerCommandWiringRule",
            ),
        ],
        rationale=(
            "Prevents orphaned QUndoCommand classes that pass isolated unit tests while remaining unwired from "
            "context menus, inspectors, or canvas interactions."
        ),
        bad_example="class CreateCutsceneCommand(BaseCommand): ...  # 0 callers in src/pacdesigner/",
        good_example="tree_view.create_cutscene() -> context.push_command(CreateCutsceneCommand(...))",
    )

    def check_project(self, *, context: ProjectContext) -> list[Violation]:
        """Scan concrete BaseCommand subclasses and verify each has a caller outside commands/."""
        designer_dir = context.workspace_root / "src" / "pacdesigner"
        commands_dir = designer_dir / "commands"
        if not commands_dir.is_dir():
            return []

        defined_commands: list[tuple[str, Path, int, int]] = []
        for py_file in sorted(commands_dir.rglob("*.py")):
            tree = self._parse_file(file_path=py_file)
            if tree is None:
                continue
            for node in tree.body:
                if (
                    isinstance(node, ast.ClassDef)
                    and node.name != "BaseCommand"
                    and _inherits_base_command(cls_node=node)
                ):
                    defined_commands.append((node.name, py_file, node.lineno, node.col_offset))

        if not defined_commands:
            return []

        referenced_names = self._collect_non_command_references(
            designer_dir=designer_dir,
            commands_dir=commands_dir,
        )

        violations: list[Violation] = []
        for cmd_name, py_file, line, col in defined_commands:
            if cmd_name not in referenced_names:
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=py_file,
                        line=line,
                        column=col,
                        severity=Severity.ERROR,
                        message=(
                            f"[P-DES-ARC-005-C-01] Concrete BaseCommand '{cmd_name}' has zero live UI callers "
                            "in src/pacdesigner/ outside commands/."
                        ),
                        suggestion=(
                            f"Wire '{cmd_name}' to its real UI trigger in src/pacdesigner/ or remove dead code."
                        ),
                    )
                )
        return violations

    @staticmethod
    def _parse_file(*, file_path: Path) -> ast.Module | None:
        """Parse a Python source file into an AST module, returning None on syntax error."""
        try:
            return ast.parse(file_path.read_text(encoding="utf-8"), filename=str(file_path))
        except (OSError, SyntaxError):
            return None

    def _collect_non_command_references(self, *, designer_dir: Path, commands_dir: Path) -> set[str]:
        """Collect all referenced symbol names in src/pacdesigner/ outside src/pacdesigner/commands/."""
        refs: set[str] = set()
        resolved_commands = commands_dir.resolve()
        for py_file in sorted(designer_dir.rglob("*.py")):
            if resolved_commands in py_file.resolve().parents:
                continue
            tree = self._parse_file(file_path=py_file)
            if tree is None:
                continue
            for node in ast.walk(tree):
                if isinstance(node, ast.Name):
                    refs.add(node.id)
                elif isinstance(node, ast.Attribute):
                    refs.add(node.attr)
                elif isinstance(node, ast.ImportFrom):
                    for alias in node.names:
                        refs.add(alias.name)
        return refs
