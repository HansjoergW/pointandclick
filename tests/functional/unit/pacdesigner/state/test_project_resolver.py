"""Unit tests for ProjectResolver Scene-Bundle discovery, zone listing, and path formatting."""

from pathlib import Path

import pytest

from pacdesigner.state.project_resolver import ProjectResolver
from pacframework.core.json.loader import SceneBundleInfo


@pytest.mark.feature("F-FW-PROJECT-LAYOUT-006", hash="d8fab")
@pytest.mark.constraint("F-FW-PROJECT-LAYOUT-006-C-001", hash="fae46")
def test_discover_scene_bundles_zones_and_labels(tmp_path: Path) -> None:
    """Verify ProjectResolver discovers 0..1 Zone Scene Bundles, lists Zones, and formats switcher labels."""
    scenes = tmp_path / "assets" / "scenes"
    (scenes / "intro").mkdir(parents=True)
    (scenes / "intro" / "scene.yaml").write_text("id: intro\n", encoding="utf-8")

    (scenes / "town" / "saloon_int").mkdir(parents=True)
    (scenes / "town" / "saloon_int" / "scene.yaml").write_text("id: saloon_int\n", encoding="utf-8")

    (scenes / "desert" / "canyon").mkdir(parents=True)
    (scenes / "desert" / "canyon" / "scene.json").write_text('{"id": "canyon"}', encoding="utf-8")

    # Empty Zone folder should still appear in list_zones
    (scenes / "harbor").mkdir(parents=True)

    bundles = ProjectResolver.discover_scene_bundles(project_root=tmp_path)
    assert bundles == [
        SceneBundleInfo(
            scene_id="intro",
            scene_file=scenes / "intro" / "scene.yaml",
            bundle_dir=scenes / "intro",
            zone=None,
        ),
        SceneBundleInfo(
            scene_id="canyon",
            scene_file=scenes / "desert" / "canyon" / "scene.json",
            bundle_dir=scenes / "desert" / "canyon",
            zone="desert",
        ),
        SceneBundleInfo(
            scene_id="saloon_int",
            scene_file=scenes / "town" / "saloon_int" / "scene.yaml",
            bundle_dir=scenes / "town" / "saloon_int",
            zone="town",
        ),
    ]

    labels = [ProjectResolver.format_bundle_label(bundle=b) for b in bundles]
    assert labels == ["intro", "desert / canyon", "town / saloon_int"]
    assert ProjectResolver.list_zones(project_root=tmp_path) == ["desert", "harbor", "town"]
    assert len(ProjectResolver.discover_scenes(project_root=tmp_path)) == 3


@pytest.mark.constraint("F-FW-PROJECT-LAYOUT-007-C-003", hash="e5720")
def test_resolve_and_format_asset_paths_scene_local_and_shared(tmp_path: Path) -> None:
    """Verify Scene-Local-First resolution and bundle-relative vs assets/-relative serialization."""
    assets = tmp_path / "assets"
    bundle = assets / "scenes" / "town" / "saloon_int"
    local_bg = bundle / "backgrounds" / "bg.png"
    local_bg.parent.mkdir(parents=True)
    local_bg.write_bytes(b"png")
    scene_file = bundle / "scene.yaml"
    scene_file.write_text("id: saloon_int\n", encoding="utf-8")

    shared_obj = assets / "shared" / "objects" / "barrel.yaml"
    shared_obj.parent.mkdir(parents=True)
    shared_obj.write_text("sheet_id: barrel\n", encoding="utf-8")

    # Resolve scene-local and shared
    assert (
        ProjectResolver.resolve_asset_path(
            relative_path="backgrounds/bg.png",
            project_root=tmp_path,
            file_path=scene_file,
        )
        == local_bg.resolve()
    )
    assert (
        ProjectResolver.resolve_asset_path(
            relative_path="shared/objects/barrel.yaml",
            project_root=tmp_path,
            file_path=scene_file,
        )
        == shared_obj.resolve()
    )

    # Format in-bundle vs external shared
    assert (
        ProjectResolver.format_asset_path(
            target_path=local_bg,
            project_root=tmp_path,
            scene_bundle_dir=bundle,
        )
        == "backgrounds/bg.png"
    )
    assert (
        ProjectResolver.format_asset_path(
            target_path=shared_obj,
            project_root=tmp_path,
            scene_bundle_dir=bundle,
        )
        == "shared/objects/barrel.yaml"
    )
