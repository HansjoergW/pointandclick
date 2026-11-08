"""Rule registry supporting built-in rules and dynamic project-specific discovery."""

import importlib.util
import inspect
from pathlib import Path

from tools.ase_compliance.core.config import ComplianceConfig
from tools.ase_compliance.core.rule import (
    ASTFileRule,
    BaseRule,
    ProjectRule,
    TextFileRule,
)

CORE_BASE_CLASSES = {BaseRule, TextFileRule, ASTFileRule, ProjectRule}


class RuleRegistry:
    """Registry maintaining active rules, categories, and dynamic loaders."""

    def __init__(self, *, config: ComplianceConfig | None = None) -> None:
        """Initialize registry with optional configuration."""
        self.config: ComplianceConfig = config or ComplianceConfig()
        self._rules: dict[str, BaseRule] = {}
        self._rule_classes: dict[str, type[BaseRule]] = {}

    @property
    def rules(self) -> dict[str, BaseRule]:
        """All registered and instantiated active rules."""
        return self._rules

    def register_rule_class(self, *, rule_cls: type[BaseRule]) -> None:
        """Register a concrete rule class and instantiate it with its configuration."""
        if not hasattr(rule_cls, "metadata") or not rule_cls.metadata.id:
            return

        rule_id = rule_cls.metadata.id
        self._rule_classes[rule_id] = rule_cls

        rule_cfg = self.config.rules.get(rule_id, {})
        # If explicitly disabled in config, skip instantiating
        if rule_cfg.get("enabled") is False:
            return

        rule_instance = rule_cls(config=rule_cfg)
        self._rules[rule_id] = rule_instance

    def load_from_directory(self, *, directory: Path) -> int:
        """Dynamically load and register rule classes from a directory tree.

        Returns:
            Number of newly registered rule classes.
        """
        if not directory.exists() or not directory.is_dir():
            return 0

        registered_count = 0
        for py_file in directory.rglob("*.py"):
            if py_file.name.startswith("_") or py_file.name == "__init__.py":
                continue

            try:
                module_name = f"_ase_comp_dyn_{py_file.stem}_{abs(hash(str(py_file)))}"
                spec = importlib.util.spec_from_file_location(module_name, py_file)
                if spec is None or spec.loader is None:
                    continue

                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)

                for _, obj in inspect.getmembers(module, inspect.isclass):
                    if issubclass(obj, BaseRule) and obj not in CORE_BASE_CLASSES and hasattr(obj, "metadata"):
                        self.register_rule_class(rule_cls=obj)
                        registered_count += 1
            except Exception:
                continue

        return registered_count

    def discover_all(self, *, builtin_dir: Path | None = None) -> None:
        """Discover built-in rules and project-specific rules from config."""
        if builtin_dir and builtin_dir.exists():
            self.load_from_directory(directory=builtin_dir)

        for path in self.config.rule_paths:
            self.load_from_directory(directory=path)

    def filter_rules(
        self,
        *,
        categories: list[str] | None = None,
        rule_ids: list[str] | None = None,
    ) -> list[BaseRule]:
        """Return a filtered list of active rules based on criteria."""
        result: list[BaseRule] = []
        for r in self._rules.values():
            if rule_ids and r.metadata.id not in rule_ids:
                continue
            if categories and r.metadata.category not in categories:
                continue
            result.append(r)
        return result
