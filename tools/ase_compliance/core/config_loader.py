"""Configuration loader for engineering compliance rules.

Loads compliance exemption configurations from pyproject.toml [tool.compliance]
using Python standard library tomllib with cached access.
"""

import functools
import tomllib
from dataclasses import dataclass

from tests.support.paths import REPO_ROOT as PROJECT_ROOT

PYPROJECT_PATH = PROJECT_ROOT / "pyproject.toml"


@dataclass(frozen=True, slots=True)
class KeywordOnlyConfig:
    """Configuration for keyword-only argument compliance checks (P-CDE-PYT-007)."""

    allowed_builtins: frozenset[str]
    allowed_namespaces: frozenset[str]
    allowed_constructor_prefixes: tuple[str, ...]
    allowed_method_prefixes: tuple[str, ...]
    allowed_methods: frozenset[str]


@dataclass(frozen=True, slots=True)
class ParameterEncapsulationConfig:
    """Configuration for parameter encapsulation compliance checks (CDE-PYT-008)."""

    excluded_function_names: frozenset[str]


@functools.cache
def _load_compliance_table() -> dict[str, object]:
    """Reads and caches the [tool.compliance] section from pyproject.toml."""
    if not PYPROJECT_PATH.exists():
        raise FileNotFoundError(f"Configuration file not found: {PYPROJECT_PATH}")

    with PYPROJECT_PATH.open("rb") as f:
        data = tomllib.load(f)

    tool_table = data.get("tool")
    if not isinstance(tool_table, dict):
        raise ValueError("Missing [tool] table in pyproject.toml")

    compliance_table = tool_table.get("compliance")
    if not isinstance(compliance_table, dict):
        raise ValueError("Missing [tool.compliance] table in pyproject.toml")

    return compliance_table


@functools.cache
def get_keyword_only_config() -> KeywordOnlyConfig:
    """Returns the parsed and validated KeywordOnlyConfig."""
    compliance = _load_compliance_table()
    kw_section = compliance.get("keyword_only_calls")
    if not isinstance(kw_section, dict):
        raise ValueError("Missing [tool.compliance.keyword_only_calls] section in pyproject.toml")

    builtins_list = kw_section.get("allowed_builtins", [])
    if not isinstance(builtins_list, list):
        raise TypeError("tool.compliance.keyword_only_calls.allowed_builtins must be a list")

    namespaces_list = kw_section.get("allowed_namespaces", [])
    if not isinstance(namespaces_list, list):
        raise TypeError("tool.compliance.keyword_only_calls.allowed_namespaces must be a list")

    prefixes_list = kw_section.get("allowed_constructor_prefixes", [])
    if not isinstance(prefixes_list, list):
        raise TypeError("tool.compliance.keyword_only_calls.allowed_constructor_prefixes must be a list")

    method_prefixes_list = kw_section.get("allowed_method_prefixes", [])
    if not isinstance(method_prefixes_list, list):
        raise TypeError("tool.compliance.keyword_only_calls.allowed_method_prefixes must be a list")

    methods_section = kw_section.get("allowed_methods", {})
    if not isinstance(methods_section, dict):
        raise TypeError("tool.compliance.keyword_only_calls.allowed_methods must be a table")

    all_methods: set[str] = set()
    for category_name, method_list in methods_section.items():
        if not isinstance(method_list, list):
            raise TypeError(
                f"tool.compliance.keyword_only_calls.allowed_methods.{category_name} must be a list of strings"
            )
        all_methods.update(method_list)

    return KeywordOnlyConfig(
        allowed_builtins=frozenset(builtins_list),
        allowed_namespaces=frozenset(namespaces_list),
        allowed_constructor_prefixes=tuple(prefixes_list),
        allowed_method_prefixes=tuple(method_prefixes_list),
        allowed_methods=frozenset(all_methods),
    )


@functools.cache
def get_parameter_encapsulation_config() -> ParameterEncapsulationConfig:
    """Returns the parsed and validated ParameterEncapsulationConfig."""
    compliance = _load_compliance_table()
    param_section = compliance.get("parameter_encapsulation")
    if not isinstance(param_section, dict):
        raise ValueError("Missing [tool.compliance.parameter_encapsulation] section in pyproject.toml")

    excluded_list = param_section.get("excluded_function_names", [])
    if not isinstance(excluded_list, list):
        raise TypeError("tool.compliance.parameter_encapsulation.excluded_function_names must be a list")

    return ParameterEncapsulationConfig(
        excluded_function_names=frozenset(excluded_list),
    )
