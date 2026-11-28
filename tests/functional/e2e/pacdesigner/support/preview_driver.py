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
        """Open RunConfigurationDialog, inspect options, apply settings, and persist."""
        coord = self._window._preview_coordinator
        dialog = RunConfigurationDialog(
            context=self._window._context,
            initial_config=coord._preview_config or coord._load_persisted_preview_config(),
            parent=self._window,
        )
        entrance_items = [dialog._entrance_combo.itemText(i) for i in range(dialog._entrance_combo.count())]
        inventory_items = [
            str(dialog._item_list.item(i).data(Qt.ItemDataRole.UserRole)) for i in range(dialog._item_list.count())
        ]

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

        with patch.object(dialog, "exec", return_value=RunConfigurationDialog.DialogCode.Accepted):
            assert dialog.exec() == RunConfigurationDialog.DialogCode.Accepted

        cfg = dialog.get_preview_config()
        coord._preview_config = cfg
        coord._persist_preview_config(config=cfg)
        dialog.close()
        self._pace("Configured preview launch parameters via RunConfigurationDialog")
        return PreviewDialogResult(
            entrance_items=entrance_items,
            inventory_items=inventory_items,
            config=cfg,
        )

    def launch_preview_mocked(self) -> tuple[str, list[str]]:
        """Trigger Run Preview with QProcess.start mocked and return (program, args)."""
        captured: list[tuple[str, list[str]]] = []

        def _fake_start(program: str, arguments: list[str]) -> None:
            captured.append((program, list(arguments)))

        with patch.object(QProcess, "start", side_effect=_fake_start):
            self._window._preview_coordinator.action_run_preview()
        assert len(captured) == 1
        self._pace("Launched preview runner with mocked QProcess")
        return captured[0]

    def simulate_preview_exit(self, *, exit_code: int = 1) -> None:
        """Simulate preview child process exiting/crashing."""
        self._window._preview_coordinator._runner._on_finished(exit_code=exit_code)
        self._pace(f"Simulated preview exit with code {exit_code}")

    def is_run_preview_enabled(self) -> bool:
        """Return True if Run Preview action is enabled."""
        return self._window._preview_coordinator._run_action.isEnabled()

    def is_stop_preview_enabled(self) -> bool:
        """Return True if Stop Preview action is enabled."""
        return self._window._preview_coordinator._stop_action.isEnabled()
