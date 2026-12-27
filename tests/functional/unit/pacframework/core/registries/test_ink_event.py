"""Tests for InkEventRegistry and narrative event dispatching."""

from unittest.mock import MagicMock

import pytest

from pacframework.core.registries.ink_event import (
    InkEventRegistry,
    ink_event_registry,
    register_ink_event,
)


@pytest.fixture
def clean_registry() -> InkEventRegistry:
    """Provide a standalone clean InkEventRegistry instance for testing."""
    return InkEventRegistry(name="test_ink_events")


class TestInkEventRegistry:
    """Test suite for InkEventRegistry registration and dispatch mechanisms."""

    @pytest.mark.constraint("F-FW-NARRATIVE-CUTSCENES-003-C-002", hash="f05ab")
    def test_register_and_has(self, clean_registry: InkEventRegistry) -> None:
        """Verify registration and lookup of event handlers."""
        handler_called = False

        @clean_registry.register(event_name="CUSTOM_EVENT")
        def custom_handler(*, event_arg: str, context: object, **kwargs: object) -> None:
            nonlocal handler_called
            handler_called = True

        assert clean_registry.has(event_name="CUSTOM_EVENT")
        assert clean_registry.has(event_name="custom_event")  # Case insensitive
        assert clean_registry.get(event_name="custom_event") is not None

        mock_context = MagicMock()
        dispatched = clean_registry.dispatch(event_name="CUSTOM_EVENT", event_arg="some_arg", context=mock_context)
        assert dispatched is True
        assert handler_called is True

    def test_direct_registration_method(self, clean_registry: InkEventRegistry) -> None:
        """Verify direct method registration."""
        mock_handler = MagicMock()
        clean_registry.register(event_name="DIRECT_EVENT", handler=mock_handler)

        assert clean_registry.has(event_name="DIRECT_EVENT")
        mock_context = MagicMock()
        clean_registry.dispatch(event_name="DIRECT_EVENT", event_arg="val", context=mock_context)
        mock_handler.assert_called_once_with(event_name="DIRECT_EVENT", event_arg="val", context=mock_context)

    def test_dispatch_unregistered_event_returns_false(self, clean_registry: InkEventRegistry) -> None:
        """Verify dispatching an unknown event returns False gracefully."""
        dispatched = clean_registry.dispatch(event_name="NON_EXISTENT", event_arg="payload", context=MagicMock())
        assert dispatched is False

    def test_global_register_ink_event_decorator(self) -> None:
        """Verify global helper decorator works with default ink_event_registry."""
        called_arg = None

        @register_ink_event(event_name="GLOBAL_TEST_EVENT")
        def sample_handler(*, event_arg: str, context: object, **kwargs: object) -> None:
            nonlocal called_arg
            called_arg = event_arg

        assert ink_event_registry.has(event_name="GLOBAL_TEST_EVENT")
        ink_event_registry.dispatch(event_name="GLOBAL_TEST_EVENT", event_arg="hello_world", context=MagicMock())
        assert called_arg == "hello_world"


