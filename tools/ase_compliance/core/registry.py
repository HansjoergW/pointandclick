"""Rule registry supporting built-in rules and dynamic project-specific discovery."""

import importlib.util
import inspect
from dataclasses import dataclass
from pathlib import Path

from tools.ase_compliance.core.config import ComplianceConfig
from tools.ase_compliance.core.rule import (
    PROJECT_RULE_PREFIX,
    ASTFileRule,
    BaseRule,
    LifecycleStage,
    ProjectRule,
    TextFileRule,
)

CORE_BASE_CLASSES = {BaseRule, TextFileRule, ASTFileRule, ProjectRule}


@dataclass(frozen=True)
class RegisteredRuleInfo:
    """Metadata describing a registered rule, including its origin path."""

    rule_id: str
    rule_instance: BaseRule
    is_builtin: bool
    source_file: Path | None = None


class DuplicateRuleIdError(ValueError):
    """Raised when attempting to register a compliance rule with a duplicate rule ID."""

    def __init__(
        self,
        *,
        rule_id: str,
        existing_class: str,
        new_class: str,
        existing_source: Path | None = None,
        new_source: Path | None = None,
    ) -> None:
        """Initialize error with colliding rule ID and class/source provenance."""
        self.rule_id = rule_id
        self.existing_class = existing_class
        self.new_class = new_class
        self.existing_source = existing_source
        self.new_source = new_source
        existing_loc = f" ({existing_source})" if existing_source is not None else ""
        new_loc = f" ({new_source})" if new_source is not None else ""
        super().__init__(
            f"Duplicate compliance rule ID '{rule_id}': "
            f"already registered by {existing_class}{existing_loc}, "
            f"cannot also register {new_class}{new_loc}."
        )


class InvalidRuleIdNamespaceError(ValueError):
    """Raised when a compliance rule ID or check ID violates the built-in vs. project namespace."""

    def __init__(
        self,
        *,
        rule_id: str,
        rule_class: str,
        is_builtin: bool,
        source_file: Path | None = None,
        check_id: str | None = None,
    ) -> None:
        """Initialize error with offending ID, class, origin scope, and source location."""
        self.rule_id = rule_id
        self.rule_class = rule_class
        self.is_builtin = is_builtin
        self.source_file = source_file
        self.check_id = check_id
        loc = f" ({source_file})" if source_file is not None else ""
        target_label = f"check ID '{check_id}' on rule '{rule_id}'" if check_id else f"rule ID '{rule_id}'"
        if is_builtin:
            requirement = f"built-in rules must not start with '{PROJECT_RULE_PREFIX}'"
        else:
            requirement = f"project-specific rules must start with '{PROJECT_RULE_PREFIX}'"
        super().__init__(
            f"Invalid compliance rule namespace for {target_label} in {rule_class}{loc}: {requirement}."
        )


def _validate_rule_namespace(
    *,
    rule_cls: type[BaseRule],
    is_builtin: bool,
    source_file: Path | None,
) -> None:
    """Enforce that project rules use PROJECT_RULE_PREFIX and built-in rules do not."""
    rule_id = rule_cls.metadata.id
    has_prefix = rule_id.startswith(PROJECT_RULE_PREFIX)
    if is_builtin and has_prefix:
        raise InvalidRuleIdNamespaceError(
            rule_id=rule_id,
            rule_class=rule_cls.__name__,
            is_builtin=True,
            source_file=source_file,
        )
    if not is_builtin and not has_prefix:
        raise InvalidRuleIdNamespaceError(
            rule_id=rule_id,
            rule_class=rule_cls.__name__,
            is_builtin=False,
            source_file=source_file,
        )

    for check in rule_cls.metadata.checks:
        check_has_prefix = check.id.startswith(PROJECT_RULE_PREFIX)
        if is_builtin and check_has_prefix:
            raise InvalidRuleIdNamespaceError(
                rule_id=rule_id,
                rule_class=rule_cls.__name__,
                is_builtin=True,
                source_file=source_file,
                check_id=check.id,
            )
        if not is_builtin and not check_has_prefix:
            raise InvalidRuleIdNamespaceError(
                rule_id=rule_id,
                rule_class=rule_cls.__name__,
                is_builtin=False,
                source_file=source_file,
                check_id=check.id,
            )


