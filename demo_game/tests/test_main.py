"""Unit tests for the Game application entry point and GameWindow."""

from unittest.mock import MagicMock, patch

import pytest

from game.main import GameWindow, main


class TestGameMain:
    """Tests for GameWindow initialization, viewport resize, setup and main function."""

    @pytest.mark.feature("F-GAME-WORLD-SHOWCASE-001", hash="dc8f0")
    @pytest.mark.constraint("F-GAME-WORLD-SHOWCASE-001-C-001", hash="4a1b2")
    @pytest.mark.constraint("F-GAME-WORLD-SHOWCASE-001-C-002", hash="6eaec")
    def test_game_window_headless(self):
        """Test GameWindow initialization and localization setup in headless mode."""
        win = GameWindow(visible=False)
        assert win.game_config is not None
        assert win.gameplay_view is not None

        # Verify localization manager is initialized and resolves keys
        assert win.gameplay_view.loc is not None
        assert win.gameplay_view.loc.current_language == "en"
        assert win.gameplay_view.loc.t(key="item.small_key.name") == "Small Key"

        # Verify language switching to German
        win.gameplay_view.loc.set_language(lang_code="de")
        assert win.gameplay_view.loc.current_language == "de"
        assert win.gameplay_view.loc.t(key="item.small_key.name") == "Kleiner Schlüssel"

        # Switch back to default
        win.gameplay_view.loc.set_language(lang_code="en")

        # Test on_resize
        win.on_resize(1280, 720)
        assert win.default_camera.viewport is not None

        # Test setup
        win.setup()
        assert win.current_view is not None
        win.close()

    @pytest.mark.feature("F-GAME-PLAYFLOW-SHOWCASE-005", hash="74cde")
    @pytest.mark.constraint("F-GAME-PLAYFLOW-SHOWCASE-005-C-001", hash="e78f8")
    @pytest.mark.constraint("F-GAME-PLAYFLOW-SHOWCASE-005-C-002", hash="a6996")
    def test_game_full_lifecycle_and_draw_headless(self):
        """Test full game initialization, update loop, drawing, and scene transitions in headless mode."""
        import pyglet.gl.lib

        try:
            win = GameWindow(visible=False)
        except pyglet.gl.lib.GLException:
            # Skip physical drawing test if environment has no active OpenGL surface
            return

        try:
            win.setup()

            view = win.gameplay_view
            assert view is not None
            assert view.scene_manager.current_scene is not None
            assert view.scene_manager.current_scene.id == "room_street"

            # Verify scenery renderers and player drawable are initialized
            assert view.scene_section.player_drawable is not None
            assert len(view.scene_section._scenery_renderers) > 0

            # Verify scene draws and updates cleanly
            view.on_update(1.0 / 60.0)
            view.on_draw()

            # Simulate scene transition to alley and verify drawables
            from pacframework.core.events import SceneChangeRequestedEvent

            view.event_bus.publish(event=SceneChangeRequestedEvent(target_scene="room_alley"))
            assert view.scene_manager.current_scene.id == "room_alley"
            view.on_update(1.0 / 60.0)
            view.on_draw()
        finally:
            win.close()

    def test_main_function(self):
        with (
            patch("game.main.GameWindow") as mock_win_cls,
            patch("arcade.run") as mock_run,
        ):
            mock_win = MagicMock()
            mock_win_cls.return_value = mock_win
            main(visible=False)
            mock_win_cls.assert_called_once_with(visible=False)
            mock_win.setup.assert_called_once()
            mock_run.assert_called_once()
