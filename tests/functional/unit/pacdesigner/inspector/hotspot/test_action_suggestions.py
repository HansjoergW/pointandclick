"""Unit tests for HotspotActionSuggestionProvider."""

from pathlib import Path

import pytest

from pacdesigner.inspector.hotspot.action_suggestions import HotspotActionSuggestionProvider
from pacdesigner.state.document_context import DocumentContext


def _setup_project(tmp_path: Path) -> tuple[DocumentContext, Path]:
    """Create a minimal project structure with inventory, scenes, audio, and Ink knots."""
    project_root = tmp_path / "game_proj"
    (project_root / "assets" / "shared" / "data").mkdir(parents=True)
    (project_root / "assets" / "shared" / "data" / "items.yaml").write_text(
        "items:\n"
        "  - id: rusty_key\n"
        "    name: Rusty Key\n"
        "    icon: icons/key.png\n"
        "  - id: brass_lamp\n"
        "    name: Brass Lamp\n"
        "    icon: icons/lamp.png\n",
        encoding="utf-8",
    )

    scene_dir = project_root / "assets" / "scenes" / "room_tavern"
    (scene_dir / "audio").mkdir(parents=True)
    (scene_dir / "scene.yaml").write_text("id: room_tavern\n", encoding="utf-8")
    (scene_dir / "audio" / "creak.ogg").write_bytes(b"")
    (scene_dir / "story.ink").write_text("=== tavern_door ===\nHello\n=== barkeep_talk ==\nHi\n", encoding="utf-8")

    alley_dir = project_root / "assets" / "scenes" / "room_alley"
    alley_dir.mkdir(parents=True)
    (alley_dir / "scene.yaml").write_text("id: room_alley\n", encoding="utf-8")

    (project_root / "assets" / "shared" / "audio").mkdir(parents=True)
    (project_root / "assets" / "shared" / "audio" / "click.wav").write_bytes(b"")
    (project_root / "assets" / "shared" / "story").mkdir(parents=True)
    (project_root / "assets" / "shared" / "story" / "main.ink").write_text(
        "=== global_intro ===\nWelcome\n",
        encoding="utf-8",
    )

    ctx = DocumentContext(file_path=scene_dir / "scene.yaml")
    ctx.set_project_root(project_root=project_root)
    ctx.scene.cutscenes["cs_open_door"] = []
    return ctx, project_root


def test_build_verb_suggestions_filters_existing_and_includes_inventory_items(tmp_path: Path) -> None:
    """Verb suggestions exclude existing verbs and append sorted use_item_<id> entries."""
    ctx, _ = _setup_project(tmp_path)

    suggestions = HotspotActionSuggestionProvider.build_verb_suggestions(
        context=ctx,
        existing_verbs=["look", "use_item_brass_lamp"],
    )

    assert suggestions == ["use", "talk", "walk", "use_item_rusty_key"]


def test_build_verb_suggestions_handles_missing_or_invalid_items_file(tmp_path: Path) -> None:
    """Verb suggestions gracefully fall back to standard verbs when items database is missing or invalid."""
    ctx = DocumentContext()
    assert HotspotActionSuggestionProvider.build_verb_suggestions(context=ctx, existing_verbs=[]) == [
        "look",
        "use",
        "talk",
        "walk",
    ]

    bad_root = tmp_path / "broken_proj"
    (bad_root / "assets" / "shared" / "data").mkdir(parents=True)
    (bad_root / "assets" / "shared" / "data" / "items.yaml").write_text(":::invalid_yaml:::\n[", encoding="utf-8")
    ctx.set_project_root(project_root=bad_root)
    assert HotspotActionSuggestionProvider.build_verb_suggestions(context=ctx, existing_verbs=["walk"]) == [
        "look",
        "use",
        "talk",
    ]


@pytest.mark.constraint("F-DSN-INSPECTOR-003-C-006", hash="d7742")
def test_build_payload_suggestions_discovers_cutscenes_scenes_audio_and_ink(tmp_path: Path) -> None:
    """Payload suggestions include prefixes, cutscenes, Scene Bundles, audio files, and Ink knots."""
    ctx, _ = _setup_project(tmp_path)

    suggestions = HotspotActionSuggestionProvider.build_payload_suggestions(context=ctx)

    for prefix in ("ink:", "cutscene:", "change_scene:", "audio:"):
        assert prefix in suggestions
    assert "cutscene:cs_open_door" in suggestions
    assert "change_scene:room_alley" in suggestions
    assert "change_scene:room_tavern" in suggestions
    assert "audio:audio/creak.ogg" in suggestions
    assert "audio:shared/audio/click.wav" in suggestions
    assert "ink:tavern_door" in suggestions
    assert "ink:barkeep_talk" in suggestions
    assert "ink:global_intro" in suggestions
