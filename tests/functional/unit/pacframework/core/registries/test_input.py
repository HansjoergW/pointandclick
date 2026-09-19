"""Tests for InputActionRegistry, KeyBinding, and keyboard shortcut dispatching."""

from unittest.mock import MagicMock

import pytest

from pacframework.core.registries.input import (
    MOD_ALT,
    MOD_CTRL,
    MOD_SHIFT,
    InputActionRegistry,
    KeyBinding,
    input_action_registry,
    register_input_action,
)


@pytest.fixture
def clean_input_registry() -> InputActionRegistry:
    """Provide a standalone clean InputActionRegistry instance for testing."""
    return InputActionRegistry(name="test_input_actions")


class TestKeyBinding:
    """Test suite for KeyBinding parsing and data representation."""

    def test_from_str_single_key(self) -> None:
        """Verify parsing single keys."""
        binding_f5 = KeyBinding.from_str(value="F5")
        assert binding_f5.symbol == 65474
        assert binding_f5.modifiers == 0

        binding_esc = KeyBinding.from_str(value="ESCAPE")
        assert binding_esc.symbol == 65307

        binding_space = KeyBinding.from_str(value="space")
        assert binding_space.symbol == 32

        binding_letter = KeyBinding.from_str(value="s")
        assert binding_letter.symbol == ord("s")

    def test_from_str_with_modifiers(self) -> None:
        """Verify parsing key bindings with modifier combinations."""
        binding_ctrl_s = KeyBinding.from_str(value="CTRL+S")
        assert binding_ctrl_s.symbol == ord("s")
        assert binding_ctrl_s.modifiers == MOD_CTRL

        binding_shift_f3 = KeyBinding.from_str(value="SHIFT+F3")
        assert binding_shift_f3.symbol == 65472
        assert binding_shift_f3.modifiers == MOD_SHIFT

        binding_ctrl_alt_d = KeyBinding.from_str(value="CTRL+ALT+d")
        assert binding_ctrl_alt_d.symbol == ord("d")
        assert binding_ctrl_alt_d.modifiers == (MOD_CTRL | MOD_ALT)

    def test_from_str_invalid_inputs(self) -> None:
        """Verify errors on empty or invalid key strings."""
        with pytest.raises(ValueError, match="Empty key binding"):
            KeyBinding.from_str(value="")

        with pytest.raises(ValueError, match="Multiple key symbols"):
            KeyBinding.from_str(value="F5+F6")

        with pytest.raises(ValueError, match="Unknown key name"):
            KeyBinding.from_str(value="CTRL+UNKNOWNKEY")

        with pytest.raises(ValueError, match="No key symbol"):
            KeyBinding.from_str(value="CTRL+SHIFT")


