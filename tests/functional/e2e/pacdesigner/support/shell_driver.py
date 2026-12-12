"""Shell, menu bar, toolbar, undo/redo, and project I/O driver mixin."""

from typing import TYPE_CHECKING, Literal

from PySide6.QtCore import QEvent, QPointF, Qt
from PySide6.QtGui import QMouseEvent
from PySide6.QtWidgets import QToolBar, QToolButton

if TYPE_CHECKING:
    from pacdesigner.app.main_window import MainWindow
    from pacdesigner.canvaspane.canvas_pane_widget import CanvasPaneWidget
    from pacdesigner.state.document_context import DocumentContext


class ShellDriverMixin:
    """Driver actions for MainWindow shell, menus, toolbar, undo/redo, and project I/O."""

    _window: "MainWindow"
    _context: "DocumentContext"
    _canvas_pane: "CanvasPaneWidget | None"

    def _pace(self, message: str | None = None) -> None: ...

    def undo(self) -> None:
        """Trigger undo through MainWindow._undo_action."""
        assert self._window._undo_action.isEnabled(), "MainWindow Undo action is disabled."
        self._window._undo_action.trigger()
        self._pace("Triggered Undo via MainWindow._undo_action")

    def redo(self) -> None:
        """Trigger redo through MainWindow._redo_action."""
        assert self._window._redo_action.isEnabled(), "MainWindow Redo action is disabled."
        self._window._redo_action.trigger()
        self._pace("Triggered Redo via MainWindow._redo_action")

    def is_dirty(self) -> bool:
        """Return True if document currently has unsaved changes."""
        return self._context.is_dirty

    def get_top_level_menu_titles(self) -> list[str]:
        """Return ordered top-level menu bar titles without mnemonic ampersands."""
        return [act.text().replace("&", "") for act in self._window.menuBar().actions()]

    def get_menu_structure(self, *, menu_title: str) -> list[str]:
        """Return action labels (and '---' for separators) in a top-level menu."""
        for act in self._window.menuBar().actions():
            if act.text().replace("&", "") == menu_title and act.menu() is not None:
                items: list[str] = []
                for sub_act in act.menu().actions():
                    if sub_act.isSeparator():
                        items.append("---")
                    else:
                        items.append(sub_act.text().replace("&", ""))
                return items
        raise AssertionError(f"Menu '{menu_title}' not found in menuBar.")

    def get_submenu_structure(self, *, menu_title: str, submenu_title: str) -> list[str]:
        """Return action labels (and '---' for separators) inside a nested submenu."""
        for act in self._window.menuBar().actions():
            if act.text().replace("&", "") == menu_title and act.menu() is not None:
                for sub_act in act.menu().actions():
                    if sub_act.text().replace("&", "") == submenu_title and sub_act.menu() is not None:
                        return [
                            "---" if nested.isSeparator() else nested.text().replace("&", "")
                            for nested in sub_act.menu().actions()
                        ]
        raise AssertionError(f"Submenu '{menu_title} -> {submenu_title}' not found in menuBar.")

    def is_action_enabled(self, *, action_attr: str) -> bool:
        """Return True if a named MainWindow QAction attribute is currently enabled."""
        action = getattr(self._window, action_attr)
        return bool(action.isEnabled())

    def get_action_shortcut(self, *, action_attr: str) -> str:
        """Return portable shortcut text for a MainWindow QAction attribute."""
        action = getattr(self._window, action_attr)
        return str(action.shortcut().toString())

    def get_toolbar_zones(self) -> list[list[str]]:
        """Return main toolbar actions grouped by separator zones."""
        toolbar = self._window.findChild(QToolBar)
        assert toolbar is not None, "Main toolbar not found on MainWindow."
        zones: list[list[str]] = [[]]
        for act in toolbar.actions():
            if act.isSeparator():
                zones.append([])
            elif act.text():
                zones[-1].append(act.text().replace("&", ""))
            elif toolbar.widgetForAction(act) is not None:
                zones[-1].append("<widget>")
        return [zone for zone in zones if zone]

    def get_toolbar_button_metadata(self) -> list[dict[str, object]]:
        """Return icon, tooltip, and text metadata for toolbar buttons."""
        toolbar = self._window.findChild(QToolBar)
        assert toolbar is not None, "Main toolbar not found on MainWindow."
        meta: list[dict[str, object]] = []
        for act in toolbar.actions():
            if act.isSeparator() or not act.text():
                continue
            widget = toolbar.widgetForAction(act)
            if isinstance(widget, QToolButton):
                meta.append(
                    {
                        "text": act.text().replace("&", ""),
                        "has_icon": not act.icon().isNull(),
                        "tooltip": act.toolTip(),
                        "tool_button_style": widget.toolButtonStyle(),
                    }
                )
        return meta

    def get_scene_selector_items(self) -> list[str]:
        """Return all scene names listed in the toolbar scene combobox."""
        combo = self._window._scene_selector
        return [combo.itemText(i) for i in range(combo.count())]

    def get_selected_scene_name(self) -> str:
        """Return the currently selected scene name in the toolbar combobox."""
        return self._window._scene_selector.currentText()

    def select_scene_from_toolbar(self, *, scene_name: str) -> None:
        """Select a scene by name from the toolbar scene combobox."""
        combo = self._window._scene_selector
        idx = combo.findText(scene_name)
        assert idx >= 0, f"Scene '{scene_name}' not found in toolbar combobox."
        combo.setCurrentIndex(idx)
        self._pace(f"Selected scene '{scene_name}' from toolbar combobox")

    def is_undo_enabled(self) -> bool:
        """Return True if the Undo toolbar/menu action is enabled."""
        return self._window._undo_action.isEnabled()

    def is_redo_enabled(self) -> bool:
        """Return True if the Redo toolbar/menu action is enabled."""
        return self._window._redo_action.isEnabled()

    def is_pane_checked(self, *, pane: Literal["game", "guide", "edit"]) -> bool:
        """Return checked state of the master pane action."""
        mapping = {
            "game": self._window._toggle_game_pane_action,
            "guide": self._window._toggle_guide_pane_action,
            "edit": self._window._toggle_edit_pane_action,
        }
        return mapping[pane].isChecked()

    def move_cursor_over_canvas(self, *, offset_x: int, offset_y: int) -> None:
        """Dispatch a synthetic mouse move event relative to the central canvas center."""
        assert self._canvas_pane is not None, "CanvasPaneWidget is not initialized."
        center = self._canvas_pane.rect().center()
        pos = QPointF(float(center.x() + offset_x), float(center.y() + offset_y))
        event = QMouseEvent(
            QEvent.Type.MouseMove,
            pos,
            self._canvas_pane.mapToGlobal(pos.toPoint()).toPointF(),
            Qt.MouseButton.NoButton,
            Qt.MouseButton.NoButton,
            Qt.KeyboardModifier.NoModifier,
        )
        self._canvas_pane.mouseMoveEvent(event)
        self._canvas_pane.update()
        self._pace(f"Moved cursor over canvas to center+({offset_x}, {offset_y})")

    def get_status_coords_text(self) -> str:
        """Return the status bar coordinate label text."""
        return self._window._coords_label.text()

    def create_empty_shell_driver(self) -> "ShellDriverMixin":
        """Create a driver bound to a fresh empty MainWindow with no project or scene."""
        from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

        from pacdesigner.app.main_window import MainWindow
        from pacdesigner.state.document_context import DocumentContext

        empty_win = MainWindow(context=DocumentContext())
        return DesignerAppDriver(
            window=empty_win,
            qtbot=self._qtbot,  # type: ignore[attr-defined]
            slowmo_ms=self._slowmo_ms,  # type: ignore[attr-defined]
            capsys=self._capsys,  # type: ignore[attr-defined]
        )

    def is_scene_selector_enabled(self) -> bool:
        """Return True if the toolbar scene selector combobox is enabled."""
        return self._window._scene_selector.isEnabled()

    def is_stop_preview_enabled(self) -> bool:
        """Return True if the Stop Preview action is enabled."""
        return self._window._preview_coordinator._stop_action.isEnabled()

    def close_window(self) -> None:
        """Close the wrapped MainWindow."""
        self._window.close()

    def reload_project(self, *, project_root: object) -> None:
        """Force-reload project root so scene discovery rescans disk files."""
        self._context.set_project_root(project_root="")
        self._context.set_project_root(project_root=str(project_root))
        self._pace("Reloaded project root")

    def select_scene_in_toolbar(self, *, name_contains: str) -> None:
        """Select a discovered scene by substring in MainWindow's toolbar scene selector."""
        from PySide6.QtWidgets import QApplication

        combo = self._window._scene_selector
        for i in range(combo.count()):
            if name_contains in combo.itemText(i) or name_contains in str(combo.itemData(i)):
                combo.setCurrentIndex(i)
                QApplication.processEvents()
                self._pace(f"Selected scene '{combo.itemText(i)}' from toolbar")
                return
        available = [combo.itemText(i) for i in range(combo.count())]
        raise AssertionError(f"Scene containing '{name_contains}' not found in toolbar. Available: {available}")

    def save_scene(self) -> None:
        """Trigger File -> Save Scene QAction."""
        self._window._save_action.trigger()
        self._pace("Triggered File -> Save Scene action")

    def get_window_title(self) -> str:
        """Return MainWindow title string."""
        return self._window.windowTitle()

    def get_status_bar_message(self) -> str:
        """Return current status bar message text."""
        return self._window.statusBar().currentMessage()

    def create_window_for_project(self, *, project_root: object) -> "ShellDriverMixin":
        """Create a new MainWindow attached to an existing project root (restoring workspace state)."""
        from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

        from pacdesigner.app.main_window import MainWindow
        from pacdesigner.state.document_context import DocumentContext

        ctx = DocumentContext()
        ctx.set_project_root(project_root=str(project_root))
        win = MainWindow(context=ctx)
        return DesignerAppDriver(
            window=win,
            qtbot=self._qtbot,  # type: ignore[attr-defined]
            slowmo_ms=self._slowmo_ms,  # type: ignore[attr-defined]
            capsys=self._capsys,  # type: ignore[attr-defined]
        )

    def zoom_canvas_via_wheel(self, *, steps: int) -> None:
        """Dispatch real QWheelEvent(s) to CanvasPaneWidget to zoom in (>0) or out (<0)."""
        from PySide6.QtCore import QPoint
        from PySide6.QtGui import QWheelEvent
        from PySide6.QtWidgets import QApplication

        assert self._canvas_pane is not None, "CanvasPaneWidget is not initialized."
        center = QPointF(self._canvas_pane.rect().center())
        global_center = QPointF(self._canvas_pane.mapToGlobal(center.toPoint()))
        delta_y = 120 if steps > 0 else -120
        for _ in range(abs(steps)):
            event = QWheelEvent(
                center,
                global_center,
                QPoint(0, 0),
                QPoint(0, delta_y),
                Qt.MouseButton.NoButton,
                Qt.KeyboardModifier.NoModifier,
                Qt.ScrollPhase.NoScrollPhase,
                False,
            )
            self._canvas_pane.wheelEvent(event)
        QApplication.processEvents()
        self._pace(f"Zoomed canvas via wheel ({steps} steps)")

    def pan_canvas_via_drag(self, *, dx: float, dy: float) -> None:
        """Dispatch real middle-button press/move/release QMouseEvents to pan CanvasPaneWidget."""
        from PySide6.QtWidgets import QApplication

        assert self._canvas_pane is not None, "CanvasPaneWidget is not initialized."
        start = QPointF(self._canvas_pane.rect().center())
        end = QPointF(start.x() + dx, start.y() + dy)

        press = QMouseEvent(
            QEvent.Type.MouseButtonPress,
            start,
            QPointF(self._canvas_pane.mapToGlobal(start.toPoint())),
            Qt.MouseButton.MiddleButton,
            Qt.MouseButton.MiddleButton,
            Qt.KeyboardModifier.NoModifier,
        )
        move = QMouseEvent(
            QEvent.Type.MouseMove,
            end,
            QPointF(self._canvas_pane.mapToGlobal(end.toPoint())),
            Qt.MouseButton.NoButton,
            Qt.MouseButton.MiddleButton,
            Qt.KeyboardModifier.NoModifier,
        )
        release = QMouseEvent(
            QEvent.Type.MouseButtonRelease,
            end,
            QPointF(self._canvas_pane.mapToGlobal(end.toPoint())),
            Qt.MouseButton.MiddleButton,
            Qt.MouseButton.NoButton,
            Qt.KeyboardModifier.NoModifier,
        )
        self._canvas_pane.mousePressEvent(press)
        self._canvas_pane.mouseMoveEvent(move)
        self._canvas_pane.mouseReleaseEvent(release)
        QApplication.processEvents()
        self._pace(f"Panned canvas via middle-button drag ({dx}, {dy})")

    def get_canvas_zoom(self) -> float:
        """Return current canvas viewport zoom factor."""
        assert self._canvas_pane is not None, "CanvasPaneWidget is not initialized."
        return float(self._canvas_pane.current_zoom)

    def get_canvas_pan(self) -> tuple[float, float]:
        """Return current canvas viewport pan offset (x, y)."""
        assert self._canvas_pane is not None, "CanvasPaneWidget is not initialized."
        offset = self._canvas_pane.pan_offset
        return (float(offset.x()), float(offset.y()))

    def wait_until(self, *, predicate: object, timeout_ms: int = 3000) -> None:
        """Wait until predicate() returns True using the driver's QtBot."""
        self._qtbot.waitUntil(predicate, timeout=timeout_ms)  # type: ignore[attr-defined]

    def shutdown_workspace(self) -> None:
        """Persist workspace and per-scene settings via WorkspaceCoordinator.shutdown()."""
        self._window.workspace_coordinator.shutdown()
        self._pace("Shutdown workspace coordinator")

    def trigger_undo_shortcut_in_inspector(
        self,
        *,
        redo: bool = False,
        use_shift_z: bool = False,
    ) -> None:
        """Focus an inspector input widget and dispatch a real Ctrl+Z/Ctrl+Y QKeyEvent."""
        from PySide6.QtCore import QEvent
        from PySide6.QtGui import QKeyEvent
        from PySide6.QtWidgets import QApplication, QDoubleSpinBox, QLineEdit, QSpinBox

        panel = self._window.inspector_panel
        target = panel.findChild(QSpinBox) or panel.findChild(QDoubleSpinBox) or panel.findChild(QLineEdit)
        assert target is not None, "No focusable input editor found in InspectorPanel."
        target.setFocus()
        QApplication.processEvents()

        if redo:
            key = Qt.Key.Key_Z if use_shift_z else Qt.Key.Key_Y
            mods = (
                Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier
                if use_shift_z
                else Qt.KeyboardModifier.ControlModifier
            )
        else:
            key = Qt.Key.Key_Z
            mods = Qt.KeyboardModifier.ControlModifier

        event = QKeyEvent(QEvent.Type.KeyPress, key, mods)
        QApplication.sendEvent(target, event)
        QApplication.processEvents()
        self._pace(f"Dispatched real {'Redo' if redo else 'Undo'} QKeyEvent from focused inspector field")
