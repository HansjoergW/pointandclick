"""Tests for InputActionRegistry, KeyBinding, and keyboard shortcut dispatching."""

from unittest.mock import MagicMock

import pytest

from pacframework.core.registries.input import (
    MOD_CTRL,
    InputActionRegistry,
    KeyBinding,
    input_action_registry,
    register_input_action,
)


@pytest.fixture
def clean_input_registry() -> InputActionRegistry:
    """Provide a standalone clean InputActionRegistry instance for testing."""
    return InputActionRegistry(name="test_input_actions")


class TestInputActionRegistry:
    """Test suite for InputActionRegistry registration, remapping, and dispatching."""

    @pytest.mark.feature("F-FW-ENGINE-BOOTSTRAP-007", hash="3db93")
    @pytest.mark.constraint("F-FW-ENGINE-BOOTSTRAP-007-C-001", hash="978f6")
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

    @pytest.mark.constraint("F-FW-ENGINE-BOOTSTRAP-007-C-002", hash="e98b4")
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