class RuleRegistry:
    """Registry maintaining active rules, categories, and dynamic loaders."""

    def __init__(self, *, config: ComplianceConfig | None = None) -> None:
        """Initialize registry with optional configuration."""
        self.config: ComplianceConfig = config or ComplianceConfig()
        self._rules: dict[str, BaseRule] = {}
        self._rule_classes: dict[str, type[BaseRule]] = {}
        self._rule_sources: dict[str, Path | None] = {}
        self._rule_info: dict[str, RegisteredRuleInfo] = {}

    @property
    def rules(self) -> dict[str, BaseRule]:
        """All registered and instantiated active rules."""
        return self._rules

    @property
    def rule_info(self) -> dict[str, RegisteredRuleInfo]:
        """Mapping from rule ID to detailed registration info."""
        return self._rule_info

    def register_rule_class(
        self,
        *,
        rule_cls: type[BaseRule],
        is_builtin: bool = False,
        source_file: Path | None = None,
    ) -> None:
        """Register a concrete rule class and instantiate it with its configuration."""
        if not hasattr(rule_cls, "metadata") or not rule_cls.metadata.id:
            return

        _validate_rule_namespace(
            rule_cls=rule_cls,
            is_builtin=is_builtin,
            source_file=source_file,
        )

        rule_id = rule_cls.metadata.id
        if rule_id in self._rule_classes:
            existing_cls = self._rule_classes[rule_id]
            raise DuplicateRuleIdError(
                rule_id=rule_id,
                existing_class=existing_cls.__name__,
                new_class=rule_cls.__name__,
                existing_source=self._rule_sources.get(rule_id),
                new_source=source_file,
            )

        self._rule_classes[rule_id] = rule_cls
        self._rule_sources[rule_id] = source_file

        rule_cfg = self.config.rules.get(rule_id, {})
        if rule_cfg.get("enabled") is False:
            return

        rule_instance = rule_cls(config=rule_cfg)
        self._rules[rule_id] = rule_instance
        self._rule_info[rule_id] = RegisteredRuleInfo(
            rule_id=rule_id,
            rule_instance=rule_instance,
            is_builtin=is_builtin,
            source_file=source_file,
        )

    def load_from_directory(self, *, directory: Path, is_builtin: bool = False) -> int:
        """Dynamically load and register rule classes from a directory tree.

        Returns:
            Number of newly registered rule classes.
        """
        if not directory.exists() or not directory.is_dir():
            return 0

        registered_count = 0
        for py_file in sorted(directory.rglob("*.py")):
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
                        self.register_rule_class(
                            rule_cls=obj,
                            is_builtin=is_builtin,
                            source_file=py_file.resolve(),
                        )
                        registered_count += 1
            except (DuplicateRuleIdError, InvalidRuleIdNamespaceError):
                raise
            except Exception:
                continue

        return registered_count

    def discover_all(self, *, builtin_dir: Path | None = None) -> None:
        """Discover built-in rules and project-specific rules from config."""
        if builtin_dir and builtin_dir.exists():
            self.load_from_directory(directory=builtin_dir, is_builtin=True)

        for path in self.config.rule_paths:
            self.load_from_directory(directory=path, is_builtin=False)

    def filter_rules(
        self,
        *,
        categories: list[str] | None = None,
        rule_ids: list[str] | None = None,
        stage: LifecycleStage | None = None,
    ) -> list[BaseRule]:
        """Return a filtered list of active rules based on criteria."""
        result: list[BaseRule] = []
        for r in self._rules.values():
            if rule_ids and r.metadata.id not in rule_ids:
                continue
            if categories and r.metadata.category not in categories:
                continue
            if stage is not None and stage not in r.effective_stages:
                continue
            result.append(r)
        return result
