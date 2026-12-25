"""Unit tests for MainWindow and application shell wiring."""

from pathlib import Path
from unittest.mock import patch

import pytest
from pytestqt.qtbot import QtBot

from pacdesigner.app.main_window import MainWindow
from pacdesigner.state.document_context import DocumentContext


@pytest.mark.feature("F-DSN-SHELL-001", hash="3a5b4")
@pytest.mark.spec(
    "F-DSN-SHELL-003-C-003",
    "F-DSN-SHELL-003-C-004",
    "F-DSN-SHELL-003-C-005",
    "F-DSN-SHELL-003-C-006",
    "F-DSN-SHELL-003-C-007",
    "F-DSN-SHELL-003-C-008",
)
def test_main_window_initialization(qapp: object) -> None:
    """Verify MainWindow initializes panels and actions cleanly."""
    ctx = DocumentContext()
    window = MainWindow(context=ctx)

    assert window.windowTitle().startswith("pacdesigner")
    assert window._tree_view is not None
    assert window._canvas_view is not None
    assert window._inspector_panel is not None
    assert window._canvas_scene_model is not None
    assert window._projection_builder is not None
    assert window._pane_manager is not None
    assert window._game_pane is not None
    assert window._guide_pane is not None
    assert window._edit_pane is not None
    assert window._pane_manager.get_pane(name="game_pane") is window._game_pane
    assert window._pane_manager.get_pane(name="guide_pane") is window._guide_pane
    assert window._pane_manager.get_pane(name="editor_pane") is window._edit_pane

    # Verify pane toggles synchronize with panes
    assert window._guide_pane.is_active is True
    ctx.set_guide_pane_visible(visible=False)
    assert window._guide_pane.is_active is False
    ctx.set_guide_pane_visible(visible=True)
    assert window._guide_pane.is_active is True

    assert window._game_pane.is_active is True
    ctx.set_game_pane_visible(visible=False)
    assert window._game_pane.is_active is False
    ctx.set_game_pane_visible(visible=True)
    assert window._game_pane.is_active is True

    assert window._edit_pane.is_active is True
    ctx.set_edit_pane_visible(visible=False)
    assert window._edit_pane.is_active is False
    ctx.set_edit_pane_visible(visible=True)
    assert window._edit_pane.is_active is True


def test_main_window_title_dirty_update(qapp: object) -> None:
    """Verify dirty state updates window title."""
    ctx = DocumentContext()
    window = MainWindow(context=ctx)

    assert "*" not in window.windowTitle()

    ctx.update_walkbox_vertices(vertices=[(0, 0), (10, 0), (10, 10), (0, 10)])
    assert "*" in window.windowTitle()


def test_main_window_save_action(qapp: object, tmp_path: object, monkeypatch: object) -> None:
    """Verify action_save_scene triggers saving."""
    from pathlib import Path

    ctx = DocumentContext()
    save_file = Path(str(tmp_path)) / "saved_scene.yaml"
    ctx._file_path = save_file
    window = MainWindow(context=ctx)

    window.action_save_scene()
    assert save_file.exists()


def test_pacdesigner_main_cli(monkeypatch: object, tmp_path: object) -> None:
    """Verify pacdesigner main() parses arguments and constructs window."""
    import sys
    from pathlib import Path

    from PySide6.QtWidgets import QApplication

    from pacdesigner import main as designer_main
    from pacdesigner.state.scene_io import SceneIO

    scene_path = Path(str(tmp_path)) / "scene.yaml"
    SceneIO.save_scene(scene=SceneIO.create_empty_scene(scene_id="cli_scene"), target_path=scene_path)

    monkeypatch.setattr(sys, "argv", ["pac-designer", "--scene", str(scene_path)])
    monkeypatch.setattr(
        designer_main, "MainWindow", lambda *, context: type("MockWindow", (), {"show": lambda self: None})()
    )
    monkeypatch.setattr(sys, "exit", lambda code=0: None)

    app = QApplication.instance()
    if isinstance(app, QApplication):
        monkeypatch.setattr(app, "exec", lambda: 0)

    designer_main.main()