class TestBuiltinInkEventHandlers:
    """Test built-in handlers pre-registered in ink_event_registry."""

    @pytest.mark.feature("F-FW-NARRATIVE-CUTSCENES-003", hash="43834")
    @pytest.mark.constraint("F-FW-NARRATIVE-CUTSCENES-003-C-001", hash="cc392")
    def test_builtin_add_item_event(self) -> None:
        """Verify ADD_ITEM built-in handler calls inventory and sets ink variable."""
        context = MagicMock()
        ink_event_registry.dispatch(event_name="ADD_ITEM", event_arg="brass_key", context=context)
        context.inventory.add_item.assert_called_once_with(item_id="brass_key")
        context.ink_runner.set_variable.assert_called_once_with(var_name="has_brass_key", value=True)

    @pytest.mark.constraint("F-FW-NARRATIVE-CUTSCENES-003-C-003", hash="943d5")
    def test_builtin_remove_item_event(self) -> None:
        """Verify REMOVE_ITEM removes item, sets has_<id> = False, and clears selection."""
        from pacframework.core.events import ClearSelectedItemRequestedEvent

        context = MagicMock()
        context.inventory.remove_item.return_value = True
        ink_event_registry.dispatch(event_name="REMOVE_ITEM", event_arg="brass_key", context=context)
        context.inventory.remove_item.assert_called_once_with(item_id="brass_key")
        context.ink_runner.set_variable.assert_called_once_with(var_name="has_brass_key", value=False)
        context.event_bus.publish.assert_called_once_with(event=ClearSelectedItemRequestedEvent())

    def test_builtin_remove_item_event_idempotent_and_missing_var(self) -> None:
        """Verify REMOVE_ITEM is idempotent when unowned and suppresses missing Ink variable errors."""
        from pacframework.core.events import ClearSelectedItemRequestedEvent

        context = MagicMock()
        context.inventory.remove_item.return_value = False
        context.ink_runner.set_variable.side_effect = KeyError("has_missing")
        dispatched = ink_event_registry.dispatch(event_name="REMOVE_ITEM", event_arg="item.missing", context=context)
        assert dispatched is True
        context.inventory.remove_item.assert_called_once_with(item_id="item.missing")
        context.ink_runner.set_variable.assert_called_once_with(var_name="has_item_missing", value=False)
        context.event_bus.publish.assert_called_once_with(event=ClearSelectedItemRequestedEvent())

    def test_builtin_change_scene_event(self) -> None:
        """Verify CHANGE_SCENE built-in handler publishes SceneChangeRequestedEvent."""
        from pacframework.core.events import SceneChangeRequestedEvent

        context = MagicMock()
        ink_event_registry.dispatch(event_name="CHANGE_SCENE", event_arg="tavern_interior", context=context)
        context.event_bus.publish.assert_called_once_with(
            event=SceneChangeRequestedEvent(target_scene="tavern_interior")
        )

    def test_builtin_camera_zoom_and_reset_events(self) -> None:
        """Verify CAMERA_ZOOM and CAMERA_RESET handlers publish camera request events."""
        from pacframework.core.events import CameraResetRequestedEvent, CameraZoomRequestedEvent

        context = MagicMock()

        ink_event_registry.dispatch(event_name="CAMERA_ZOOM", event_arg="2.0, 1.5, npc_bartender", context=context)
        context.event_bus.publish.assert_called_once_with(
            event=CameraZoomRequestedEvent(target_zoom=2.0, duration=1.5, target_entity_id="npc_bartender")
        )

        context.event_bus.reset_mock()
        ink_event_registry.dispatch(event_name="CAMERA_RESET", event_arg="0.5", context=context)
        context.event_bus.publish.assert_called_once_with(event=CameraResetRequestedEvent(duration=0.5))

    def test_builtin_audio_events(self) -> None:
        """Verify audio built-in events (SFX, Music, UI, Ambience)."""
        from pathlib import Path

        context = MagicMock()
        context.config.assets_dir = Path("assets")

        ink_event_registry.dispatch(event_name="PLAY_SOUND", event_arg="door_open.wav", context=context)
        context.audio.play_sfx.assert_called_once_with(file_path=Path("assets/door_open.wav"))

        ink_event_registry.dispatch(event_name="PLAY_MUSIC", event_arg="theme.ogg", context=context)
        context.audio.play_music.assert_called_once_with(
            file_path=Path("assets/theme.ogg"), loop=True, crossfade_sec=1.0
        )

        ink_event_registry.dispatch(event_name="STOP_MUSIC", event_arg="", context=context)
        context.audio.stop_music.assert_called_once_with(fade_out_sec=1.0)

        ink_event_registry.dispatch(event_name="PLAY_UI", event_arg="click.wav", context=context)
        context.audio.play_ui.assert_called_once_with(file_path=Path("assets/click.wav"))

        ink_event_registry.dispatch(event_name="PLAY_AMBIENCE", event_arg="rain.ogg", context=context)
        context.audio.play_ambience.assert_called_once_with(
            file_path=Path("assets/rain.ogg"), loop=True, fade_in_sec=1.0
        )

        ink_event_registry.dispatch(event_name="STOP_AMBIENCE", event_arg="", context=context)
        context.audio.stop_ambience.assert_called_once_with(fade_out_sec=1.0)
