"""Inspection contexts for file-level, AST-level, and project-level checks."""

from __future__ import annotations

import ast
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from tools.ase_compliance.core.rule import LifecycleStage

if TYPE_CHECKING:
    from tools.ase_compliance.core.rule import BaseRule


@dataclass(frozen=True)
class FileContext:
    """Context holding raw text content and metadata for a single file."""

    file_path: Path
    content: str
    lines: Sequence[str]
    stage: LifecycleStage = LifecycleStage.QA

    @classmethod
    def from_file(cls, *, path: Path, stage: LifecycleStage = LifecycleStage.QA) -> "FileContext":
        """Construct FileContext by reading file text with utf-8 fallback."""
        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            content = path.read_text(encoding="latin-1")
        lines = content.splitlines()
        return cls(file_path=path, content=content, lines=lines, stage=stage)


@dataclass(frozen=True)
class ASTContext:
    """Context holding parsed AST and raw file context for a Python source file."""

    file_context: FileContext
    tree: ast.AST

    @property
    def file_path(self) -> Path:
        """Convenience accessor for file path."""
        return self.file_context.file_path

    @property
    def content(self) -> str:
        """Convenience accessor for file content."""
        return self.file_context.content

    @property
    def lines(self) -> Sequence[str]:
        """Convenience accessor for file lines."""
        return self.file_context.lines

    @property
    def stage(self) -> LifecycleStage:
        """Convenience accessor for the active lifecycle stage."""
        return self.file_context.stage

    @classmethod
    def from_file_context(cls, *, file_context: FileContext) -> "ASTContext | None":
        """Parse Python source into ASTContext, returning None if parsing fails."""
        try:
            tree = ast.parse(file_context.content, filename=str(file_context.file_path))
            return cls(file_context=file_context, tree=tree)
        except SyntaxError:
            return None

    @classmethod
    def from_file(cls, *, path: Path) -> "ASTContext | None":
        """Convenience constructor from file path."""
        file_ctx = FileContext.from_file(path=path)
        return cls.from_file_context(file_context=file_ctx)


@dataclass(frozen=True)
class ProjectContext:
    """Context holding workspace-wide files, directories, and cache paths."""

    workspace_root: Path
    all_files: list[Path]
    stage: LifecycleStage = LifecycleStage.QA
    active_rules: list[BaseRule] = field(default_factory=list)

    @classmethod
    def from_workspace(
        cls,
        *,
        workspace_root: Path,
        all_files: list[Path] | None = None,
        stage: LifecycleStage = LifecycleStage.QA,
        active_rules: list[BaseRule] | None = None,
    ) -> ProjectContext:
        """Construct ProjectContext for a given workspace root."""
        resolved_files = all_files if all_files is not None else []
        resolved_rules = active_rules if active_rules is not None else []
        return cls(
            workspace_root=workspace_root,
            all_files=resolved_files,
            stage=stage,
            active_rules=resolved_rules,
        )
