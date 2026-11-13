"""Unit tests for LpcSpriteCreatorDialog."""

from __future__ import annotations

from pathlib import Path

import yaml
from pytestqt.qtbot import QtBot

from pacdesigner.sprite_creator.dialog import LpcSpriteCreatorDialog


class TestLpcSpriteCreatorDialog:
    """Tests for LpcSpriteCreatorDialog 4-column UI and definition loading."""

    def test_dialog_loads_definition_and_populates_columns(self, qtbot: QtBot, tmp_path: Path) -> None:
        """Dialog restores character_id and active layer counts from *_definition.yaml."""
        def_path = tmp_path / "hero_definition.yaml"
        def_path.write_text(
            yaml.safe_dump({"character_id": "hero", "layers": ["body::bodies::male::light"]}),
            encoding="utf-8",
        )

        dialog = LpcSpriteCreatorDialog(assets_dir=tmp_path, default_dir=tmp_path, definition_path=def_path)
        qtbot.addWidget(dialog)

        assert dialog._char_id_edit.text() == "hero"
        assert dialog._main_list.count() == 25
        assert dialog._asset_list.item(0).text() == "<Not Selected>"
