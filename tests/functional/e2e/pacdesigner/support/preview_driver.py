"""Preview Runner and Run Configuration Dialog driver mixin."""

from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any
from unittest.mock import patch

from PySide6.QtCore import QProcess, Qt
from PySide6.QtWidgets import QCheckBox, QTableWidgetItem

from pacdesigner.preview.models import PreviewConfigModel
from pacdesigner.preview.run_dialog import RunConfigurationDialog

if TYPE_CHECKING:
    from pacdesigner.app.main_window import MainWindow


@dataclass(frozen=True, kw_only=True)
class PreviewDialogResult:
    """Typed result from RunConfigurationDialog interaction."""

    entrance_items: list[str]
    inventory_items: list[str]
    selected_entrance_data: str | None
    custom_position: tuple[int, int]
    checked_items: list[str]
    config: PreviewConfigModel


@dataclass(frozen=True, kw_only=True)
class PreviewRuntimeVerification:
    """Observed headless Arcade preview runtime state for CLI argument verification."""

    scene_id: str
    player_position: tuple[float, float]
    inventory_items: list[str]
    allow_menu: bool
    menu_ui_instantiated: bool
    menu_visible_after_esc: bool
    scene_id_after_exit_attempt: str


def _apply_dialog_story_variables(
    *,
    dialog: RunConfigurationDialog,
    story_variables: dict[str, Any],
) -> None:
    """Populate or update story variable rows inside RunConfigurationDialog._vars_table."""
    for var_name, val in story_variables.items():
        row = dialog._vars_table.rowCount()
        dialog._vars_table.insertRow(row)
        dialog._vars_table.setItem(row, 0, QTableWidgetItem(var_name))
        if isinstance(val, bool):
            cb = QCheckBox()
            cb.setChecked(val)
            dialog._vars_table.setCellWidget(row, 1, cb)
        else:
            dialog._vars_table.setItem(row, 1, QTableWidgetItem(str(val)))


