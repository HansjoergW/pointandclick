"""End-to-End tests for DSN-SHELL: menu hierarchy, toolbar zones, scene combobox, and status bar."""

from pathlib import Path

import pytest
from PySide6.QtCore import Qt
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-008")
def test_shell_empty_state_menu_hierarchy_and_shortcuts(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-008 Scenario A: Empty shell disables actions gracefully and exposes 6-menu hierarchy."""
    driver = designer_driver

    driver.step("Step 1: Launch an empty MainWindow without a project or scene")
    empty_driver = driver.create_empty_shell_driver()
    try:
        driver.step("Step 2: Verify 6 top-level menus in order and File menu separators")
        assert empty_driver.get_top_level_menu_titles() == ["File", "Edit", "View", "Tools", "Run", "Help"]
        assert empty_driver.get_menu_structure(menu_title="File") == [
            "Open Project...",
            "---",
            "Open Scene...",
            "Save Scene",
            "Save Scene As...",
            "---",
            "Exit",
        ]

        driver.step("Step 3: Verify standard accelerator shortcuts and graceful disabled states")
        assert empty_driver.get_action_shortcut(action_attr="_open_project_action") == "Ctrl+Shift+O"
        assert empty_driver.get_action_shortcut(action_attr="_save_action") == "Ctrl+S"
        assert empty_driver.get_action_shortcut(action_attr="_zoom_fit_action") == "Ctrl+0"
        assert empty_driver.get_action_shortcut(action_attr="_toggle_game_pane_action") == "Ctrl+1"
        assert empty_driver.get_action_shortcut(action_attr="_toggle_guide_pane_action") == "Ctrl+2"
        assert empty_driver.get_action_shortcut(action_attr="_toggle_edit_pane_action") == "Ctrl+3"
        assert empty_driver.get_action_shortcut(action_attr="_documentation_action") == "F1"

        assert not empty_driver.is_scene_selector_enabled()
        assert not empty_driver.is_undo_enabled()
        assert not empty_driver.is_redo_enabled()
        assert not empty_driver.is_stop_preview_enabled()
    finally:
        empty_driver.close_window()


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-008")
def test_shell_toolbar_zones_and_scene_combobox(
    designer_driver: DesignerAppDriver,
    designer_sandbox: Path,
) -> None:
    """UC-DSN-008 Scenario B: Toolbar zones, icons, omitted geometry tools, scene combobox, and undo sync."""
    driver = designer_driver

    driver.step("Step 1: Add second scene to sandbox and verify toolbar scene combobox")
    scenes_dir = designer_sandbox / "assets" / "data" / "scenes"
    alt_scene = scenes_dir / "room_alt.yaml"
    alt_scene.write_text(
        (scenes_dir / "room_test.yaml").read_text(encoding="utf-8").replace("room_test", "room_alt"),
        encoding="utf-8",
        newline="\n",
    )
    driver.reload_project(project_root=designer_sandbox)
    items = driver.get_scene_selector_items()
    assert "room_test.yaml" in items
    assert "room_alt.yaml" in items
    assert driver.get_selected_scene_name() == "room_test.yaml"

    driver.step("Step 2: Verify toolbar functional zones, icons, tooltips, and omitted actions")
    zones = driver.get_toolbar_zones()
    assert len(zones) == 7  # Project | History | Scene | Zoom | Panes | Preview | Tools
    assert zones[0] == ["Open Project...", "Save Scene"]
    assert zones[1] == ["Undo", "Redo"]
    assert "<widget>" in zones[2]
    assert "Zoom to Fit" in zones[3]
    assert "Game Pane" in zones[4]
    assert "Guide Pane" in zones[4]
    assert "Edit Pane" in zones[4]

    flat_toolbar = [name for zone in zones for name in zone]
    assert "Open Scene..." not in flat_toolbar
    assert "Select / Move" not in flat_toolbar

    for meta in driver.get_toolbar_button_metadata():
        assert meta["has_icon"] is True
        assert str(meta["tooltip"]).strip() != ""
        assert meta["tool_button_style"] in (
            Qt.ToolButtonStyle.ToolButtonIconOnly,
            Qt.ToolButtonStyle.ToolButtonFollowStyle,
        )

    driver.step("Step 3: Switch active scene via toolbar combobox")
    driver.select_scene_from_toolbar(scene_name="room_alt.yaml")
    assert driver.context.file_path is not None
    assert driver.context.file_path.name == "room_alt.yaml"
    assert driver.get_selected_scene_name() == "room_alt.yaml"

    driver.step("Step 4: Verify Undo and Redo toolbar actions synchronize with QUndoStack")
    assert not driver.is_undo_enabled()
    assert not driver.is_redo_enabled()
    driver.select_walkbox()
    driver.select_vertices(indices=[0])
    driver.drag_selection(primary_index=0, delta_dx=10.0, delta_dy=0.0)
    assert driver.is_undo_enabled()
    assert not driver.is_redo_enabled()
    driver.undo()
    assert not driver.is_undo_enabled()
    assert driver.is_redo_enabled()
    driver.redo()
    assert driver.is_undo_enabled()


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-008")
def test_shell_pane_shortcuts_and_status_coords(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-008 Scenario C: Independent pane toggles, shortcuts, and status bar coordinate updates."""
    driver = designer_driver

    driver.step("Step 1: Verify independent pane toggles and shortcuts")
    assert driver.get_action_shortcut(action_attr="_toggle_game_pane_action") == "Ctrl+1"
    assert driver.get_action_shortcut(action_attr="_toggle_guide_pane_action") == "Ctrl+2"
    assert driver.get_action_shortcut(action_attr="_toggle_edit_pane_action") == "Ctrl+3"
    driver.toggle_main_pane(pane="guide", visible=False)
    assert not driver.is_pane_checked(pane="guide")
    assert driver.is_pane_checked(pane="game")
    assert driver.is_pane_checked(pane="edit")
    driver.toggle_main_pane(pane="guide", visible=True)

    driver.step("Step 2: Move cursor over canvas and verify status bar coordinates update")
    driver.move_cursor_over_canvas(offset_x=0, offset_y=0)
    coords_a = driver.get_status_coords_text()
    assert coords_a.startswith("X: ")
    assert ", Y: " in coords_a
    driver.move_cursor_over_canvas(offset_x=20, offset_y=15)
    coords_b = driver.get_status_coords_text()
    assert coords_b != coords_a
