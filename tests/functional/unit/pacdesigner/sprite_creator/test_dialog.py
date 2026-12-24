"""Unit tests for LpcSpriteCreatorDialog."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest
import yaml
from PySide6.QtWidgets import QFileDialog, QMessageBox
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

    @pytest.mark.constraint("F-DSN-LPC-SPRITE-CREATOR-005-C-004", hash="4723e")
    def test_dialog_export_reports_credits_and_warnings_in_completion_box(
        self,
        qtbot: QtBot,
        tmp_path: Path,
    ) -> None:
        """Export completion message lists <id>_credits.csv and <id>_credits.txt."""
        assets_dir = tmp_path / "assets"
        assets_dir.mkdir()
        (assets_dir / "CREDITS.csv").write_text(
            data=(
                "filename,notes,authors,licenses,urls\n"
                "body/bodies/male/light.png,,Stephen Challener,CC-BY-SA 3.0,https://example.org/body\n"
            ),
            encoding="utf-8",
        )
        def_path = tmp_path / "hero_definition.yaml"
        def_path.write_text(
            yaml.safe_dump({"character_id": "hero", "layers": ["body::bodies::male::light"]}),
            encoding="utf-8",
        )
        out_dir = tmp_path / "export"

        dialog = LpcSpriteCreatorDialog(assets_dir=assets_dir, default_dir=out_dir, definition_path=def_path)
        qtbot.addWidget(dialog)

        captured_messages: list[str] = []

        def fake_info(_parent: object, _title: str, text: str) -> QMessageBox.StandardButton:
            captured_messages.append(text)
            return QMessageBox.StandardButton.Ok

        with (
            patch("pacdesigner.sprite_creator.exporter._run_lpcg_build"),
            patch.object(QFileDialog, "getExistingDirectory", return_value=str(out_dir)),
            patch.object(QMessageBox, "information", side_effect=fake_info),
        ):
            dialog._on_export_clicked()

        assert (out_dir / "hero_credits.csv").is_file()
        assert (out_dir / "hero_credits.txt").is_file()
        assert len(captured_messages) == 1
        assert "hero_credits.csv" in captured_messages[0]
        assert "hero_credits.txt" in captured_messages[0]

        from pacdesigner.sprite_creator.exporter import ExportResult

        skipped_summary = dialog._format_export_summary(
            result=ExportResult(
                sheet_path=out_dir / "hero_sheet.png",
                definition_path=out_dir / "hero_definition.yaml",
                manifest_path=out_dir / "hero.yaml",
                credits_skipped_reason="CREDITS.csv not found",
            )
        )
        assert "Warning: CREDITS.csv not found" in skipped_summary

        unmatched_summary = dialog._format_export_summary(
            result=ExportResult(
                sheet_path=out_dir / "hero_sheet.png",
                definition_path=out_dir / "hero_definition.yaml",
                manifest_path=out_dir / "hero.yaml",
                credits_csv_path=out_dir / "hero_credits.csv",
                credits_txt_path=out_dir / "hero_credits.txt",
                unmatched_credit_layers=("custom/coat.png",),
            )
        )
        assert "Warning: Unmatched layers in CREDITS.csv: custom/coat.png" in unmatched_summary