class TestInputActionRegistry:
    """Test suite for InputActionRegistry registration, remapping, and dispatching."""

    def test_register_and_dispatch(self, clean_input_registry: InputActionRegistry) -> None:
        """Verify action registration and dispatching."""
        mock_handler = MagicMock()
        clean_input_registry.register(action_name="custom_action", handler=mock_handler, default_binding="F5")

        assert clean_input_registry.has(action_name="custom_action")
        assert clean_input_registry.has(action_name="CUSTOM_ACTION")  # Case insensitive
        assert clean_input_registry.get_binding(action_name="custom_action") == KeyBinding(symbol=65474, modifiers=0)

        mock_context = MagicMock()
        dispatched = clean_input_registry.dispatch(action_name="custom_action", context=mock_context)
        assert dispatched is True
        mock_handler.assert_called_once_with(action_name="custom_action", context=mock_context)

    def test_register_decorator(self, clean_input_registry: InputActionRegistry) -> None:
        """Verify registration via decorator."""
        called = False

        @clean_input_registry.register(action_name="decorated_action", default_binding="CTRL+D")
        def my_action(*, action_name: str, context: object) -> None:
            nonlocal called
            called = True

        assert clean_input_registry.has(action_name="decorated_action")
        assert clean_input_registry.get_binding(action_name="decorated_action") == KeyBinding(
            symbol=ord("d"), modifiers=MOD_CTRL
        )

        clean_input_registry.dispatch(action_name="decorated_action", context=MagicMock())
        assert called is True

    def test_bind_key_and_apply_config(self, clean_input_registry: InputActionRegistry) -> None:
        """Verify remapping keybindings via bind_key and apply_config."""
        clean_input_registry.register(action_name="save", handler=MagicMock(), default_binding="F5")
        assert clean_input_registry.get_binding(action_name="save") == KeyBinding(symbol=65474, modifiers=0)

        # Rebind to CTRL+S
        clean_input_registry.bind_key(action_name="save", binding="CTRL+S")
        assert clean_input_registry.get_binding(action_name="save") == KeyBinding(symbol=ord("s"), modifiers=MOD_CTRL)

        # Batch apply config
        clean_input_registry.apply_config(keybindings={"save": "F10", "load": "F12"})
        assert clean_input_registry.get_binding(action_name="save") == KeyBinding(symbol=65479, modifiers=0)
        assert clean_input_registry.get_binding(action_name="load") == KeyBinding(symbol=65481, modifiers=0)

    def test_handle_key_press_matching(self, clean_input_registry: InputActionRegistry) -> None:
        """Verify handle_key_press matches keys and modifiers correctly."""
        mock_handler = MagicMock()
        clean_input_registry.register(action_name="test_action", handler=mock_handler, default_binding="CTRL+S")

        mock_context = MagicMock()

        # Non-matching symbol
        assert not clean_input_registry.handle_key_press(symbol=65474, modifiers=2, context=mock_context)
        mock_handler.assert_not_called()

        # Matching symbol but missing modifier (CTRL=2)
        assert not clean_input_registry.handle_key_press(symbol=ord("s"), modifiers=0, context=mock_context)
        mock_handler.assert_not_called()

        # Matching symbol and matching modifier
        assert clean_input_registry.handle_key_press(symbol=ord("s"), modifiers=2, context=mock_context)
        mock_handler.assert_called_once_with(action_name="test_action", context=mock_context)

    def test_global_register_input_action_and_defaults(self) -> None:
        """Verify global input_action_registry contains built-in handlers."""
        assert input_action_registry.has(action_name="quick_save")
        assert input_action_registry.has(action_name="quick_load")
        assert input_action_registry.has(action_name="toggle_debug")
        assert input_action_registry.has(action_name="toggle_fullscreen")
        assert input_action_registry.has(action_name="toggle_pause")

        from pacframework.core.events import (
            LoadGameRequestedEvent,
            SaveGameRequestedEvent,
            ToggleDebugModeRequestedEvent,
            ToggleFullscreenRequestedEvent,
            TogglePauseRequestedEvent,
        )

        mock_event_bus = MagicMock()
        mock_context = MagicMock()
        mock_context.event_bus = mock_event_bus

        # Test default handlers publish request events via event_bus
        input_action_registry.dispatch(action_name="quick_save", context=mock_context)
        mock_event_bus.publish.assert_called_with(event=SaveGameRequestedEvent(slot_id="quicksave"))

        input_action_registry.dispatch(action_name="quick_load", context=mock_context)
        mock_event_bus.publish.assert_called_with(event=LoadGameRequestedEvent(slot_id="quicksave"))

        input_action_registry.dispatch(action_name="toggle_fullscreen", context=mock_context)
        mock_event_bus.publish.assert_called_with(event=ToggleFullscreenRequestedEvent())

        input_action_registry.dispatch(action_name="toggle_pause", context=mock_context)
        mock_event_bus.publish.assert_called_with(event=TogglePauseRequestedEvent())

        input_action_registry.dispatch(action_name="toggle_debug", context=mock_context)
        mock_event_bus.publish.assert_called_with(event=ToggleDebugModeRequestedEvent())

        # Custom global registration
        @register_input_action(action_name="custom_global_action", default_binding="F1")
        def custom_action(*, action_name: str, context: object) -> None:
            pass

        assert input_action_registry.has(action_name="custom_global_action")
