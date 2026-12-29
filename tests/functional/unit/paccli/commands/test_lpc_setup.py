"""Unit tests for the pure-Python Universal LPC spritesheet setup service."""

from __future__ import annotations

import subprocess
from pathlib import Path
from unittest.mock import patch

import pytest
import yaml
from PIL import Image

from paccli.commands.lpc_setup import (
    DEFAULT_EXAMPLE_CHARACTERS,
    LPC_SHEET_SIZE,
    ExampleCharacterSpec,
    clone_ulpc_repository,
    composite_lpc_layers,
    copy_license_and_credits,
    flatten_ulpc_spritesheets,
    generate_background_png,
    generate_example_spritesheets,
    setup_lpc_assets,
    verify_lpc_assets_dir,
)
from pacframework.rendering.animation.models import SpriteManifestModel


def _write_png(
    path: Path, *, size: tuple[int, int] = LPC_SHEET_SIZE, color: tuple[int, int, int, int] = (255, 0, 0, 255)
) -> None:
    """Create a synthetic RGBA PNG image at ``path``."""
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new(mode="RGBA", size=size, color=color).save(path)


def _populate_fake_ulpc_repo(repo_root: Path) -> None:
    """Build a minimal synthetic ULPC repository layout including universal/ folders and example layers."""
    sprites = repo_root / "spritesheets"

    # Flattening test: universal/ present + sibling walk/ should be ignored
    _write_png(sprites / "body" / "bodies" / "skeleton" / "universal" / "bone.png")
    _write_png(sprites / "body" / "bodies" / "skeleton" / "walk" / "bone.png")

    # Extended-height sheet (>1344px) must NOT be filtered out
    _write_png(sprites / "body" / "bodies" / "female" / "extended.png", size=(832, 2944))

    # All layers required by DEFAULT_EXAMPLE_CHARACTERS (covers body, head, eyes, beards, feet, legs, torso, hair, hat)
    for spec in DEFAULT_EXAMPLE_CHARACTERS:
        for layer in spec.layers:
            layer_png = sprites.joinpath(*layer.split("::")).with_suffix(".png")
            _write_png(layer_png, color=(120, 180, 220, 255))

    # Upstream CREDITS.csv and license files
    (repo_root / "CREDITS.csv").write_text(
        data="filename,notes,authors,licenses\nbody/bodies/male/light.png,,Stephen Challener,CC-BY-SA 3.0\n",
        encoding="utf-8",
    )
    (repo_root / "LICENSE").write_text(data="Dual licensed CC-BY-SA 3.0 / GPL 3.0\n", encoding="utf-8")
    (repo_root / "cc-by-sa-3_0.txt").write_text(data="CC-BY-SA 3.0\n", encoding="utf-8")
    (repo_root / "gpl-3_0.txt").write_text(data="GPL 3.0\n", encoding="utf-8")


