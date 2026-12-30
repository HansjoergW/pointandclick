"""Unit tests for PACMainMenuView rendering, input navigation, Load modal, and language cycling."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import arcade
import pytest
from PIL import Image

from pacframework.builder.environment_builder import GameEnvironmentBuilder
from pacframework.core.context import GameContext
from pacframework.core.engine import AssetConfig, MainMenuConfig, PACGameConfig
from pacframework.core.i18n.models import LanguageInfo
from pacframework.presentation.views import MainMenuViewProtocol, PACMainMenuView


def _build_test_context(
    tmp_path: Path,
    *,
    languages: list[LanguageInfo] | None = None,
    main_menu: MainMenuConfig | None = None,
) -> GameContext:
    """Create a headless GameContext with optional multi-language i18n manifest."""
    assets = tmp_path / "assets"
    (assets / "scenes").mkdir(parents=True)
    (assets / "shared" / "inventory").mkdir(parents=True)
    (assets / "shared" / "inventory" / "items.yaml").write_text("items: []\n", encoding="utf-8")

    if languages:
        i18n_dir = assets / "shared" / "i18n"
        i18n_dir.mkdir(parents=True)
        manifest_lines = [f"default_language: {languages[0].code}", "languages:"]
        for lang in languages:
            manifest_lines.extend(
                [
                    f"  - code: {lang.code}",
                    f"    name: {lang.name}",
                    f"    english_name: {lang.english_name}",
                ]
            )
            lang_dir = i18n_dir / lang.code
            lang_dir.mkdir(parents=True)
            play_label = "Spielen" if lang.code == "de" else "Play"
            load_label = "Laden" if lang.code == "de" else "Load"
            quit_label = "Beenden" if lang.code == "de" else "Quit"
            lang_label = f"Sprache: {lang.name}" if lang.code == "de" else f"Language: {lang.name}"
            (lang_dir / "ui.yaml").write_text(
                f"ui.menu.play: {play_label}\n"
                f"ui.menu.load: {load_label}\n"
                f"ui.menu.quit: {quit_label}\n"
                f"ui.menu.language: '{lang_label}'\n",
                encoding="utf-8",
            )
        (i18n_dir / "i18n_manifest.yaml").write_text("\n".join(manifest_lines) + "\n", encoding="utf-8")

    config = PACGameConfig(
        assets=AssetConfig(assets_dir=assets),
        main_menu=main_menu or MainMenuConfig(),
    )
    return GameEnvironmentBuilder.build_context_default(config=config)


class TestPACMainMenuView:
    """Unit tests covering PACMainMenuView layout, actions, language cycle, and modal routing."""

    @pytest.mark.feature("F-FW-UI-HUD-007", hash="bcc5d")
    @pytest.mark.constraint("F-FW-UI-HUD-007-C-001", hash="22b60")
    def test_title_background_and_protocol_conformance(self, tmp_path: Path) -> None:
        """Verify declarative title override, background texture loading, and protocol conformance."""
        bg_rel = "shared/ui/menu_bg.png"
        bg_file = tmp_path / "assets" / bg_rel
        bg_file.parent.mkdir(parents=True)
        Image.new("RGBA", (32, 18), (40, 50, 70, 255)).save(bg_file)

        ctx = _build_test_context(
            tmp_path,
            main_menu=MainMenuConfig(title="Secret of Deadwood", background_image=bg_rel),
        )
        view = PACMainMenuView(
            context=ctx,
            on_play=MagicMock(),
            on_load_slot=MagicMock(),
            on_quit=MagicMock(),
        )
        assert isinstance(view, MainMenuViewProtocol)
        assert view.title_text == "Secret of Deadwood"

        view.setup()
        assert view.background_texture is not None

        with (
            patch("arcade.draw_texture_rect") as mock_tex,
            patch("arcade.draw_rect_filled"),
            patch("arcade.draw_rect_outline"),
            patch("arcade.draw_text"),
            patch.object(view, "clear"),
        ):
            view.on_draw()
            mock_tex.assert_called_once()

    @pytest.mark.feature("F-FW-UI-HUD-007", hash="bcc5d")
    @pytest.mark.constraint("F-FW-UI-HUD-007-C-001", hash="22b60")
    def test_missing_background_falls_back_cleanly(self, tmp_path: Path) -> None:
        """Verify missing background image logs warning and falls back to backdrop rectangle."""
        ctx = _build_test_context(
            tmp_path,
            main_menu=MainMenuConfig(background_image="shared/ui/does_not_exist.png"),
        )
        view = PACMainMenuView(
            context=ctx,
            on_play=MagicMock(),
            on_load_slot=MagicMock(),
            on_quit=MagicMock(),
        )
        view.setup()
        assert view.background_texture is None
        assert view.title_text == ctx.config.window.title

        with (
            patch("arcade.draw_rect_filled") as mock_rect,
            patch("arcade.draw_rect_outline"),
            patch("arcade.draw_text"),
            patch.object(view, "clear"),
        ):
            view.on_draw()
            assert mock_rect.call_count >= 1

    @pytest.mark.feature("F-FW-UI-HUD-007", hash="bcc5d")
    @pytest.mark.constraint("F-FW-UI-HUD-007-C-002", hash="fbe01")
    def test_play_load_and_quit_mouse_and_keyboard_flows(self, tmp_path: Path) -> None:
        """Verify Play, Load modal (open/select/escape), and Quit via mouse and keyboard."""
        ctx = _build_test_context(tmp_path)
        on_play = MagicMock()
        on_load = MagicMock()
        on_quit = MagicMock()

        view = PACMainMenuView(
            context=ctx,
            on_play=on_play,
            on_load_slot=on_load,
            on_quit=on_quit,
        )
        view.setup()

        # Click Play button
        px, py = view.get_button_center(action_id="play")
        view.on_mouse_motion(int(px), int(py), 0, 0)
        assert view.selected_index == 0
        view.on_mouse_press(int(px), int(py), arcade.MOUSE_BUTTON_LEFT, 0)
        on_play.assert_called_once()

        # Open Load modal via keyboard navigation (DOWN -> ENTER)
        view.on_key_press(arcade.key.DOWN, 0)
        assert view.selected_index == 1
        view.on_key_press(arcade.key.ENTER, 0)
        assert view.is_load_modal_open is True

        # While Load modal is open, clicks on Play behind the modal must not trigger Play
        view.on_mouse_press(int(px), int(py), arcade.MOUSE_BUTTON_LEFT, 0)
        on_play.assert_called_once()

        # Pressing ESCAPE closes the Load modal and returns to menu
        view.on_key_press(arcade.key.ESCAPE, 0)
        assert view.is_load_modal_open is False

        # Confirming a slot inside the Load modal delegates to on_load_slot and closes modal
        lx, ly = view.get_button_center(action_id="load")
        view.on_mouse_press(int(lx), int(ly), arcade.MOUSE_BUTTON_LEFT, 0)
        assert view.is_load_modal_open is True
        view._handle_load_slot(slot_id="slot_1")
        assert view.is_load_modal_open is False
        on_load.assert_called_once_with(slot_id="slot_1")

        # Click Quit button
        qx, qy = view.get_button_center(action_id="quit")
        view.on_mouse_press(int(qx), int(qy), arcade.MOUSE_BUTTON_LEFT, 0)
        on_quit.assert_called_once()

    @pytest.mark.feature("F-FW-UI-HUD-007", hash="bcc5d")
    @pytest.mark.constraint("F-FW-UI-HUD-007-C-003", hash="82fac")
    def test_language_button_hidden_for_single_language_and_cycles_for_multi_language(self, tmp_path: Path) -> None:
        """Verify Language button is omitted with <=1 language and cycles live when >1 language."""
        single_ctx = _build_test_context(
            tmp_path / "single",
            languages=[LanguageInfo(code="en", name="English", english_name="English")],
        )
        single_view = PACMainMenuView(
            context=single_ctx,
            on_play=MagicMock(),
            on_load_slot=MagicMock(),
            on_quit=MagicMock(),
        )
        assert [action_id for action_id, _ in single_view.buttons] == ["play", "load", "quit"]
        with pytest.raises(KeyError):
            single_view.get_button_center(action_id="language")

        multi_ctx = _build_test_context(
            tmp_path / "multi",
            languages=[
                LanguageInfo(code="en", name="English", english_name="English"),
                LanguageInfo(code="de", name="Deutsch", english_name="German"),
            ],
        )
        multi_view = PACMainMenuView(
            context=multi_ctx,
            on_play=MagicMock(),
            on_load_slot=MagicMock(),
            on_quit=MagicMock(),
        )
        multi_view.setup()
        assert dict(multi_view.buttons) == {
            "play": "Play",
            "load": "Load",
            "language": "Language: English",
            "quit": "Quit",
        }

        # Click Language button -> switches to German and refreshes all button labels live
        assert multi_ctx.loc is not None
        lang_x, lang_y = multi_view.get_button_center(action_id="language")
        multi_view.on_mouse_press(int(lang_x), int(lang_y), arcade.MOUSE_BUTTON_LEFT, 0)
        assert multi_ctx.loc.current_language == "de"
        assert dict(multi_view.buttons) == {
            "play": "Spielen",
            "load": "Laden",
            "language": "Sprache: Deutsch",
            "quit": "Beenden",
        }

        # Click again -> wraps back to English
        multi_view.on_mouse_press(int(lang_x), int(lang_y), arcade.MOUSE_BUTTON_LEFT, 0)
        assert multi_ctx.loc.current_language == "en"
        assert dict(multi_view.buttons)["play"] == "Play"

        # on_hide_view detaches listener cleanly
        multi_view.on_hide_view()