@pytest.mark.feature("F-DSN-SHELL-003", hash="e740c")
@pytest.mark.constraint("F-DSN-SHELL-003-C-001", hash="09149")
@pytest.mark.constraint("F-DSN-SHELL-003-C-002", hash="464b7")
def test_main_window_project_and_scene_selector(qapp: object, tmp_path: object, monkeypatch: object) -> None:
    """Verify project root setting updates scene selector combobox and loads scene on selection."""
    from pathlib import Path

    from PySide6.QtWidgets import QFileDialog

    ctx = DocumentContext()
    window = MainWindow(context=ctx)

    project_root = Path(str(tmp_path)) / "game_proj"
    scenes_dir = project_root / "assets" / "scenes"
    (scenes_dir / "room_diner").mkdir(parents=True)
    (scenes_dir / "room_kitchen").mkdir(parents=True)
    scene_file = scenes_dir / "room_diner" / "scene.yaml"
    scene_file_2 = scenes_dir / "room_kitchen" / "scene.yaml"
    from pacdesigner.state.scene_io import SceneIO

    SceneIO.save_scene(scene=SceneIO.create_empty_scene(scene_id="room_diner"), target_path=scene_file)
    SceneIO.save_scene(scene=SceneIO.create_empty_scene(scene_id="room_kitchen"), target_path=scene_file_2)

    # Mock QFileDialog.getExistingDirectory
    monkeypatch.setattr(QFileDialog, "getExistingDirectory", lambda *args, **kwargs: str(project_root))
    window.action_open_project()

    assert ctx.project_root == project_root.resolve()
    assert window._scene_selector.count() == 2
    assert window._scene_selector.itemText(0) == "room_diner"
    assert window._scene_selector.itemText(1) == "room_kitchen"

    # Verify Zoom to Fit action is bound and triggers
    window._zoom_fit_action.trigger()

    # Selecting item from combobox triggers load_scene
    window._on_scene_selected_from_combobox(index=1)
    assert ctx.file_path == scene_file_2.resolve()

    # Verify that external/auto scene_load updates combobox index (combobox sync on scene_loaded)
    ctx.load_scene(path=scene_file)
    assert window._scene_selector.currentIndex() == 0
    assert window._scene_selector.currentText() == "room_diner"


def test_main_window_open_and_save_as_dialogs(qapp: object, tmp_path: object, monkeypatch: object) -> None:
    """Verify action_open_scene and action_save_as_scene dialog handling."""
    from pathlib import Path

    from PySide6.QtWidgets import QFileDialog

    from pacdesigner.state.scene_io import SceneIO

    ctx = DocumentContext()
    window = MainWindow(context=ctx)

    scene_file = Path(str(tmp_path)) / "custom_scene.yaml"
    SceneIO.save_scene(scene=SceneIO.create_empty_scene(scene_id="custom_scene"), target_path=scene_file)

    # Mock open file dialog
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *args, **kwargs: (str(scene_file), "yaml"))
    window.action_open_scene()
    assert ctx.file_path == scene_file.resolve()

    # Mock save as dialog
    save_target = Path(str(tmp_path)) / "saved_copy.yaml"
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *args, **kwargs: (str(save_target), "yaml"))
    window.action_save_as_scene()
    assert save_target.exists()

    # Dialog cancelled (empty string) does not raise, and leaves active file_path unchanged
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *args, **kwargs: ("", ""))
    window.action_open_scene()
    assert ctx.file_path == save_target.resolve()


@pytest.mark.feature("F-DSN-SHELL-002", hash="d6af3")
@pytest.mark.constraint("F-DSN-SHELL-002-C-003", hash="8afac")
@pytest.mark.feature("F-DSN-SHELL-003", hash="e740c")
@pytest.mark.constraint("F-DSN-SHELL-003-C-005", hash="68f59")
@pytest.mark.constraint("F-DSN-SHELL-003-C-006", hash="e37d6")
@pytest.mark.constraint("F-DSN-SHELL-003-C-007", hash="2ad08")
@pytest.mark.constraint("F-DSN-SHELL-003-C-008", hash="f8e46")
def test_main_window_tool_actions(qapp: object) -> None:
    """Verify toolbar omits editing tools, adheres to 5 zones, and menu bar has 6 ordered menus."""
    from PySide6.QtWidgets import QToolBar

    ctx = DocumentContext()
    window = MainWindow(context=ctx)

    toolbars = window.findChildren(QToolBar)
    assert len(toolbars) > 0
    main_toolbar = toolbars[0]
    toolbar_actions = main_toolbar.actions()

    # Verify omission of geometry & selection tools
    assert window._select_tool_action not in toolbar_actions
    assert window._open_action not in toolbar_actions

    # Verify presence of undo / redo on toolbar
    assert window._undo_action in toolbar_actions
    assert window._redo_action in toolbar_actions

    # Verify menu structure: 6 top level menus
    menubar = window.menuBar()
    menu_titles = [a.text() for a in menubar.actions()]
    assert menu_titles == ["&File", "&Edit", "&View", "&Tools", "&Run", "&Help"]

    # Verify Help menu actions
    help_menu = next(a.menu() for a in menubar.actions() if a.text() == "&Help")
    assert help_menu is not None
    help_action_texts = [a.text() for a in help_menu.actions() if not a.isSeparator()]
    assert "&Documentation" in help_action_texts
    assert "&Keyboard Shortcuts" in help_action_texts
    assert "&About pacdesigner" in help_action_texts

    # Verify tooltips and icons on toolbar actions
    assert window._undo_action.toolTip().startswith("Undo")
    assert window._redo_action.toolTip().startswith("Redo")
    assert window._open_project_action.toolTip().startswith("Open Project")
    assert window._save_action.toolTip().startswith("Save Scene")
    assert window._zoom_fit_action.toolTip().startswith("Zoom to Fit")
    assert not window._open_project_action.icon().isNull()
    assert not window._save_action.icon().isNull()
    assert not window._undo_action.icon().isNull()
    assert not window._redo_action.icon().isNull()
    assert not window._zoom_fit_action.icon().isNull()


