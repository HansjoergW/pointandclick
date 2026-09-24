"""Functional tests for SaveSlotCardRenderer."""

from datetime import datetime
from unittest.mock import MagicMock

import arcade

from pacframework.core.savegame.models import SaveMetadataModel
from pacframework.presentation.ui.save_slot_card import SaveSlotCardRenderer


class TestSaveSlotCardRenderer:
    """Test suite for SaveSlotCardRenderer."""

    def test_get_tile_rect(self):
        renderer = SaveSlotCardRenderer(screen_width=640, screen_height=360)
        rect_0 = renderer.get_tile_rect(index=0)
        assert rect_0.left == 30
        assert rect_0.width > 0
        assert rect_0.height > 0

        # Slot 5 is in row 0 (bottom)
        rect_5 = renderer.get_tile_rect(index=5)
        assert rect_5.bottom == 50

    def test_draw_slot_card_empty(self, monkeypatch):
        mock_rect_filled = MagicMock()
        mock_rect_outline = MagicMock()
        mock_text = MagicMock()
        monkeypatch.setattr(arcade, "draw_rect_filled", mock_rect_filled)
        monkeypatch.setattr(arcade, "draw_rect_outline", mock_rect_outline)
        monkeypatch.setattr(arcade, "draw_text", mock_text)

        renderer = SaveSlotCardRenderer(screen_width=640, screen_height=360)
        rect = renderer.get_tile_rect(index=0)
        renderer.draw_slot_card(
            slot_id="slot_01",
            index=1,
            rect=rect,
            meta=None,
            is_selected=False,
            thumbnail_tex=None,
        )
        assert mock_rect_filled.called
        assert mock_rect_outline.called
        assert mock_text.called

    def test_draw_slot_card_occupied(self, monkeypatch):
        mock_rect_filled = MagicMock()
        mock_rect_outline = MagicMock()
        mock_text = MagicMock()
        mock_texture_rect = MagicMock()
        monkeypatch.setattr(arcade, "draw_rect_filled", mock_rect_filled)
        monkeypatch.setattr(arcade, "draw_rect_outline", mock_rect_outline)
        monkeypatch.setattr(arcade, "draw_text", mock_text)
        monkeypatch.setattr(arcade, "draw_texture_rect", mock_texture_rect)

        renderer = SaveSlotCardRenderer(screen_width=640, screen_height=360)
        rect = renderer.get_tile_rect(index=0)
        meta = SaveMetadataModel(
            slot_id="slot_01",
            scene_id="room_street",
            scene_title="Dark Street",
            timestamp=datetime(2026, 1, 1, 12, 0),
        )
        mock_tex = MagicMock()
        renderer.draw_slot_card(
            slot_id="slot_01",
            index=1,
            rect=rect,
            meta=meta,
            is_selected=True,
            thumbnail_tex=mock_tex,
        )
        assert mock_texture_rect.called
