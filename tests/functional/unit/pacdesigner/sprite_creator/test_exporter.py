"""Unit tests for LPC definition loader and spritesheet/manifest exporter."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import yaml

from pacdesigner.sprite_creator.exporter import build_sprite_manifest, export_sprite, load_definition


class TestLpcExporter:
    """Tests for load_definition, build_sprite_manifest, and export_sprite."""

    def test_load_definition_parses_character_and_layers(self, tmp_path: Path) -> None:
        """load_definition extracts character_id and ordered layers."""
        def_file = tmp_path / "hero_definition.yaml"
        def_file.write_text(
            yaml.safe_dump({"character_id": "hero", "layers": ["body::bodies::male::light", "hair::buzzcut::black"]}),
            encoding="utf-8",
        )
        char_id, layers = load_definition(path=def_file)
        assert char_id == "hero"
        assert layers == ["body::bodies::male::light", "hair::buzzcut::black"]

    def test_build_sprite_manifest_standard_vs_extended(self) -> None:
        """Standard manifest includes idle/wait/loop/walk; extended adds combat/hurt."""
        std = build_sprite_manifest(character_id="npc", include_extended=False)
        assert std["sprite_id"] == "npc"
        assert std["image"] == "npc_sheet.png"
        assert "loop" in std["animations"]
        assert "walk_south" in std["animations"]
        assert "hurt" not in std["animations"]

        ext = build_sprite_manifest(character_id="npc", include_extended=True)
        assert "hurt" in ext["animations"]
        assert "slash_east" in ext["animations"]

    def test_export_sprite_writes_yaml_and_invokes_builder(self, tmp_path: Path) -> None:
        """export_sprite writes definition and manifest YAMLs and calls _run_lpcg_build."""
        out_dir = tmp_path / "out"
        with patch("pacdesigner.sprite_creator.exporter._run_lpcg_build") as mock_build:
            result = export_sprite(
                character_id="detective",
                assets_dir=tmp_path / "assets",
                output_dir=out_dir,
                layers=["body::bodies::male::light"],
                include_extended=True,
            )

        assert result.definition_path.exists()
        assert result.manifest_path.exists()
        raw_manifest = result.manifest_path.read_text(encoding="utf-8")
        assert "- [0, 8]" in raw_manifest
        assert "- - 0" not in raw_manifest
        assert result.credits_csv_path is None
        assert result.credits_txt_path is None
        assert result.credits_skipped_reason is not None
        mock_build.assert_called_once()

    def test_export_sprite_writes_per_character_credits_and_unmatched_layers(self, tmp_path: Path) -> None:
        """export_sprite exports <id>_credits.csv and <id>_credits.txt when CREDITS.csv exists."""
        assets_dir = tmp_path / "assets"
        assets_dir.mkdir()
        (assets_dir / "CREDITS.csv").write_text(
            data=(
                "filename,notes,authors,licenses,urls\n"
                "body/bodies/male/light.png,,Stephen Challener,CC-BY-SA 3.0,https://example.org/body\n"
            ),
            encoding="utf-8",
        )
        out_dir = tmp_path / "out"
        with patch("pacdesigner.sprite_creator.exporter._run_lpcg_build"):
            result = export_sprite(
                character_id="detective",
                assets_dir=assets_dir,
                output_dir=out_dir,
                layers=["body::bodies::male::light", "custom::coat"],
                include_extended=False,
            )

        assert result.credits_skipped_reason is None
        assert result.credits_csv_path == out_dir / "detective_credits.csv"
        assert result.credits_txt_path == out_dir / "detective_credits.txt"
        assert result.credits_csv_path is not None
        assert result.credits_csv_path.is_file()
        assert result.credits_txt_path is not None
        assert result.credits_txt_path.is_file()
        assert result.unmatched_credit_layers == ("custom/coat.png",)
        assert "Stephen Challener" in result.credits_csv_path.read_text(encoding="utf-8")
        assert "- custom/coat.png" in result.credits_txt_path.read_text(encoding="utf-8")
