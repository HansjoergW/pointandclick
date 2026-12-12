"""Synthetic game sandbox fixture cloning tests/functional/support/resources into tmp_path."""

from __future__ import annotations

import json
import shutil
from collections.abc import Callable
from pathlib import Path
from typing import Any

from tests.support.paths import SUPPORT_RESOURCES_DIR

from pacframework.core.engine import (
    AssetConfig,
    GameplayConfig,
    I18nConfig,
    PACGameConfig,
    ResolutionConfig,
    WindowConfig,
)


def create_synthetic_game_sandbox(*, tmp_path: Path) -> Path:
    """Copy the self-contained synthetic game resources into an isolated tmp_path directory.

    Args:
        tmp_path: Pytest temporary directory for the current test.

    Returns:
        Path to the isolated synthetic assets root directory.
    """
    sandbox_assets = tmp_path / "synthetic_assets"
    shutil.copytree(
        src=SUPPORT_RESOURCES_DIR,
        dst=sandbox_assets,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "generator.py", "test_constants.py"),
    )
    return sandbox_assets


def build_synthetic_game_config(
    *,
    assets_dir: Path,
    starting_scene: str = "scene_primary",
    initial_items: list[str] | None = None,
    virtual_width: int = 640,
    virtual_height: int = 360,
    save_directory: Path | None = None,
    i18n_dir: Path | None = None,
) -> PACGameConfig:
    """Construct a PACGameConfig pointing to an isolated synthetic assets directory.

    Args:
        assets_dir: Root directory of the synthetic assets sandbox.
        starting_scene: Scene ID to load at startup.
        initial_items: Optional list of item IDs pre-populated in inventory.
        virtual_width: Virtual canvas width.
        virtual_height: Virtual canvas height.
        save_directory: Optional isolated save directory (defaults to ``<sandbox>/saves``).
        i18n_dir: Optional i18n directory (auto-detects ``<assets_dir>/data/i18n`` if present).

    Returns:
        Configured PACGameConfig instance.
    """
    resolved_save_dir = save_directory if save_directory is not None else (assets_dir.parent / "saves")
    default_i18n = assets_dir / "data" / "i18n"
    resolved_i18n_dir = i18n_dir if i18n_dir is not None else (default_i18n if default_i18n.is_dir() else None)
    return PACGameConfig(
        assets=AssetConfig(
            assets_dir=assets_dir,
            scenes_dir=assets_dir / "data" / "scenes",
            items_file=assets_dir / "data" / "items.json",
            player_sprite=assets_dir / "sprites" / "player" / "player.yaml",
            ink_story_file=assets_dir / "story" / "main_story.json",
        ),
        window=WindowConfig(width=virtual_width, height=virtual_height),
        resolution=ResolutionConfig(virtual_width=virtual_width, virtual_height=virtual_height),
        i18n=I18nConfig(i18n_dir=resolved_i18n_dir, default_language="en", fallback_language="en"),
        gameplay=GameplayConfig(
            starting_scene=starting_scene,
            initial_items=list(initial_items) if initial_items is not None else [],
            save_directory=str(resolved_save_dir),
        ),
    )


def patch_scene_in_sandbox(
    *,
    assets_dir: Path,
    scene_id: str,
    patcher: Callable[[dict[str, Any]], None],
) -> None:
    """Mutate a sandboxed scene JSON in-place via a patcher callback without touching shared resources.

    Args:
        assets_dir: Root directory of the isolated synthetic assets sandbox.
        scene_id: Scene identifier matching ``<scene_id>.json``.
        patcher: Callback receiving the parsed scene dictionary to mutate in-place.
    """
    scene_path = assets_dir / "data" / "scenes" / f"{scene_id}.json"
    data: dict[str, Any] = json.loads(scene_path.read_text(encoding="utf-8"))
    patcher(data)
    scene_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")


def write_ink_story_in_sandbox(
    *,
    assets_dir: Path,
    story_payload: dict[str, Any],
    filename: str = "main_story.json",
) -> Path:
    """Write or overwrite a compiled Ink story JSON file in the isolated sandbox.

    Args:
        assets_dir: Root directory of the isolated synthetic assets sandbox.
        story_payload: Compiled Ink JSON dictionary payload.
        filename: Target story filename under ``story/`` (default ``main_story.json``).

    Returns:
        Path to the written Ink story JSON file.
    """
    story_path = assets_dir / "story" / filename
    story_path.parent.mkdir(parents=True, exist_ok=True)
    story_path.write_text(json.dumps(story_payload), encoding="utf-8", newline="\n")
    return story_path


