"""Unit tests for pacframework.testing advisory content validation utilities."""

import json
from pathlib import Path

import pytest

from pacframework.testing.validators_advisories import (
    PACContentAdvisoryWarning,
    check_content_file_size_advisories,
    check_i18n_key_namespace_alignment,
    check_identical_to_default_translations,
    check_orphan_i18n_keys,
    check_unreferenced_ink_knots,
)


@pytest.mark.feature("F-FW-TESTING-004", hash="a4e48")
@pytest.mark.constraint("F-FW-TESTING-004-C-001", hash="3661d")
@pytest.mark.constraint("F-FW-TESTING-004-C-002", hash="c1e6d")
def test_check_content_file_size_advisories(tmp_path: Path) -> None:
    """Test soft line-count advisories for i18n catalogs and recursive Ink source files."""
    i18n_dir = tmp_path / "i18n"
    en_dir = i18n_dir / "en"
    en_dir.mkdir(parents=True)
    (en_dir / "small.yaml").write_text("a: b\n", encoding="utf-8")

    root_ink = tmp_path / "main_story.ink"
    root_ink.write_text("=== k ===\n-> END\n", encoding="utf-8")

    assert check_content_file_size_advisories(i18n_dir=i18n_dir, story_ink_path=root_ink, max_lines=5) == []

    (en_dir / "big.yaml").write_text("\n".join(f"k{i}: v{i}" for i in range(10)), encoding="utf-8")
    root_ink.write_text("\n".join(f"// line {i}" for i in range(8)), encoding="utf-8")

    with pytest.warns(PACContentAdvisoryWarning, match="CONTENT-SIZE"):
        findings = check_content_file_size_advisories(i18n_dir=i18n_dir, story_ink_path=root_ink, max_lines=5)
    assert len(findings) == 2


@pytest.mark.constraint("F-FW-TESTING-004-C-003", hash="b1e3b")
def test_check_orphan_i18n_keys(tmp_path: Path) -> None:
    """Test detecting unused i18n keys while excluding ignored prefixes such as 'ui.'."""
    i18n_dir = tmp_path / "i18n"
    en_dir = i18n_dir / "en"
    en_dir.mkdir(parents=True)
    (en_dir / "all.json").write_text(
        json.dumps(
            {
                "ui.menu.start": "Start",
                "scene.street.door.name": "Door",
                "dialogue.street.unused": "Never used",
            }
        ),
        encoding="utf-8",
    )

    scenes_dir = tmp_path / "scenes"
    (scenes_dir / "room_street").mkdir(parents=True)
    (scenes_dir / "room_street" / "scene.json").write_text(
        json.dumps({"id": "room_street", "hotspots": [{"id": "door", "name": "scene.street.door.name"}]}),
        encoding="utf-8",
    )

    with pytest.warns(PACContentAdvisoryWarning, match="I18N-ORPHAN"):
        findings = check_orphan_i18n_keys(i18n_dir=i18n_dir, default_language="en", scenes_dir=scenes_dir)
    assert len(findings) == 1
    assert "dialogue.street.unused" in findings[0]


def test_check_unreferenced_ink_knots(tmp_path: Path) -> None:
    """Test detecting unreferenced Ink knots while honoring scene, config, and internal diverts."""
    story_data = {
        "inkVersion": 21,
        "root": [
            [["done", {"#n": "g-0"}], None],
            "done",
            {
                "used_in_scene": ["done", None],
                "used_via_divert": ["done", None],
                "fallback_knot": ["done", None],
                "dead_knot": ["done", None],
                "global decl": [],
            },
        ],
        "listDefs": {},
    }
    story_json = tmp_path / "main_story.json"
    story_json.write_text(json.dumps(story_data), encoding="utf-8")

    root_ink = tmp_path / "main_story.ink"
    root_ink.write_text(
        "=== used_in_scene ===\n-> used_via_divert\n// -> dead_knot\n=== used_via_divert ===\n-> END\n",
        encoding="utf-8",
    )

    scenes_dir = tmp_path / "scenes"
    (scenes_dir / "room").mkdir(parents=True)
    (scenes_dir / "room" / "scene.json").write_text(
        json.dumps(
            {
                "id": "room",
                "cutscenes": {
                    "intro": [
                        {"action": "sequential", "steps": [{"action": "start_dialog", "dialog": "ink:used_in_scene"}]}
                    ]
                },
            }
        ),
        encoding="utf-8",
    )

    with pytest.warns(PACContentAdvisoryWarning, match="INK-UNREFERENCED-KNOT"):
        findings = check_unreferenced_ink_knots(
            story_json_path=story_json,
            scenes_dir=scenes_dir,
            story_ink_path=root_ink,
            extra_referenced_knots={"fallback_knot"},
        )
    assert len(findings) == 1
    assert "dead_knot" in findings[0]

    items_path = tmp_path / "items.json"
    items_path.write_text(
        json.dumps(
            {
                "items": [{"id": "item.a", "name": "A"}, {"id": "item.b", "name": "B"}],
                "combinations": [{"items": ["item.a", "item.b"], "action": "ink:dead_knot"}],
            }
        ),
        encoding="utf-8",
    )
    findings_with_combo = check_unreferenced_ink_knots(
        story_json_path=story_json,
        scenes_dir=scenes_dir,
        story_ink_path=root_ink,
        items_path=items_path,
        extra_referenced_knots={"fallback_knot"},
    )
    assert findings_with_combo == []


