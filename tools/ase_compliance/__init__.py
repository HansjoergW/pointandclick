"""Package root for tools.ase_compliance."""

from tools.ase_compliance.cli import main, run_cli
from tools.ase_compliance.core.context import ASTContext, FileContext, ProjectContext
from tools.ase_compliance.core.engine import ComplianceEngine
from tools.ase_compliance.core.registry import RuleRegistry
from tools.ase_compliance.core.rule import (
    ASTFileRule,
    BaseRule,
    CheckItem,
    ProjectRule,
    RuleMetadata,
    Severity,
    TextFileRule,
    Violation,
)

__all__ = [
    "ASTContext",
    "ASTFileRule",
    "BaseRule",
    "CheckItem",
    "ComplianceEngine",
    "FileContext",
    "ProjectContext",
    "ProjectRule",
    "RuleMetadata",
    "RuleRegistry",
    "Severity",
    "TextFileRule",
    "Violation",
    "main",
    "run_cli",
]