def test_main_window_toggle_panes(qapp: object) -> None:
    """Verify 3-pane toggle actions reflect and control DocumentContext."""
    ctx = DocumentContext()
    window = MainWindow(context=ctx)

    assert window._toggle_game_pane_action.isChecked() is True
    assert window._toggle_guide_pane_action.isChecked() is True
    assert window._toggle_edit_pane_action.isChecked() is True
    assert ctx.game_pane_visible is True
    assert ctx.guide_pane_visible is True
    assert ctx.edit_pane_visible is True

    # Trigger action to toggle guide off
    window._toggle_guide_pane_action.trigger()
    assert ctx.guide_pane_visible is False
    assert window._toggle_guide_pane_action.isChecked() is False

    # Programmatic change in context syncs back to action
    ctx.set_guide_pane_visible(visible=True)
    assert window._toggle_guide_pane_action.isChecked() is True

    # Trigger game pane toggle
    window._toggle_game_pane_action.trigger()
    assert ctx.game_pane_visible is False
    assert window._toggle_game_pane_action.isChecked() is False

    # Trigger edit pane toggle
    window._toggle_edit_pane_action.trigger()
    assert ctx.edit_pane_visible is False
    assert window._toggle_edit_pane_action.isChecked() is False


def test_lpc_sprite_creator_menu_and_toolbar_actions(qtbot: QtBot, tmp_path: Path) -> None:
    """Test Tools -> LPC Sprite Creator... and Set LPC Spritesheets Directory... actions."""
    from PySide6.QtWidgets import QFileDialog

    ctx = DocumentContext()
    ctx.set_project_root(project_root=tmp_path)
    window = MainWindow(context=ctx)
    qtbot.addWidget(window)

    assert window._lpc_sprite_creator_action.text() == "&LPC Sprite Creator..."
    assert window._set_lpc_spritesheets_dir_action.text() == "Set LPC &Spritesheets Directory..."

    with patch("pacdesigner.sprite_creator.dialog.LpcSpriteCreatorDialog.exec", return_value=0) as mock_exec:
        window._lpc_sprite_creator_action.trigger()
        mock_exec.assert_called_once()

    new_dir = str(tmp_path / "lpc_assets")
    with patch.object(QFileDialog, "getExistingDirectory", return_value=new_dir):
        window._set_lpc_spritesheets_dir_action.trigger()
    assert window.workspace_coordinator.get_lpc_spritesheets_dir() == Path(new_dir)


def test_pin_game_pane_action_toggles_canvas_and_persists_settings(qapp: object) -> None:
    """Pin GamePane action updates CanvasPaneWidget.pin_game_pane and persists to QSettings."""
    from PySide6.QtCore import QSettings

    from pacdesigner.app.main_window import MainWindow
    from pacdesigner.state.document_context import DocumentContext

    settings = QSettings("PACFramework", "PACDesigner")
    settings.remove("canvas/pin_game_pane")

    window = MainWindow(context=DocumentContext())
    assert window._pin_game_pane_action.isChecked() is True
    assert window._canvas_view.pin_game_pane is True

    window._pin_game_pane_action.setChecked(False)
    assert window._canvas_view.pin_game_pane is False
    assert settings.value("canvas/pin_game_pane", type=bool) is False

    window.close()
    settings.remove("canvas/pin_game_pane")


