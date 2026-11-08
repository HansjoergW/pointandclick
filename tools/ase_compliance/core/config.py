"""Configuration parsing and settings resolution for ase-compliance."""

import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class CategoryConfig:
    """Configuration for a compliance category."""

    id: str
    description: str


@dataclass(frozen=True)
class ComplianceConfig:
    """Resolved configuration settings for ase-compliance."""

    rule_paths: list[Path] = field(default_factory=list)
    categories: list[CategoryConfig] = field(default_factory=list)
    exclude: list[str] = field(default_factory=list)
    format: str = "text"
    fail_on: str = "error"
    rules: dict[str, dict[str, Any]] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, *, data: dict[str, Any], workspace_root: Path) -> "ComplianceConfig":
        """Build ComplianceConfig from a dictionary (e.g. parsed from pyproject.toml)."""
        raw_paths = data.get("rule_paths", [])
        resolved_rule_paths: list[Path] = [
            (workspace_root / p).resolve() if not Path(p).is_absolute() else Path(p)
            for p in raw_paths
        ]

        raw_categories = data.get("categories", [])
        categories: list[CategoryConfig] = [
            CategoryConfig(id=cat["id"], description=cat.get("description", ""))
            for cat in raw_categories
            if isinstance(cat, dict) and "id" in cat
        ]

        return cls(
            rule_paths=resolved_rule_paths,
            categories=categories,
            exclude=data.get("exclude", []),
            format=data.get("format", "text"),
            fail_on=data.get("fail_on", "error"),
            rules=data.get("rules", {}),
        )

    @classmethod
    def load_from_workspace(cls, *, workspace_root: Path) -> "ComplianceConfig":
        """Load configuration from pyproject.toml in workspace root, or return defaults."""
        pyproject_path = workspace_root / "pyproject.toml"
        if not pyproject_path.exists():
            return cls()

        try:
            content = pyproject_path.read_text(encoding="utf-8")
            parsed = tomllib.loads(content)
            compliance_section = parsed.get("tool", {}).get("ase-compliance", {})
            return cls.from_dict(data=compliance_section, workspace_root=workspace_root)
        except Exception:
            return cls()
