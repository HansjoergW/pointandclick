"""Unit tests for per-character Universal LPC credits resolver and exporter."""

from __future__ import annotations

import csv
from pathlib import Path

import pytest

from pacframework.core.assets.lpc_credits import (
    LPC_CREDITS_CSV_FIELDNAMES,
    LpcCreditEntry,
    LpcCreditsResolution,
    export_lpc_character_credits,
    format_lpc_credits_txt,
    load_lpc_credits_index,
    normalize_lpc_layer_path,
    resolve_lpc_credits,
)


class TestLpcCredits:
    """Tests for normalizing, resolving, formatting, and exporting LPC credits."""

    def test_normalize_lpc_layer_path_handles_colons_backslashes_and_png_suffix(self) -> None:
        """Converts ``::`` and Windows separators to POSIX ``.png`` relative paths."""
        assert normalize_lpc_layer_path(layer_path="body::bodies::male::light") == "body/bodies/male/light.png"
        assert normalize_lpc_layer_path(layer_path=r"\head\heads\human\male\light.png") == (
            "head/heads/human/male/light.png"
        )
        assert normalize_lpc_layer_path(layer_path="  /torso//clothes/shirt.PNG ") == "torso/clothes/shirt.PNG"
        assert normalize_lpc_layer_path(layer_path="   ") == ""

    def test_load_lpc_credits_index_validates_and_normalizes_keys(self, tmp_path: Path) -> None:
        """Loads valid CREDITS.csv rows and rejects missing, empty, or malformed files."""
        missing_path = tmp_path / "missing.csv"
        with pytest.raises(ValueError, match="not found or empty"):
            load_lpc_credits_index(credits_csv_path=missing_path)

        empty_path = tmp_path / "empty.csv"
        empty_path.write_text(data="", encoding="utf-8")
        with pytest.raises(ValueError, match="not found or empty"):
            load_lpc_credits_index(credits_csv_path=empty_path)

        bad_header = tmp_path / "bad_header.csv"
        bad_header.write_text(data="col_a,col_b\nx,y\n", encoding="utf-8")
        with pytest.raises(ValueError, match="missing required headers"):
            load_lpc_credits_index(credits_csv_path=bad_header)

        header_only = tmp_path / "header_only.csv"
        header_only.write_text(data="filename,notes,authors,licenses,urls\n", encoding="utf-8")
        with pytest.raises(ValueError, match="no valid attribution rows"):
            load_lpc_credits_index(credits_csv_path=header_only)

        valid_csv = tmp_path / "CREDITS.csv"
        valid_csv.write_text(
            data=(
                "filename,notes,authors,licenses,urls\n"
                r"\body\bodies\male\light.png,Base body,Stephen Challener,CC-BY-SA 3.0,https://example.org/body" + "\n"
                "torso/clothes/longsleeve,Shirt pack,bluecarrot16,GPL 3.0,https://example.org/shirt\n"
            ),
            encoding="utf-8",
        )
        index = load_lpc_credits_index(credits_csv_path=valid_csv)
        assert set(index.keys()) == {"body/bodies/male/light.png", "torso/clothes/longsleeve"}
        assert index["body/bodies/male/light.png"].authors == "Stephen Challener"
        assert index["torso/clothes/longsleeve"].urls == "https://example.org/shirt"

    def test_resolve_lpc_credits_exact_stem_parent_fallback_and_deduplication(self) -> None:
        """Resolves exact, stem, and parent folder prefix matches while deduplicating."""
        index = {
            "body/bodies/male/light.png": LpcCreditEntry(
                filename="body/bodies/male/light.png",
                notes="",
                authors="Stephen Challener",
                licenses="CC-BY-SA 3.0",
                urls="https://example.org/body",
            ),
            "head/heads/human/male/light": LpcCreditEntry(
                filename="head/heads/human/male/light",
                notes="Stem entry",
                authors="bluecarrot16",
                licenses="CC-BY-SA 3.0",
                urls="",
            ),
            "torso/clothes/longsleeve": LpcCreditEntry(
                filename="torso/clothes/longsleeve",
                notes="Folder prefix entry",
                authors="David Conway Jr.",
                licenses="GPL 3.0",
                urls="https://example.org/torso",
            ),
        }

        resolution = resolve_lpc_credits(
            layers=[
                "body::bodies::male::light",
                "head::heads::human::male::light",
                "torso::clothes::longsleeve::male::white",
                "torso::clothes::longsleeve::male::blue",
                "custom::mod::cape",
                "custom::mod::cape",
                "  ",
            ],
            credits_index=index,
        )

        assert [entry.filename for entry in resolution.matched_entries] == [
            "body/bodies/male/light.png",
            "head/heads/human/male/light",
            "torso/clothes/longsleeve",
        ]
        assert resolution.unmatched_layers == ("custom/mod/cape.png",)

    def test_format_lpc_credits_txt_renders_matched_and_unmatched_sections(self) -> None:
        """Formats human-readable attribution text for matched, empty, and unmatched states."""
        resolution = LpcCreditsResolution(
            matched_entries=(
                LpcCreditEntry(
                    filename="body/bodies/male/light.png",
                    notes="Original base",
                    authors="Stephen Challener",
                    licenses="CC-BY-SA 3.0",
                    urls="https://example.org/body",
                ),
            ),
            unmatched_layers=("custom/hat.png",),
        )
        txt = format_lpc_credits_txt(character_id="detective", resolution=resolution)
        assert "LPC Credits for detective" in txt
        assert "- body/bodies/male/light.png" in txt
        assert "  Authors: Stephen Challener" in txt
        assert "  Licenses: CC-BY-SA 3.0" in txt
        assert "  URLs: https://example.org/body" in txt
        assert "  Notes: Original base" in txt
        assert "Unmatched Layers:" in txt
        assert "- custom/hat.png" in txt
        assert "\r\n" not in txt

        empty_txt = format_lpc_credits_txt(
            character_id="custom_npc",
            resolution=LpcCreditsResolution(matched_entries=(), unmatched_layers=("custom/body.png",)),
        )
        assert "No matching attributions found in CREDITS.csv." in empty_txt
        assert "- custom/body.png" in empty_txt

    def test_export_lpc_character_credits_writes_csv_and_txt(self, tmp_path: Path) -> None:
        """Writes canonical CSV and human-readable TXT files alongside unmatched warnings."""
        assets_dir = tmp_path / "assets"
        assets_dir.mkdir()
        (assets_dir / "CREDITS.csv").write_text(
            data=(
                "filename,notes,authors,licenses,urls\n"
                "body/bodies/male/light.png,,Stephen Challener,CC-BY-SA 3.0,https://example.org/body\n"
                "hair/short,Hair pack,Manuel Riecke,CC-BY-SA 3.0,https://example.org/hair\n"
            ),
            encoding="utf-8",
        )
        out_dir = tmp_path / "out"

        result = export_lpc_character_credits(
            character_id="hero",
            assets_dir=assets_dir,
            layers=["body::bodies::male::light", "hair::short::adult::black", "custom::scarf"],
            output_dir=out_dir,
        )

        assert result.skipped_reason is None
        assert result.matched_count == 2
        assert result.unmatched_layers == ("custom/scarf.png",)
        assert result.csv_path == out_dir / "hero_credits.csv"
        assert result.txt_path == out_dir / "hero_credits.txt"
        assert result.csv_path is not None
        assert result.csv_path.is_file()
        assert result.txt_path is not None
        assert result.txt_path.is_file()
        assert b"\r\n" not in result.csv_path.read_bytes()
        assert b"\r\n" not in result.txt_path.read_bytes()

        with result.csv_path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(f=handle)
            assert tuple(reader.fieldnames or ()) == LPC_CREDITS_CSV_FIELDNAMES
            rows = list(reader)
        assert len(rows) == 2
        assert rows[0]["filename"] == "body/bodies/male/light.png"
        assert rows[1]["filename"] == "hair/short"

        txt_content = result.txt_path.read_text(encoding="utf-8")
        assert "LPC Credits for hero" in txt_content
        assert "Stephen Challener" in txt_content
        assert "Unmatched Layers:" in txt_content
        assert "- custom/scarf.png" in txt_content

    def test_export_lpc_character_credits_warns_and_skips_when_credits_missing(
        self,
        tmp_path: Path,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        """Skips credits export cleanly with a warning if CREDITS.csv is missing."""
        assets_dir = tmp_path / "empty_assets"
        assets_dir.mkdir()
        out_dir = tmp_path / "out"

        with caplog.at_level("WARNING"):
            result = export_lpc_character_credits(
                character_id="hero",
                assets_dir=assets_dir,
                layers=["body::bodies::male::light"],
                output_dir=out_dir,
            )

        assert result.csv_path is None
        assert result.txt_path is None
        assert result.matched_count == 0
        assert result.unmatched_layers == ()
        assert result.skipped_reason is not None
        assert "Skipping per-character LPC credits export" in result.skipped_reason
        assert not (out_dir / "hero_credits.csv").exists()
        assert not (out_dir / "hero_credits.txt").exists()