class PreviewDriverMixin:
    """Driver actions for Preview Runner configuration and subprocess launch."""

    _window: "MainWindow"

    def _pace(self, message: str | None = None) -> None: ...

    def configure_preview_via_dialog(
        self,
        *,
        entrance_id: str | None = None,
        custom_position: tuple[int, int] | None = None,
        check_items: list[str] | None = None,
        story_variables: dict[str, Any] | None = None,
        isolate_scene: bool | None = None,
        disable_menu: bool | None = None,
        accept: bool = True,
    ) -> PreviewDialogResult:
        """Trigger Run -> Run Configuration... action, inspect/configure widgets, and accept or reject."""
        captured: list[PreviewDialogResult] = []

        def _fake_exec(dialog: RunConfigurationDialog) -> int:
            entrances = [dialog._entrance_combo.itemText(i) for i in range(dialog._entrance_combo.count())]
            inventory = [
                str(dialog._item_list.item(i).data(Qt.ItemDataRole.UserRole)) for i in range(dialog._item_list.count())
            ]
            if custom_position is not None:
                idx = dialog._entrance_combo.findData("__custom__")
                assert idx >= 0, "Custom Coordinates option not found in RunConfigurationDialog."
                dialog._entrance_combo.setCurrentIndex(idx)
                dialog._custom_x_spin.setValue(custom_position[0])
                dialog._custom_y_spin.setValue(custom_position[1])
            elif entrance_id is not None:
                idx = dialog._entrance_combo.findData(entrance_id)
                assert idx >= 0, f"Entrance '{entrance_id}' not found in RunConfigurationDialog."
                dialog._entrance_combo.setCurrentIndex(idx)

            if check_items is not None:
                for i in range(dialog._item_list.count()):
                    item = dialog._item_list.item(i)
                    item_id = str(item.data(Qt.ItemDataRole.UserRole))
                    state = Qt.CheckState.Checked if item_id in check_items else Qt.CheckState.Unchecked
                    item.setCheckState(state)

            if story_variables:
                _apply_dialog_story_variables(dialog=dialog, story_variables=story_variables)

            if isolate_scene is not None:
                dialog._isolate_check.setChecked(isolate_scene)
            if disable_menu is not None:
                dialog._disable_menu_check.setChecked(disable_menu)

            checked_now = [
                str(dialog._item_list.item(i).data(Qt.ItemDataRole.UserRole))
                for i in range(dialog._item_list.count())
                if dialog._item_list.item(i).checkState() == Qt.CheckState.Checked
            ]
            sel_data = dialog._entrance_combo.currentData()
            captured.append(
                PreviewDialogResult(
                    entrance_items=entrances,
                    inventory_items=inventory,
                    selected_entrance_data=str(sel_data) if sel_data is not None else None,
                    custom_position=(dialog._custom_x_spin.value(), dialog._custom_y_spin.value()),
                    checked_items=checked_now,
                    config=dialog.get_preview_config(),
                )
            )
            return int(
                RunConfigurationDialog.DialogCode.Accepted if accept else RunConfigurationDialog.DialogCode.Rejected
            )

        with patch.object(RunConfigurationDialog, "exec", _fake_exec):
            self._window._preview_coordinator._config_action.trigger()

        assert len(captured) == 1, "RunConfigurationDialog did not execute."
        self._pace("Interacted with RunConfigurationDialog via live Run -> Run Configuration... action")
        return captured[0]

    def launch_preview_mocked(self) -> tuple[str, list[str]]:
        """Trigger Run Preview action with QProcess.start mocked and return (program, args)."""
        captured: list[tuple[str, list[str]]] = []

        def _fake_start(program: str, arguments: list[str]) -> None:
            captured.append((program, list(arguments)))

        with patch.object(QProcess, "start", side_effect=_fake_start):
            self._window._preview_coordinator._run_action.trigger()
        assert len(captured) == 1
        self._pace("Launched preview runner with mocked QProcess")
        return captured[0]

    def stop_preview(self) -> None:
        """Trigger Stop Preview action via live toolbar/menu QAction."""
        self._window._preview_coordinator._stop_action.trigger()
        self._pace("Triggered Stop Preview action")

    def simulate_preview_exit(self, *, exit_code: int = 1) -> None:
        """Simulate preview child process exiting/crashing via QProcess.finished signal."""
        runner = self._window._preview_coordinator._runner
        assert runner._process is not None, "Preview QProcess is not active."
        runner._process.finished.emit(exit_code, QProcess.ExitStatus.NormalExit)
        self._pace(f"Simulated preview exit with code {exit_code}")

    def is_run_preview_enabled(self) -> bool:
        """Return True if Run Preview action is enabled."""
        return self._window._preview_coordinator._run_action.isEnabled()

    def is_stop_preview_enabled(self) -> bool:
        """Return True if Stop Preview action is enabled."""
        return self._window._preview_coordinator._stop_action.isEnabled()

    def verify_preview_runtime_from_cli_args(
        self,
        *,
        project_root: Path,
        args: list[str],
        exit_scene_target: str = "room_other",
    ) -> PreviewRuntimeVerification:
        """Boot headless PACGameplayView using captured preview CLI args and verify runtime isolation."""
        import arcade

        from pacframework.core.savegame.models import SaveGameDataModel
        from pacframework.presentation.commands import ChangeSceneCommand
        from pacframework.presentation.preview_bootstrap import create_preview_environment
        from pacframework.presentation.ui import DefaultMenuUI

        scene_id = args[args.index("--scene") + 1]
        scene_file = Path(args[args.index("--scene-file") + 1]) if "--scene-file" in args else None
        state_file = Path(args[args.index("--state-file") + 1]) if "--state-file" in args else None
        isolate_scene = "--isolate-scene" in args
        disable_menu = "--disable-menu" in args

        state_payload = (
            SaveGameDataModel.model_validate_json(state_file.read_text(encoding="utf-8"))
            if state_file is not None and state_file.exists()
            else None
        )

        arcade.close_window()
        window = arcade.Window(width=800, height=600, title="Headless Preview E2E", visible=False)
        try:
            config, view = create_preview_environment(
                project_root=project_root,
                scene_id=scene_id,
                scene_file=scene_file,
                state_payload=state_payload,
                isolate_scene=isolate_scene,
                disable_menu=disable_menu,
            )
            window.show_view(view)
            view.setup()

            assert view.context.player is not None
            pos = (float(view.context.player.position.x), float(view.context.player.position.y))
            inv_items = list(view.context.inventory.items)

            view.on_key_press(arcade.key.ESCAPE, 0)
            menu_ui_instantiated = view.ui_manager.get_element_by_type(element_type=DefaultMenuUI) is not None
            menu_visible = view.ui_manager.has_active_modal()

            view.command_dispatcher.dispatch(command=ChangeSceneCommand(target_scene=exit_scene_target))
            assert view.context.scene_manager.current_scene is not None
            scene_after_exit = view.context.scene_manager.current_scene.id

            return PreviewRuntimeVerification(
                scene_id=view.context.scene_manager.current_scene.id,
                player_position=pos,
                inventory_items=inv_items,
                allow_menu=config.gameplay.allow_menu,
                menu_ui_instantiated=menu_ui_instantiated,
                menu_visible_after_esc=menu_visible,
                scene_id_after_exit_attempt=scene_after_exit,
            )
        finally:
            window.close()
            arcade.close_window()
