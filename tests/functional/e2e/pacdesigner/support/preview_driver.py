"""Preview Runner and Run Configuration Dialog driver mixin."""

from dataclasses import dataclass
from typing import TYPE_CHECKING
from unittest.mock import patch

from PySide6.QtCore import QProcess, Qt

from pacdesigner.preview.models import PreviewConfigModel
from pacdesigner.preview.run_dialog import RunConfigurationDialog

if TYPE_CHECKING:
    from pacdesigner.app.main_window import MainWindow


@dataclass(frozen=True, kw_only=True)
class PreviewDialogResult:
    """Typed result from RunConfigurationDialog interaction."""

    entrance_items: list[str]
    inventory_items: list[str]
    config: PreviewConfigModel


class PreviewDriverMixin:
    """Driver actions for Preview Runner configuration and subprocess launch."""

    _window: "MainWindow"

    def _pace(self, message: str | None = None) -> None: ...

    def configure_preview_via_dialog(
        self,
        *,
        entrance_id: str | None = None,
        check_items: list[str] | None = None,
        isolate_scene: bool = True,
        disable_menu: bool = True,
    ) -> PreviewDialogResult:
        """Trigger Run Configuration action, configure RunConfigurationDialog widgets, and accept."""
        captured_entrances: list[str] = []
        captured_inventory: list[str] = []
        captured_config: list[PreviewConfigModel] = []

        def _fake_exec(dialog: RunConfigurationDialog) -> int:
            captured_entrances.extend(dialog._entrance_combo.itemText(i) for i in range(dialog._entrance_combo.count()))
            captured_inventory.extend(
                str(dialog._item_list.item(i).data(Qt.ItemDataRole.UserRole)) for i in range(dialog._item_list.count())
            )
            if entrance_id is not None:
                idx = dialog._entrance_combo.findData(entrance_id)
                assert idx >= 0, f"Entrance '{entrance_id}' not found in RunConfigurationDialog."
                dialog._entrance_combo.setCurrentIndex(idx)

            if check_items:
                for i in range(dialog._item_list.count()):
                    item = dialog._item_list.item(i)
                    if str(item.data(Qt.ItemDataRole.UserRole)) in check_items:
                        item.setCheckState(Qt.CheckState.Checked)

            dialog._isolate_check.setChecked(isolate_scene)
            dialog._disable_menu_check.setChecked(disable_menu)
            captured_config.append(dialog.get_preview_config())
            return int(RunConfigurationDialog.DialogCode.Accepted)

        with patch.object(RunConfigurationDialog, "exec", _fake_exec):
            self._window._preview_coordinator._config_action.trigger()

        assert len(captured_config) == 1, "RunConfigurationDialog did not execute."
        self._pace("Configured preview launch parameters via RunConfigurationDialog")
        return PreviewDialogResult(
            entrance_items=captured_entrances,
            inventory_items=captured_inventory,
            config=captured_config[0],
        )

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