def _write_silent_wav(*, path: Path) -> None:
    """Write a minimal valid 1-sample silent PCM WAV file."""
    import struct
    import wave

    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(8000)
        wf.writeframes(struct.pack("<h", 0))


def add_audio_to_sandbox(*, assets_dir: Path) -> Path:
    """Augment an isolated sandbox with synthetic audio tracks and a positional emitter.

    Patches ``scene_primary.json`` with music, ambience, and a positional emitter at
    ``(500, 60)`` and patches ``scene_secondary.json`` with distinct scene music so
    crossfades, attenuation, panning, and mute/ducking can be verified deterministically.

    Args:
        assets_dir: Root directory of the isolated synthetic assets sandbox.

    Returns:
        Path to the created ``audio/`` directory inside the sandbox.
    """
    audio_dir = assets_dir / "audio"
    for filename in ("music_primary.wav", "ambience_primary.wav", "music_secondary.wav", "emitter_hum.wav"):
        _write_silent_wav(path=audio_dir / filename)

    def _patch_primary(data: dict[str, Any]) -> None:
        data["audio"] = {
            "music": {
                "file": "audio/music_primary.wav",
                "volume": 1.0,
                "loop": True,
                "fade_in_sec": 0.5,
            },
            "ambience": {
                "file": "audio/ambience_primary.wav",
                "volume": 0.8,
                "loop": True,
                "fade_in_sec": 0.5,
            },
            "emitters": [
                {
                    "id": "fountain_emitter",
                    "file": "audio/emitter_hum.wav",
                    "bus": "ambience",
                    "position": [500, 60],
                    "min_distance": 40,
                    "max_distance": 360,
                    "volume": 0.9,
                    "loop": True,
                    "enable_panning": True,
                    "attenuation_model": "linear",
                }
            ],
        }

    def _patch_secondary(data: dict[str, Any]) -> None:
        data["audio"] = {
            "music": {
                "file": "audio/music_secondary.wav",
                "volume": 0.9,
                "loop": True,
                "fade_in_sec": 0.5,
            },
        }

    patch_scene_in_sandbox(assets_dir=assets_dir, scene_id="scene_primary", patcher=_patch_primary)
    patch_scene_in_sandbox(assets_dir=assets_dir, scene_id="scene_secondary", patcher=_patch_secondary)
    return audio_dir


def add_i18n_to_sandbox(*, assets_dir: Path) -> Path:
    """Augment an isolated sandbox with ``en`` (default) and ``de`` YAML translation catalogs.

    Intentionally omits ``ui.only_en`` in ``de`` so fallback resolution to ``en`` can be
    tested deterministically.

    Args:
        assets_dir: Root directory of the isolated synthetic assets sandbox.

    Returns:
        Path to the created ``data/i18n/`` directory inside the sandbox.
    """
    i18n_dir = assets_dir / "data" / "i18n"
    (i18n_dir / "en").mkdir(parents=True, exist_ok=True)
    (i18n_dir / "de").mkdir(parents=True, exist_ok=True)

    manifest_yaml = (
        "default_language: en\n"
        "languages:\n"
        "  - code: en\n"
        "    name: English\n"
        "    english_name: English\n"
        "  - code: de\n"
        "    name: Deutsch\n"
        "    english_name: German\n"
    )
    (i18n_dir / "i18n_manifest.yaml").write_text(manifest_yaml, encoding="utf-8", newline="\n")

    en_ui_yaml = (
        'ui.greeting: "Hello Adventurer"\n'
        'ui.only_en: "English Fallback String"\n'
        'ui.pause.title: "GAME PAUSED"\n'
        "nested:\n"
        "  panel:\n"
        "    title:\n"
        '      text: "Nested Leaf EN"\n'
    )
    de_ui_yaml = (
        'ui.greeting: "Hallo Abenteurer"\n'
        'ui.pause.title: "SPIEL PAUSIERT"\n'
        "nested:\n"
        "  panel:\n"
        "    title:\n"
        '      text: "Verschachteltes Blatt DE"\n'
    )
    (i18n_dir / "en" / "ui.yaml").write_text(en_ui_yaml, encoding="utf-8", newline="\n")
    (i18n_dir / "de" / "ui.yaml").write_text(de_ui_yaml, encoding="utf-8", newline="\n")
    return i18n_dir