@pytest.mark.spec("F-DSN-PREVIEW-RUNNER-001-C-003")
def test_main_window_close_event_stops_preview(qapp: object) -> None:
    """Verify MainWindow.closeEvent stops any active preview subprocess."""
    ctx = DocumentContext()
    window = MainWindow(context=ctx)
    with patch.object(window._preview_coordinator, "action_stop_preview") as mock_stop:
        window.close()
        mock_stop.assert_called_once()


@pytest.mark.spec("F-DSN-SHELL-001-C-002")
def test_status_bar_updates_coordinates_on_canvas_cursor_move(qapp: object) -> None:
    """Verify status bar coordinate label updates dynamically when canvas cursor_moved emits and clears on leave."""
    ctx = DocumentContext()
    window = MainWindow(context=ctx)
    assert window._coords_label.text() == ""
    window._canvas_view.cursor_moved.emit(123.6, 456.2)
    assert window._coords_label.text() == "X: 124, Y: 456"
    window._canvas_view.cursor_left.emit()
    assert window._coords_label.text() == ""
    window.close()


@pytest.mark.spec("F-DSN-SHELL-002-C-001")
def test_menu_actions_bind_standard_keyboard_shortcuts(qapp: object) -> None:
    """Verify key menu actions bind standard accelerator keyboard shortcuts."""
    ctx = DocumentContext()
    window = MainWindow(context=ctx)
    assert window._zoom_fit_action.shortcut().toString() == "Ctrl+0"
    assert window._toggle_game_pane_action.shortcut().toString() == "Ctrl+1"
    assert window._toggle_guide_pane_action.shortcut().toString() == "Ctrl+2"
    assert window._toggle_edit_pane_action.shortcut().toString() == "Ctrl+3"
    assert window._documentation_action.shortcut().toString() == "F1"
    assert window._select_tool_action.shortcut().toString() == "S"
    window.close()


@pytest.mark.spec("F-DSN-SHELL-002-C-002")
def test_actions_disable_gracefully_without_active_scene(qapp: object) -> None:
    """Verify undo/redo and scene-dependent actions disable gracefully when no scene is loaded."""
    ctx = DocumentContext()
    window = MainWindow(context=ctx)
    assert ctx.file_path is None
    assert window._undo_action.isEnabled() is False
    assert window._redo_action.isEnabled() is False
    window.close()


@pytest.mark.spec("F-DSN-SHELL-002-C-003")
def test_menu_bar_hierarchy_and_tools_menu_cleanup(qapp: object) -> None:
    """Verify six top-level menus in order and absence of Add Vertex / Create Hotspot in Tools."""
    ctx = DocumentContext()
    window = MainWindow(context=ctx)
    menu_titles = [act.text().replace("&", "") for act in window.menuBar().actions()]
    assert menu_titles == ["File", "Edit", "View", "Tools", "Run", "Help"]

    tools_action = window.menuBar().actions()[3]
    tools_menu = tools_action.menu()
    assert tools_menu is not None
    tools_items = [act.text().replace("&", "") for act in tools_menu.actions() if not act.isSeparator()]
    assert "Add Vertex" not in tools_items
    assert "Create Hotspot" not in tools_items
    assert "Select / Move" in tools_items
    window.close()


def test_main_window_syncs_game_pane_viewport_to_project_resolution(qapp: object, tmp_path: Path) -> None:
    """Verify GamePane viewport syncs to project virtual resolution (e.g., 640x360) on load and project switch."""
    from pacframework.core.scene.models import WorldBoundsModel

    config_dir = tmp_path / "assets" / "config"
    config_dir.mkdir(parents=True)
    (config_dir / "game_config.yaml").write_text(
        "assets:\n  assets_dir: assets\n"
        "window:\n  width: 640\n  height: 360\n  title: Test\n"
        "resolution:\n  virtual_width: 640\n  virtual_height: 360\n"
        "gameplay:\n  starting_scene: room_test\n",
        encoding="utf-8",
    )

    ctx = DocumentContext()
    window = MainWindow(context=ctx)
    ctx.set_project_root(project_root=tmp_path)
    ctx.scene.scenery.world_bounds = WorldBoundsModel(width=1920, height=360)
    ctx.scene_loaded.emit()

    assert window._game_pane.viewport_width == 640
    assert window._game_pane.viewport_height == 360
    assert window._canvas_view._h_scrollbar.maximum() == 1280
    window.close()


