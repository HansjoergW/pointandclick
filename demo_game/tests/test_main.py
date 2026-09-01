"""Unit tests for the Game application entry point and GameWindow."""

from unittest.mock import MagicMock, patch

from game.main import GameWindow, main


class TestGameMain:
    """Tests for GameWindow initialization, viewport resize, setup and main function."""

    def test_game_window_headless(self):
        win = GameWindow()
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

    def test_main_function(self):
        with (
            patch("game.main.GameWindow") as mock_win_cls,
            patch("arcade.run") as mock_run,
        ):
            mock_win = MagicMock()
            mock_win_cls.return_value = mock_win
            main()
            mock_win_cls.assert_called_once()
            mock_win.setup.assert_called_once()
            mock_run.assert_called_once()