def test_check_i18n_key_namespace_alignment(tmp_path: Path) -> None:
    """Test namespace alignment advisories for dialogues/<scope>.yaml and scenes/<scope>.yaml."""
    i18n_dir = tmp_path / "i18n"
    dialogues_dir = i18n_dir / "en" / "dialogues"
    scenes_dir = i18n_dir / "en" / "scenes"
    dialogues_dir.mkdir(parents=True)
    scenes_dir.mkdir(parents=True)

    (dialogues_dir / "street.json").write_text(
        json.dumps({"dialogue.street.ok": "Hello", "dialogue.alley.wrong": "Oops"}),
        encoding="utf-8",
    )
    (scenes_dir / "alley.json").write_text(
        json.dumps({"scene.alley.bin.name": "Bin"}),
        encoding="utf-8",
    )

    with pytest.warns(PACContentAdvisoryWarning, match="I18N-NAMESPACE"):
        findings = check_i18n_key_namespace_alignment(i18n_dir=i18n_dir, default_language="en")
    assert len(findings) == 1
    assert "dialogue.alley.wrong" in findings[0]


def test_check_identical_to_default_translations(tmp_path: Path) -> None:
    """Test advisory warning when target language string is identical to default language."""
    i18n_dir = tmp_path / "i18n"
    en_dir = i18n_dir / "en"
    de_dir = i18n_dir / "de"
    en_dir.mkdir(parents=True)
    de_dir.mkdir(parents=True)

    (en_dir / "ui.json").write_text(
        json.dumps({"ok": "OK", "pause": "Pause", "title": "Main Menu", "exit": "Quit Game"}), encoding="utf-8"
    )
    (de_dir / "ui.json").write_text(
        json.dumps({"ok": "OK", "pause": "Pause", "title": "Main Menu", "exit": "Beenden"}), encoding="utf-8"
    )

    with pytest.warns(PACContentAdvisoryWarning, match="I18N-IDENTICAL"):
        findings = check_identical_to_default_translations(i18n_dir=i18n_dir, default_language="en", min_length=4)
    assert len(findings) == 1
    assert "title" in findings[0]


@pytest.mark.constraint("F-FW-TESTING-002-C-009", hash="28bba")
def test_check_unreferenced_ink_knots_includes_item_look_action_and_fallback_look(tmp_path: Path) -> None:
    """Verify check_unreferenced_ink_knots recognizes ItemModel.look_action and fallback_look_payload."""
    story_json = tmp_path / "main_story.json"
    story_json.write_text(
        json.dumps(
            {
                "root": [
                    [["done"], None],
                    "done",
                    {
                        "inspect_key": ["^Key", "end", None],
                        "fallback_look": ["^Nothing", "end", None],
                    },
                ]
            }
        ),
        encoding="utf-8",
    )
    items_path = tmp_path / "items.json"
    items_path.write_text(
        json.dumps({"items": [{"id": "item.key", "name": "Key", "look_action": "ink:inspect_key"}]}),
        encoding="utf-8",
    )

    findings = check_unreferenced_ink_knots(
        story_json_path=story_json,
        items_path=items_path,
        extra_payloads=("ink:fallback_look",),
    )
    assert findings == []