def test_main_window_syncs_scrollbars_on_environment_changed(qapp: object, tmp_path: Path) -> None:
    """Toggling or updating world_bounds emits environment_changed and immediately updates scrollbars."""
    from pacdesigner.commands.scene_property_commands import UpdateWorldBoundsCommand

    config_dir = tmp_path / "assets" / "config"
    config_dir.mkdir(parents=True)
    (config_dir / "game_config.yaml").write_text(
        "assets:\n  assets_dir: assets\n"
        "window:\n  width: 640\n  height: 360\n  title: Test\n"
        "resolution:\n  virtual_width: 640\n  virtual_height: 360\n"
        "gameplay:\n  starting_scene: room_test\n",
        encoding="utf-8",
    )

    ctx = DocumentContext()
    window = MainWindow(context=ctx)
    ctx.set_project_root(project_root=tmp_path)
    assert window._canvas_view._h_scrollbar.maximum() == 0

    ctx.push_command(command=UpdateWorldBoundsCommand(context=ctx, width=1920, height=360))
    assert window._canvas_view._h_scrollbar.maximum() == 1280

    ctx.push_command(command=UpdateWorldBoundsCommand(context=ctx, width=None, height=None))
    assert window._canvas_view._h_scrollbar.maximum() == 0
    ctx._set_dirty(is_dirty=False)
    window.close()


@pytest.mark.spec("F-DSN-SHELL-005-C-001", "F-DSN-SHELL-005-C-002", "F-DSN-SHELL-005-C-003")
def test_new_scene_shell_entry_points_and_dirty_title_status(qapp: object, tmp_path: Path) -> None:
    """Verify New Scene menu/toolbar placement, enabled state, and dirty title/status for unsaved new scenes."""
    from pacframework.core.navigation import PixelPoint, PixelPolygon
    from pacframework.core.scene.models import PlayerSceneModel, SceneModel, SceneryModel, WalkboxModel

    ctx = DocumentContext()
    window = MainWindow(context=ctx)

    # Disabled when no project root is loaded
    assert not window._new_scene_action.isEnabled()

    # Present in File menu directly above Open Scene...
    file_menu = window.menuBar().actions()[0].menu()
    assert file_menu is not None
    file_items = [act.text().replace("&", "") for act in file_menu.actions() if not act.isSeparator()]
    assert file_items.index("New Scene...") + 1 == file_items.index("Open Scene...")

    # Enabled once project root is set
    ctx.set_project_root(project_root=tmp_path)
    assert window._new_scene_action.isEnabled()

    # Creating a new in-memory scene shows <scene_id> * in title and status bar
    new_scene = SceneModel(
        id="room_brand_new",
        player=PlayerSceneModel(
            start_point=PixelPoint(x=200, y=100),
            walkboxes=[
                WalkboxModel(
                    id="walkbox_1",
                    polygon=PixelPolygon(
                        vertices=[
                            PixelPoint(x=50, y=50),
                            PixelPoint(x=350, y=50),
                            PixelPoint(x=350, y=150),
                            PixelPoint(x=50, y=150),
                        ]
                    ),
                )
            ],
        ),
        scenery=SceneryModel(),
        hotspots=[],
    )
    ctx.create_new_scene(scene=new_scene)
    assert "room_brand_new *" in window.windowTitle()
    assert "room_brand_new*" in window._status_label.text()

    ctx._set_dirty(is_dirty=False)
    window.close()


@pytest.mark.spec("F-DSN-PROJECT-IO-008-C-001", "F-DSN-PROJECT-IO-008-C-003", "F-DSN-PROJECT-IO-008-C-004")
def test_close_event_guards_unsaved_changes(qapp: object, tmp_path: Path) -> None:
    """Verify MainWindow.closeEvent ignores close on Cancel/Save-cancel and accepts on Discard."""
    from PySide6.QtGui import QCloseEvent
    from PySide6.QtWidgets import QMessageBox

    ctx = DocumentContext()
    ctx.set_project_root(project_root=tmp_path)
    window = MainWindow(context=ctx)
    ctx._set_dirty(is_dirty=True)

    # Cancel aborts close
    ev_cancel = QCloseEvent()
    with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Cancel):
        window.closeEvent(ev_cancel)
    assert not ev_cancel.isAccepted()

    # Save chosen but Save-As cancelled aborts close
    ev_save_cancel = QCloseEvent()
    with (
        patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Save),
        patch.object(window, "action_save_scene", return_value=False),
    ):
        window.closeEvent(ev_save_cancel)
    assert not ev_save_cancel.isAccepted()

    # Discard accepts close
    ev_discard = QCloseEvent()
    with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Discard):
        window.closeEvent(ev_discard)
    assert ev_discard.isAccepted()