class TestLpcSetupService:
    """Tests for LPC repository cloning, flattening, licensing, verification, and example generation."""

    @pytest.mark.feature("F-FW-LPC-CLI-001", hash="71adc")
    @pytest.mark.constraint("F-FW-LPC-CLI-001-C-001", hash="1fd5d")
    def test_flatten_ulpc_spritesheets_flattens_universal_and_keeps_extended(self, tmp_path: Path) -> None:
        """Flattens universal/ folders, skips sibling animation folders, and preserves >1344px sheets."""
        repo = tmp_path / "repo"
        _populate_fake_ulpc_repo(repo)
        out = tmp_path / "out"

        count = flatten_ulpc_spritesheets(source_spritesheets_dir=repo / "spritesheets", target_assets_dir=out)

        assert count > 0
        assert (out / "body" / "bodies" / "skeleton" / "bone.png").is_file()
        assert not (out / "body" / "bodies" / "skeleton" / "walk" / "bone.png").exists()
        assert not (out / "body" / "bodies" / "skeleton" / "universal").exists()
        extended = out / "body" / "bodies" / "female" / "extended.png"
        assert extended.is_file()
        assert Image.open(fp=extended).size == (832, 2944)

    def test_flatten_missing_source_raises(self, tmp_path: Path) -> None:
        """Raises FileNotFoundError when source spritesheets directory does not exist."""
        with pytest.raises(FileNotFoundError, match="Upstream spritesheets directory not found"):
            flatten_ulpc_spritesheets(
                source_spritesheets_dir=tmp_path / "missing",
                target_assets_dir=tmp_path / "out",
            )

    @pytest.mark.constraint("F-FW-LPC-CLI-001-C-001", hash="1fd5d")
    def test_clone_ulpc_repository_handles_missing_git_and_failure(self, tmp_path: Path) -> None:
        """Raises clear RuntimeError when git is missing or returns non-zero."""
        with (
            patch("paccli.commands.lpc_setup.subprocess.run", side_effect=FileNotFoundError),
            pytest.raises(RuntimeError, match="Git executable not found"),
        ):
            clone_ulpc_repository(target_dir=tmp_path / "repo")

        err = subprocess.CalledProcessError(returncode=128, cmd=["git"], stderr="network error")
        with (
            patch("paccli.commands.lpc_setup.subprocess.run", side_effect=err),
            pytest.raises(RuntimeError, match="Failed to clone LPC repository"),
        ):
            clone_ulpc_repository(target_dir=tmp_path / "repo")

    @pytest.mark.constraint("F-FW-LPC-CLI-001-C-002", hash="22db5")
    def test_copy_license_and_generate_background_png(self, tmp_path: Path) -> None:
        """Copies CREDITS.csv + license files and creates transparent 832x1344 background.png."""
        repo = tmp_path / "repo"
        _populate_fake_ulpc_repo(repo)
        out = tmp_path / "assets"

        copied = copy_license_and_credits(repo_root=repo, target_assets_dir=out)
        bg = generate_background_png(target_assets_dir=out)

        assert copied == ("CREDITS.csv", "LICENSE", "cc-by-sa-3_0.txt", "gpl-3_0.txt")
        for fname in copied:
            assert (out / fname).is_file()
        with Image.open(fp=bg) as img:
            assert img.mode == "RGBA"
            assert img.size == LPC_SHEET_SIZE
            assert img.getbbox() is None

    @pytest.mark.constraint("F-FW-LPC-CLI-001-C-003", hash="aeade")
    def test_verify_lpc_assets_dir_detects_missing_and_valid_states(self, tmp_path: Path) -> None:
        """Verification reports missing items on incomplete dir and passes on complete dir."""
        empty_report = verify_lpc_assets_dir(assets_dir=tmp_path / "empty")
        assert "background.png" in empty_report.missing_items
        assert any("CREDITS.csv" in item for item in empty_report.missing_items)
        assert "category:body" in empty_report.missing_items

        repo = tmp_path / "repo"
        _populate_fake_ulpc_repo(repo)
        out = tmp_path / "complete"
        flatten_ulpc_spritesheets(source_spritesheets_dir=repo / "spritesheets", target_assets_dir=out)
        copy_license_and_credits(repo_root=repo, target_assets_dir=out)
        generate_background_png(target_assets_dir=out)

        valid_report = verify_lpc_assets_dir(assets_dir=out)
        assert valid_report.missing_items == ()
        assert valid_report.credits_rows == 1
        assert valid_report.category_count >= 5
        assert valid_report.png_count > 0

    @pytest.mark.constraint("F-FW-LPC-CLI-001-C-005", hash="cceeb")
    def test_generate_example_spritesheets_and_missing_layer_error(self, tmp_path: Path) -> None:
        """Composites example PNGs, writes definitions and validated SpriteManifestModel YAMLs."""
        repo = tmp_path / "repo"
        _populate_fake_ulpc_repo(repo)
        out = tmp_path / "assets"
        flatten_ulpc_spritesheets(source_spritesheets_dir=repo / "spritesheets", target_assets_dir=out)

        generated = generate_example_spritesheets(assets_dir=out)
        assert len(generated) == len(DEFAULT_EXAMPLE_CHARACTERS)

        for spec, sheet_path in zip(DEFAULT_EXAMPLE_CHARACTERS, generated, strict=True):
            assert sheet_path.is_file()
            with Image.open(fp=sheet_path) as img:
                assert img.size == LPC_SHEET_SIZE
                assert img.mode == "RGBA"
                assert img.getbbox() is not None

            manifest_path = sheet_path.parent / f"{spec.character_id}.yaml"
            definition_path = sheet_path.parent / f"{spec.character_id}_definition.yaml"
            assert manifest_path.is_file()
            assert definition_path.is_file()
            raw_manifest = manifest_path.read_text(encoding="utf-8")
            assert "- [0, 8]" in raw_manifest
            assert "- - 0" not in raw_manifest
            manifest = SpriteManifestModel.model_validate(yaml.safe_load(raw_manifest))
            assert manifest.sprite_id == spec.character_id

        with pytest.raises(FileNotFoundError, match="LPC layer PNG not found"):
            composite_lpc_layers(
                assets_dir=out,
                layers=("body::missing::layer",),
                output_png=tmp_path / "fail.png",
            )

    @pytest.mark.constraint("F-FW-LPC-CLI-001-C-006", hash="77fa7")
    def test_generate_example_spritesheets_exports_per_character_credits(self, tmp_path: Path) -> None:
        """Example generation writes <id>_credits.csv and <id>_credits.txt when CREDITS.csv exists."""
        repo = tmp_path / "repo"
        _populate_fake_ulpc_repo(repo)
        out = tmp_path / "assets"
        flatten_ulpc_spritesheets(source_spritesheets_dir=repo / "spritesheets", target_assets_dir=out)
        copy_license_and_credits(repo_root=repo, target_assets_dir=out)

        generated = generate_example_spritesheets(assets_dir=out)
        assert len(generated) == len(DEFAULT_EXAMPLE_CHARACTERS)

        for spec, sheet_path in zip(DEFAULT_EXAMPLE_CHARACTERS, generated, strict=True):
            csv_path = sheet_path.parent / f"{spec.character_id}_credits.csv"
            txt_path = sheet_path.parent / f"{spec.character_id}_credits.txt"
            assert csv_path.is_file()
            assert txt_path.is_file()
            assert "Stephen Challener" in csv_path.read_text(encoding="utf-8")
            assert f"LPC Credits for {spec.character_id}" in txt_path.read_text(encoding="utf-8")

    @pytest.mark.feature("F-FW-LPC-CLI-001", hash="71adc")
    @pytest.mark.constraint("F-FW-LPC-CLI-001-C-001", hash="1fd5d")
    @pytest.mark.constraint("F-FW-LPC-CLI-001-C-004", hash="ac486")
    def test_setup_lpc_assets_end_to_end_and_force_guard(self, tmp_path: Path) -> None:
        """Full setup orchestrates clone, flatten, credits, background, verify, examples, and --force guard."""
        target = tmp_path / "lpc-spritesheets"
        captured_temp_dirs: list[Path] = []

        def fake_clone(*, target_dir: Path, repo_url: str) -> Path:
            captured_temp_dirs.append(target_dir.parent)
            _populate_fake_ulpc_repo(target_dir)
            return target_dir

        with patch("paccli.commands.lpc_setup.clone_ulpc_repository", side_effect=fake_clone):
            result = setup_lpc_assets(assets_dir=target)

        assert result.imported_pngs > 0
        assert result.verification.missing_items == ()
        assert len(result.generated_examples) == 2
        assert len(captured_temp_dirs) == 1
        assert not captured_temp_dirs[0].exists()

        # Non-empty guard without --force
        with pytest.raises(RuntimeError, match="not empty"):
            setup_lpc_assets(assets_dir=target, force=False)

        # With --force and --skip-examples
        with patch("paccli.commands.lpc_setup.clone_ulpc_repository", side_effect=fake_clone):
            result_forced = setup_lpc_assets(assets_dir=target, force=True, skip_examples=True)
        assert result_forced.generated_examples == ()

    def test_composite_crops_extended_height_layer(self, tmp_path: Path) -> None:
        """Compositing an extended-height layer crops cleanly to 832x1344."""
        assets = tmp_path / "assets"
        _write_png(assets / "body" / "extended.png", size=(832, 2000), color=(0, 255, 0, 255))
        out_png = tmp_path / "out.png"

        composite_lpc_layers(assets_dir=assets, layers=("body::extended",), output_png=out_png)
        with Image.open(fp=out_png) as img:
            assert img.size == LPC_SHEET_SIZE

        specs = (ExampleCharacterSpec(character_id="custom", layers=("body::extended",)),)
        generated = generate_example_spritesheets(assets_dir=assets, examples_dir=tmp_path / "ex", specs=specs)
        assert len(generated) == 1

    @pytest.mark.constraint("F-FW-LPC-CLI-001-C-001", hash="1fd5d")
    def test_setup_lpc_assets_cleans_temp_dir_on_clone_failure(self, tmp_path: Path) -> None:
        """Temporary directory is removed even when cloning raises RuntimeError."""
        captured_temp_dirs: list[Path] = []

        def failing_clone(*, target_dir: Path, repo_url: str) -> Path:
            captured_temp_dirs.append(target_dir.parent)
            target_dir.mkdir(parents=True, exist_ok=True)
            raise RuntimeError("simulated clone failure")

        with (
            patch("paccli.commands.lpc_setup.clone_ulpc_repository", side_effect=failing_clone),
            pytest.raises(RuntimeError, match="simulated clone failure"),
        ):
            setup_lpc_assets(assets_dir=tmp_path / "target")

        assert len(captured_temp_dirs) == 1
        assert not captured_temp_dirs[0].exists()

    @pytest.mark.constraint("F-FW-LPC-CLI-001-C-003", hash="aeade")
    def test_verify_rejects_empty_invalid_credits_and_setup_raises_on_incomplete(self, tmp_path: Path) -> None:
        """Detects 0-byte, header-only, and wrong-header CREDITS.csv, and fails setup on missing items."""
        assets = tmp_path / "assets"
        assets.mkdir()

        # 0-byte CREDITS.csv
        (assets / "CREDITS.csv").write_text(data="", encoding="utf-8")
        assert verify_lpc_assets_dir(assets_dir=assets).credits_rows == 0

        # Invalid header CREDITS.csv
        (assets / "CREDITS.csv").write_text(data="col_a,col_b\nfoo,bar\n", encoding="utf-8")
        assert verify_lpc_assets_dir(assets_dir=assets).credits_rows == 0

        # Header-only CREDITS.csv (0 attribution rows)
        (assets / "CREDITS.csv").write_text(data="filename,notes,authors,licenses\n", encoding="utf-8")
        assert verify_lpc_assets_dir(assets_dir=assets).credits_rows == 0

        # setup_lpc_assets raises RuntimeError when verification reports missing items
        def incomplete_clone(*, target_dir: Path, repo_url: str) -> Path:
            _write_png(target_dir / "spritesheets" / "body" / "only.png")
            return target_dir

        with (
            patch("paccli.commands.lpc_setup.clone_ulpc_repository", side_effect=incomplete_clone),
            pytest.raises(RuntimeError, match="LPC assets verification failed"),
        ):
            setup_lpc_assets(assets_dir=tmp_path / "incomplete_out")
