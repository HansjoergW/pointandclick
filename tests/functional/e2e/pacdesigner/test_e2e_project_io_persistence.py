"""End-to-End tests for DSN-PROJECT-IO: CLI discovery, YAML schema/flow, session restore, and staging."""

import json
import re
import shutil
import sys
from pathlib import Path
from unittest.mock import patch

import pytest
import yaml
from PySide6.QtWidgets import QApplication, QMessageBox
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

from pacdesigner import main as designer_main
from pacdesigner.app.main_window import MainWindow
from pacdesigner.state.scene_io import SceneIO
from pacframework.core.scene.models import SceneModel

_FLOW_PAIR_RE = re.compile(r"\[\s*-?\d+(?:\.\d+)?\s*,\s*-?\d+(?:\.\d+)?\s*\]")
_BLOCK_COORD_RE = re.compile(r"^\s*-\s+-?\d+(?:\.\d+)?\s*\n\s+-?\d+(?:\.\d+)?\s*$", re.MULTILINE)


def _assert_all_2d_coords_use_flow_sequences(*, saved_text: str) -> None:
    """Assert every 2D coordinate pair in saved scene YAML uses compact [x, y] flow syntax."""
    assert _BLOCK_COORD_RE.search(saved_text) is None, "Found block-style 2D coordinate pair in saved YAML."
    flow_pairs = _FLOW_PAIR_RE.findall(saved_text)
    assert len(flow_pairs) >= 5, f"Expected compact [x, y] flow sequences for walkbox/hotspot/player, got {flow_pairs}"
    for key in ("walkbox:", "polygon:", "start_point:", "walk_to:"):
        if key in saved_text:
            section = saved_text.split(key, maxsplit=1)[1].splitlines()[:6]
            assert any(_FLOW_PAIR_RE.search(line) for line in section), (
                f"Expected compact [x, y] flow sequence under '{key}', got:\n" + "\n".join(section)
            )


def _create_second_scene(*, designer_sandbox: Path) -> Path:
    """Create a second valid Scene Bundle YAML file in the sandbox scenes directory."""
    scenes_dir = designer_sandbox / "assets" / "scenes"
    src_scene = scenes_dir / "room_test" / "scene.yaml"
    second_bundle = scenes_dir / "room_second"
    second_bundle.mkdir(parents=True, exist_ok=True)
    second_scene = second_bundle / "scene.yaml"
    shutil.copy2(src_scene, second_scene)
    data = yaml.safe_load(second_scene.read_text(encoding="utf-8"))
    data["id"] = "room_second"
    data["name"] = "Second Test Room"
    second_scene.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8", newline="\n")
    return second_scene


