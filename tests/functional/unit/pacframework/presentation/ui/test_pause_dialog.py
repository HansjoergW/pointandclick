import pytest

from pacframework.core.i18n.localization_manager import LocalizationManager
from pacframework.presentation.ui.pause_dialog import PauseModalUI


class TestPauseModalUI:
    """Tests for PauseModalUI overlay and modal pause behavior."""

    def test_pause_modal_initial_state(self):
        pause = PauseModalUI(screen_width=640, screen_height=360)
        assert pause.enabled is False
        assert pause.is_visible is False
        assert pause.is_open is False
        assert pause.is_modal is True
        assert pause.pauses_gameplay is True
        assert pause.priority == 1000

    @pytest.mark.constraint("F-FW-UI-HUD-002-C-003", hash="da3ef")
    def test_pause_modal_open_and_close(self):
        closed = False

        def _on_close():
            nonlocal closed
            closed = True

        pause = PauseModalUI(screen_width=640, screen_height=360, on_close=_on_close)
        pause.open()
        assert pause.enabled is True
        assert pause.is_visible is True
        assert pause.is_open is True

        pause.close()
        assert pause.enabled is False
        assert pause.is_visible is False
        assert pause.is_open is False
        assert closed is True

        # Redundant close does not re-invoke callback
        closed = False
        pause.close()
        assert closed is False

    def test_pause_modal_mouse_interaction(self):
        closed = False

        def _on_close():
            nonlocal closed
            closed = True

        pause = PauseModalUI(screen_width=640, screen_height=360, on_close=_on_close)

        # Mouse press when closed does not handle
        assert pause.on_mouse_press(x=100.0, y=100.0, button=1, modifiers=0) is False

        # Open and click resumes
        pause.open()
        assert pause.on_mouse_press(x=100.0, y=100.0, button=1, modifiers=0) is True
        assert pause.enabled is False
        assert closed is True

        # Mouse motion / release when enabled absorbs event
        pause.open()
        assert pause.on_mouse_motion(x=10.0, y=10.0, dx=1.0, dy=1.0) is True
        assert pause.on_mouse_release(x=10.0, y=10.0, button=1, modifiers=0) is True

    def test_pause_modal_key_press_interaction(self):
        import arcade

        pause = PauseModalUI(screen_width=640, screen_height=360)
        assert pause.on_key_press(symbol=arcade.key.SPACE, modifiers=0) is False

        # Test resuming keys
        for key in (arcade.key.SPACE, arcade.key.ESCAPE, arcade.key.ENTER, arcade.key.P):
            pause.open()
            res = pause.on_key_press(symbol=key, modifiers=0)
            assert res is True
            assert pause.enabled is False

        # Test non-resuming key consumes event without closing
        pause.open()
        res = pause.on_key_press(symbol=arcade.key.X, modifiers=0)
        assert res is True
        assert pause.enabled is True

    def test_pause_modal_draw_and_update(self):
        pause = PauseModalUI(screen_width=640, screen_height=360)
        # Update is safe no-op
        pause.update(delta_time=0.1)

        # Draw when disabled returns early
        pause.enabled = False
        pause.on_draw()

        # Draw when enabled runs headless-safe try/except
        pause.enabled = True
        pause.on_draw()

    def test_pause_modal_localization(self, tmp_path):
        i18n_dir = tmp_path / "i18n"
        i18n_dir.mkdir()
        manifest_data = (
            '{"default_language": "en", "languages": ['
            '{"code": "en", "name": "English", "english_name": "English"}, '
            '{"code": "de", "name": "Deutsch", "english_name": "German"}'
            "]}"
        )
        (i18n_dir / "i18n_manifest.json").write_text(manifest_data, encoding="utf-8")
        de_dir = i18n_dir / "de"
        de_dir.mkdir()
        (de_dir / "ui.json").write_text(
            '{"ui.pause.title": "SPIEL PAUSIERT", "ui.pause.resume_hint": "Fortsetzen"}', encoding="utf-8"
        )

        loc = LocalizationManager(i18n_dir=i18n_dir, default_language="de")
        pause = PauseModalUI(screen_width=640, screen_height=360, loc=loc)
        pause.enabled = True
        pause.on_draw()
