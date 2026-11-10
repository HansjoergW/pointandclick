"""Unit tests for compliance configuration loader."""

from tools.ase_compliance.core.config_loader import (
    KeywordOnlyConfig,
    ParameterEncapsulationConfig,
    get_keyword_only_config,
    get_parameter_encapsulation_config,
)


def test_get_keyword_only_config_loads_populated_config() -> None:
    """Verifies that keyword-only configuration is loaded with expected sets and prefixes."""
    config = get_keyword_only_config()
    assert isinstance(config, KeywordOnlyConfig)

    # Check namespaces
    assert "arcade" in config.allowed_namespaces
    assert "logging" in config.allowed_namespaces

    # Check constructor prefixes
    assert "Q" in config.allowed_constructor_prefixes

    # Check method prefixes
    assert "set" in config.allowed_method_prefixes
    assert "add" in config.allowed_method_prefixes

    # Check builtins
    assert "len" in config.allowed_builtins
    assert "isinstance" in config.allowed_builtins

    # Check grouped methods
    assert "append" in config.allowed_methods
    assert "split" in config.allowed_methods
    assert "connect" in config.allowed_methods


def test_get_parameter_encapsulation_config_loads_populated_config() -> None:
    """Verifies that parameter encapsulation configuration is loaded."""
    config = get_parameter_encapsulation_config()
    assert isinstance(config, ParameterEncapsulationConfig)

    assert "validate_before" in config.excluded_function_names
    assert "on_mouse_press" in config.excluded_function_names
    assert "to_qt_coords" in config.excluded_function_names
