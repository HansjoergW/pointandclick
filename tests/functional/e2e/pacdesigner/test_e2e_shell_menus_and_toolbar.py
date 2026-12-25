"""End-to-End tests for DSN-SHELL: menu hierarchy, toolbar zones, scene combobox, pane sync, and status bar."""

from pathlib import Path
from typing import Literal

import pytest
from PySide6.QtCore import Qt
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver


def _assert_toolbar_zones_and_icons(*, driver: DesignerAppDriver) -> None:
    """Assert toolbar zone structure, omitted geometry actions, and icon/tooltip metadata."""
    zones = driver.get_toolbar_zones()
    assert len(zones) == 7  # Project | History | Scene | Zoom | Panes | Preview | Tools
    assert zones[0] == ["Open Project...", "New Scene...", "Save Scene"]
    assert zones[1] == ["Undo", "Redo"]
    assert "<widget>" in zones[2]
    assert "Zoom to Fit" in zones[3]
    assert "Game Pane" in zones[4]
    assert "Guide Pane" in zones[4]
    assert "Edit Pane" in zones[4]
    assert "Run" in zones[5]
    assert "Stop Preview" in zones[5]
    assert "Run Configuration..." in zones[5]
    assert "LPC Sprite Creator..." in zones[6]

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


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-008")
def test_shell_empty_state_menu_hierarchy_and_shortcuts(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-008 Scenario A: Empty shell disables actions gracefully and exposes complete 6-menu hierarchy."""
    driver = designer_driver

    driver.step("Step 1: Launch an empty MainWindow without a project or scene")
    empty_driver = driver.create_empty_shell_driver()
    try:
        driver.step("Step 2: Verify all 6 top-level menus, internal items, separators, and View -> Panes submenu")
        assert empty_driver.get_top_level_menu_titles() == ["File", "Edit", "View", "Tools", "Run", "Help"]
        assert empty_driver.get_menu_structure(menu_title="File") == [
            "Open Project...",
            "---",
            "New Scene...",
            "Open Scene...",
            "Save Scene",
            "Save Scene As...",
            "---",
            "Exit",
        ]
        assert empty_driver.get_menu_structure(menu_title="Edit") == [
            "Undo",
            "Redo",
        ]
        assert empty_driver.get_menu_structure(menu_title="View") == [
            "Zoom to Fit",
            "---",
            "Panes",
        ]
        assert empty_driver.get_submenu_structure(menu_title="View", submenu_title="Panes") == [
            "Game Pane",
            "Pin GamePane",
            "Guide Pane",
            "Edit Pane",
        ]
        assert empty_driver.get_menu_structure(menu_title="Tools") == [
            "Select / Move",
            "---",
            "LPC Sprite Creator...",
            "Set LPC Spritesheets Directory...",
        ]
        assert empty_driver.get_menu_structure(menu_title="Run") == [
            "Run Preview",
            "Stop Preview",
            "---",
            "Run Configuration...",
        ]
        assert empty_driver.get_menu_structure(menu_title="Help") == [
            "Documentation",
            "Keyboard Shortcuts",
            "---",
            "About pacdesigner",
        ]

        driver.step("Step 3: Verify standard accelerator shortcuts and graceful disabled states in empty shell")
        assert empty_driver.get_action_shortcut(action_attr="_open_project_action") == "Ctrl+Shift+O"
        assert empty_driver.get_action_shortcut(action_attr="_save_action") == "Ctrl+S"
        assert empty_driver.get_action_shortcut(action_attr="_zoom_fit_action") == "Ctrl+0"
        assert empty_driver.get_action_shortcut(action_attr="_toggle_game_pane_action") == "Ctrl+1"
        assert empty_driver.get_action_shortcut(action_attr="_toggle_guide_pane_action") == "Ctrl+2"
        assert empty_driver.get_action_shortcut(action_attr="_toggle_edit_pane_action") == "Ctrl+3"
        assert empty_driver.get_action_shortcut(action_attr="_documentation_action") == "F1"

        assert not empty_driver.is_scene_selector_enabled()
        assert not empty_driver.is_action_enabled(action_attr="_save_action")
        assert not empty_driver.is_action_enabled(action_attr="_save_as_action")
        assert not empty_driver.is_action_enabled(action_attr="_zoom_fit_action")
        assert not empty_driver.is_run_preview_enabled()
        assert not empty_driver.is_stop_preview_enabled()
        assert not empty_driver.is_undo_enabled()
        assert not empty_driver.is_redo_enabled()
    finally:
        empty_driver.close_window()


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-008")
def test_shell_toolbar_zones_and_scene_combobox(
    designer_driver: DesignerAppDriver,
    designer_sandbox: Path,
) -> None:
    """UC-DSN-008 Scenario B: Toolbar zones, icons, omitted geometry tools, scene combobox, and live undo sync."""
    driver = designer_driver

    driver.step("Step 1: Add second scene to sandbox and verify toolbar scene combobox populates and syncs")
    scenes_dir = designer_sandbox / "assets" / "scenes"
    alt_bundle = scenes_dir / "room_alt"
    alt_bundle.mkdir(parents=True, exist_ok=True)
    alt_scene = alt_bundle / "scene.yaml"
    alt_scene.write_text(
        (scenes_dir / "room_test" / "scene.yaml").read_text(encoding="utf-8").replace("room_test", "room_alt"),
        encoding="utf-8",
        newline="\n",
    )
    driver.reload_project(project_root=designer_sandbox)
    items = driver.get_scene_selector_items()
    assert "room_test" in items
    assert "room_alt" in items
    assert driver.get_selected_scene_name() == "room_test"
    assert driver.is_action_enabled(action_attr="_save_action")
    assert driver.is_action_enabled(action_attr="_save_as_action")
    assert driver.is_action_enabled(action_attr="_zoom_fit_action")
    assert driver.is_run_preview_enabled()

    driver.step("Step 2: Verify all toolbar functional zones (including Preview & Tools), icons, tooltips, omissions")
    _assert_toolbar_zones_and_icons(driver=driver)

    driver.step("Step 3: Switch active scene via toolbar combobox")
    driver.select_scene_from_toolbar(scene_name="room_alt")
    assert driver.context.file_path is not None
    assert driver.context.file_path.parent.name == "room_alt"
    assert driver.get_selected_scene_name() == "room_alt"

    driver.step("Step 4: Verify live Undo and Redo toolbar actions synchronize and revert/reapply geometry")
    assert not driver.is_undo_enabled()
    assert not driver.is_redo_enabled()
    driver.select_tree_item(item_id="walkbox:main")
    initial_coords = driver.get_walkbox_coordinates()
    driver.select_vertices(indices=[0])
    driver.drag_selection(primary_index=0, delta_dx=10.0, delta_dy=0.0)
    moved_coords = driver.get_walkbox_coordinates()
    assert moved_coords != initial_coords
    assert driver.is_undo_enabled()
    assert not driver.is_redo_enabled()

    driver.undo()
    assert driver.get_walkbox_coordinates() == initial_coords
    assert not driver.is_undo_enabled()
    assert driver.is_redo_enabled()

    driver.redo()
    assert driver.get_walkbox_coordinates() == moved_coords
    assert driver.is_undo_enabled()


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-008")
def test_shell_pane_shortcuts_and_status_coords(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-008 Scenario C: All 3 pane toggles stay independent & synced with View -> Panes and canvas visibility."""
    driver = designer_driver

    driver.step("Step 1: Verify shortcuts and independent toggling of Game, Guide, and Edit panes")
    assert driver.get_action_shortcut(action_attr="_toggle_game_pane_action") == "Ctrl+1"
    assert driver.get_action_shortcut(action_attr="_toggle_guide_pane_action") == "Ctrl+2"
    assert driver.get_action_shortcut(action_attr="_toggle_edit_pane_action") == "Ctrl+3"

    pane_pairs: tuple[tuple[Literal["game", "guide", "edit"], str], ...] = (
        ("game", "game_pane"),
        ("guide", "guide_pane"),
        ("edit", "editor_pane"),
    )
    all_panes: tuple[Literal["game", "guide", "edit"], ...] = ("game", "guide", "edit")
    for target_pane, canvas_key in pane_pairs:
        other_panes: list[Literal["game", "guide", "edit"]] = [p for p in all_panes if p != target_pane]
        driver.toggle_main_pane(pane=target_pane, visible=False)
        assert not driver.is_pane_checked(pane=target_pane)
        assert driver.get_pane_states()[canvas_key][1] is False
        for other in other_panes:
            assert driver.is_pane_checked(pane=other)
        driver.toggle_main_pane(pane=target_pane, visible=True)
        assert driver.is_pane_checked(pane=target_pane)
        assert driver.get_pane_states()[canvas_key][1] is True

    driver.step("Step 2: Move cursor over canvas and verify status bar coordinates update")
    driver.move_cursor_over_canvas(offset_x=0, offset_y=0)
    coords_a = driver.get_status_coords_text()
    assert coords_a.startswith("X: ")
    assert ", Y: " in coords_a
    driver.move_cursor_over_canvas(offset_x=20, offset_y=15)
    coords_b = driver.get_status_coords_text()
    assert coords_b != coords_a
