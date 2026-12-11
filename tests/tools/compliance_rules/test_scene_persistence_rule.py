"""Unit tests for ScenePersistenceRule (P-DES-ARC-003)."""

from pathlib import Path

from rules.compliance.game.scene_persistence import ScenePersistenceRule

from tools.ase_compliance.core.context import FileContext, ProjectContext


def test_scene_persistence_catches_multiline_coordinates(tmp_path: Path) -> None:
    rule = ScenePersistenceRule()

    bad_scene_file = tmp_path / "scenes" / "room.yaml"
    bad_scene_file.parent.mkdir(parents=True)
    bad_scene_file.write_text(
        "walkbox:\n  polygon:\n    - 100\n    - 200\n",
        encoding="utf-8",
    )

    ctx = FileContext.from_file(path=bad_scene_file)
    violations = rule.check_text(context=ctx)
    assert len(violations) >= 1
    assert violations[0].rule_id == "P-DES-ARC-003"


def test_scene_persistence_catches_missing_background_asset(tmp_path: Path) -> None:
    scenes_dir = tmp_path / "demo_game" / "assets" / "data" / "scenes"
    scenes_dir.mkdir(parents=True)
    scene_file = scenes_dir / "office.yaml"
    scene_file.write_text(
        "background:\n  image: images/non_existent.png\n",
        encoding="utf-8",
    )

    rule = ScenePersistenceRule(config={"scenes_dir": "demo_game/assets/data/scenes"})
    project_ctx = ProjectContext.from_workspace(workspace_root=tmp_path)
    violations = rule.check_project(context=project_ctx)

    assert len(violations) == 1
    assert violations[0].rule_id == "P-DES-ARC-003"
    assert "non_existent.png" in violations[0].message