def _verify_cli_and_cwd_project_discovery(*, designer_sandbox: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Verify pacdesigner.main discovers project root via --project CLI arg and CWD auto-detection."""
    captured_roots: list[Path | None] = []
    created_windows: list[MainWindow] = []
    real_init = MainWindow.__init__

    def _capture_window_init(self: MainWindow, *, context: object, **kwargs: object) -> None:
        real_init(self, context=context, **kwargs)  # type: ignore[arg-type]
        captured_roots.append(self._context.project_root)
        created_windows.append(self)

    try:
        with (
            patch.object(MainWindow, "__init__", _capture_window_init),
            patch.object(MainWindow, "show"),
            patch.object(QApplication, "exec", return_value=0),
        ):
            monkeypatch.setattr(sys, "argv", ["pacdesigner", "--project", str(designer_sandbox)])
            with pytest.raises(SystemExit) as cli_exit:
                designer_main.main()
            assert cli_exit.value.code == 0

            monkeypatch.chdir(designer_sandbox)
            monkeypatch.setattr(sys, "argv", ["pacdesigner"])
            with pytest.raises(SystemExit) as cwd_exit:
                designer_main.main()
            assert cwd_exit.value.code == 0
    finally:
        for win in created_windows:
            win.close()

    assert captured_roots == [designer_sandbox.resolve(), designer_sandbox.resolve()]


def _verify_external_disk_watcher(*, driver: DesignerAppDriver) -> None:
    """Verify real QFileSystemWatcher prompts retain (No) and reload (Yes) on disk edits."""
    assert driver.context.file_path is not None
    original_yaml = driver.context.file_path.read_text(encoding="utf-8")
    modified_data = yaml.safe_load(original_yaml)
    modified_data["player"]["start_point"] = [222, 111]
    modified_yaml = yaml.safe_dump(modified_data, sort_keys=False)

    with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.No) as mock_retain:
        driver.context.file_path.write_text(modified_yaml, encoding="utf-8", newline="\n")
        driver.wait_until(predicate=lambda: mock_retain.call_count >= 1, timeout_ms=3000)
    assert driver.context.scene.player.start_point is not None
    assert driver.context.scene.player.start_point.x != 222

    modified_data["player"]["start_point"] = [333, 222]
    reloaded_yaml = yaml.safe_dump(modified_data, sort_keys=False)
    with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Yes) as mock_reload:
        driver.context.file_path.write_text(reloaded_yaml, encoding="utf-8", newline="\n")
        driver.wait_until(predicate=lambda: mock_reload.call_count >= 1, timeout_ms=3000)
    assert driver.context.scene.player.start_point is not None
    assert driver.context.scene.player.start_point.x == 333
    assert driver.context.scene.player.start_point.y == 222


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-006")
def test_project_io_cli_cwd_discovery_yaml_schema_and_transient_undo(
    designer_driver: DesignerAppDriver,
    designer_sandbox: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """UC-DSN-006 Scenario B: CLI/CWD discovery, YAML flow & schema validation, signals, and transient undo."""
    driver = designer_driver
    ctx = driver.context

    driver.step("Step 1: Verify CLI --project and CWD auto-detection project root discovery")
    _verify_cli_and_cwd_project_discovery(designer_sandbox=designer_sandbox, monkeypatch=monkeypatch)
    assert ctx.project_root == designer_sandbox
    assert ctx.scene.scenery.background_image is not None
    assert not Path(ctx.scene.scenery.background_image).is_absolute()

    driver.step("Step 2: Verify typed Qt signals, undo/redo integrity, and dirty title without altering disk YAML")
    signals_seen: list[str] = []
    ctx.dirty_changed.connect(lambda _d: signals_seen.append("dirty"))
    ctx.selection_changed.connect(lambda _s: signals_seen.append("selection"))
    ctx.scene_saved.connect(lambda: signals_seen.append("saved"))

    assert ctx.file_path is not None
    disk_before = ctx.file_path.read_text(encoding="utf-8")

    driver.select_walkbox()
    v0_before = driver.get_walkbox_coordinates()[0]
    driver.select_vertices(indices=[0])
    driver.drag_selection(primary_index=0, delta_dx=15.0, delta_dy=0.0)
    assert driver.is_dirty()
    assert "*" in driver.get_window_title()
    assert ctx.file_path.read_text(encoding="utf-8") == disk_before

    driver.undo()
    assert abs(driver.get_walkbox_coordinates()[0][0] - v0_before[0]) <= 1.0
    driver.redo()
    assert abs(driver.get_walkbox_coordinates()[0][0] - (v0_before[0] + 15.0)) <= 1.0

    driver.step("Step 3: Save scene via File -> Save Scene and validate flow sequences + scene schema")
    with (
        patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.No),
        patch.object(QMessageBox, "critical", side_effect=AssertionError("Unexpected QMessageBox.critical")),
    ):
        driver.save_scene()

    assert not driver.is_dirty()
    assert "*" not in driver.get_window_title()
    assert {"dirty", "selection", "saved"}.issubset(set(signals_seen))

    saved_text = ctx.file_path.read_text(encoding="utf-8")
    _assert_all_2d_coords_use_flow_sequences(saved_text=saved_text)
    validated = SceneModel.model_validate(yaml.safe_load(saved_text))
    assert validated.id == ctx.scene.id
    assert SceneIO.load_scene(path=ctx.file_path).id == ctx.scene.id

    driver.step("Step 4: Verify undo stack is transient across save and scene switch")
    assert ctx.undo_stack.count() == 0
    _create_second_scene(designer_sandbox=designer_sandbox)
    driver.reload_project(project_root=designer_sandbox)
    driver.select_walkbox()
    driver.select_vertices(indices=[0])
    driver.drag_selection(primary_index=0, delta_dx=5.0, delta_dy=0.0)
    assert ctx.undo_stack.count() > 0
    with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Discard):
        driver.select_scene_in_toolbar(name_contains="room_second")
    assert ctx.undo_stack.count() == 0


def _assert_restored_two_scenes(
    *,
    driver: DesignerAppDriver,
    designer_sandbox: Path,
    scene1_state: tuple[float, tuple[float, float]],
    scene2_state: tuple[float, tuple[float, float]],
) -> None:
    """Reopen MainWindow on sandbox and assert restored per-scene settings and stale entity pruning."""
    scene2_cfg_file = designer_sandbox / ".pac" / "scenes" / "room_second.json"
    scene2_cfg = json.loads(scene2_cfg_file.read_text(encoding="utf-8"))
    scene2_cfg["hidden_game_entities"] = ["nonexistent_entity_999"]
    scene2_cfg_file.write_text(json.dumps(scene2_cfg), encoding="utf-8", newline="\n")

    restored_driver = driver.create_window_for_project(project_root=designer_sandbox)
    try:
        assert restored_driver.context.file_path is not None
        assert restored_driver.context.file_path.parent.name == "room_second"
        assert not restored_driver.is_pane_checked(pane="guide")
        assert restored_driver.get_canvas_zoom() == pytest.approx(scene2_state[0], abs=0.05)
        assert restored_driver.get_canvas_pan() == pytest.approx(scene2_state[1], abs=1.0)
        assert restored_driver.context.get_layer_visible(layer="foreground")
        assert "nonexistent_entity_999" in restored_driver.get_status_bar_message()
        assert "hidden_game_entities" not in json.loads(scene2_cfg_file.read_text(encoding="utf-8"))

        restored_driver.select_scene_in_toolbar(name_contains="room_test")
        assert restored_driver.get_canvas_zoom() == pytest.approx(scene1_state[0], abs=0.05)
        assert restored_driver.get_canvas_pan() == pytest.approx(scene1_state[1], abs=1.0)
        assert not restored_driver.context.get_item_visible(entity_id="walkbox:main", pane="guide")
        assert not restored_driver.context.get_layer_visible(layer="foreground")
    finally:
        restored_driver.close_window()


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-006")
def test_project_io_session_restore_and_per_scene_settings(
    designer_driver: DesignerAppDriver,
    designer_sandbox: Path,
) -> None:
    """UC-DSN-006 Scenario C: Multi-scene UI zoom/pan/guides persistence, stale entity pruning, and missing fallback."""
    driver = designer_driver
    _create_second_scene(designer_sandbox=designer_sandbox)
    driver.reload_project(project_root=designer_sandbox)

    driver.step("Step 1: Customize zoom, pan, and selective guides via UI on Scene 1 (room_test)")
    driver.toggle_main_pane(pane="guide", visible=False)
    driver.toggle_hierarchy_visibility(item_id="walkbox:main", column="guide", checked=False)
    driver.zoom_canvas_via_wheel(steps=3)
    driver.pan_canvas_via_drag(dx=45.0, dy=-30.0)
    scene1_state = (driver.get_canvas_zoom(), driver.get_canvas_pan())

    driver.step("Step 2: Switch to Scene 2 (room_second) via toolbar, customize different zoom/pan/guides, and close")
    driver.select_scene_in_toolbar(name_contains="room_second")
    driver.toggle_hierarchy_visibility(item_id="foreground", column="game", checked=True)
    driver.zoom_canvas_via_wheel(steps=-2)
    driver.pan_canvas_via_drag(dx=-25.0, dy=20.0)
    scene2_state = (driver.get_canvas_zoom(), driver.get_canvas_pan())
    driver.close_window()

    ws_file = designer_sandbox / ".pac" / "workspace.json"
    assert ws_file.exists()
    assert (designer_sandbox / ".pac" / "scenes" / "room_test.json").exists()
    assert (designer_sandbox / ".pac" / "scenes" / "room_second.json").exists()

    driver.step("Step 3: Inject nonexistent entity reference and verify restored settings across both scenes")
    _assert_restored_two_scenes(
        driver=driver,
        designer_sandbox=designer_sandbox,
        scene1_state=scene1_state,
        scene2_state=scene2_state,
    )

    driver.step("Step 4: Verify graceful fallback when last_opened_scene is missing on disk")
    ws_data = json.loads(ws_file.read_text(encoding="utf-8"))
    ws_data["last_opened_scene"] = "assets/scenes/missing_scene/scene.yaml"
    ws_file.write_text(json.dumps(ws_data), encoding="utf-8", newline="\n")

    fallback_driver = driver.create_window_for_project(project_root=designer_sandbox)
    try:
        assert fallback_driver.context.file_path is None
        assert "not found" in fallback_driver.get_status_bar_message().lower()
    finally:
        fallback_driver.close_window()


def _dirty_walkbox(*, driver: DesignerAppDriver, dx: float) -> None:
    """Make a real UI walkbox vertex edit to dirty the active scene."""
    driver.select_walkbox()
    driver.select_vertices(indices=[0])
    driver.drag_selection(primary_index=0, delta_dx=dx, delta_dy=0.0)


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-006")
def test_project_io_dirty_switch_external_change_and_preview_cleanup(
    designer_driver: DesignerAppDriver,
    designer_sandbox: Path,
) -> None:
    """UC-DSN-006 Scenario D: Dirty switch (Cancel/Discard/Save), real QFileSystemWatcher, new scene, preview stop."""
    driver = designer_driver
    _create_second_scene(designer_sandbox=designer_sandbox)
    driver.reload_project(project_root=designer_sandbox)

    driver.step("Step 1: Dirty scene switch via toolbar combobox respects Cancel")
    _dirty_walkbox(driver=driver, dx=10.0)
    assert driver.is_dirty()

    with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Cancel) as mock_cancel:
        driver.select_scene_in_toolbar(name_contains="room_second")
        mock_cancel.assert_called_once()
    assert driver.context.scene.id == "room_test"

    driver.step("Step 2: Active preview is terminated on dirty scene switch (Discard) before staging cleanup")
    driver.launch_preview_mocked()
    staged_file = designer_sandbox / ".pac" / "staging" / "room_test.staged.yaml"
    assert staged_file.exists()
    assert driver.is_stop_preview_enabled()

    with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Discard):
        driver.select_scene_in_toolbar(name_contains="room_second")
    assert driver.context.scene.id == "room_second"
    assert not driver.is_stop_preview_enabled()
    assert not staged_file.exists()

    driver.step("Step 3: Dirty switch with Save persists changes before switching back to room_test")
    _dirty_walkbox(driver=driver, dx=8.0)
    assert driver.context.file_path is not None
    room_second_before = driver.context.file_path.read_text(encoding="utf-8")
    with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Save):
        driver.select_scene_in_toolbar(name_contains="room_test")
    assert driver.context.scene.id == "room_test"
    assert (designer_sandbox / "assets" / "scenes" / "room_second" / "scene.yaml").read_text(
        encoding="utf-8"
    ) != room_second_before

    driver.step("Step 4: External disk modification triggers real QFileSystemWatcher retain and reload prompts")
    _verify_external_disk_watcher(driver=driver)

    driver.step("Step 5: Fresh MainWindow initializes default in-memory scene without writing YAML to disk")
    scenes_before = set((designer_sandbox / "assets" / "scenes").rglob("scene.yaml"))
    empty_driver = driver.create_empty_shell_driver()
    try:
        assert empty_driver.context.scene.id != ""
        assert empty_driver.context.file_path is None
        assert set((designer_sandbox / "assets" / "scenes").rglob("scene.yaml")) == scenes_before
    finally:
        empty_driver.close_window()

    driver.step("Step 6: Active preview subprocess terminates gracefully on MainWindow close before staging cleanup")
    _dirty_walkbox(driver=driver, dx=6.0)
    driver.launch_preview_mocked()
    assert staged_file.exists()
    with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Discard):
        driver.close_window()
    assert not driver.is_stop_preview_enabled()
    assert not staged_file.exists()
