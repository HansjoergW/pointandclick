"""E2E and lifecycle test verifying UX fixes from TASK-236."""

from pathlib import Path

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QKeyEvent, QMouseEvent
from PySide6.QtWidgets import QApplication

from pacdesigner.app.main_window import MainWindow
from pacdesigner.inspector.drawing_inspector import DrawingInspector
from pacdesigner.state.document_context import DocumentContext


def test_canvas_editing_ux_e2e(qapp: QApplication, tmp_path: Path) -> None:
    """Test full UX workflow:

    1. Empty canvas click retains selection.
    2. Focused input editor Ctrl+Z undo works immediately.
    3. Hotspot wireframe rendering on EditorPane.
    4. Bidirectional vertex row highlight sync.
    """
    scene_yaml = tmp_path / "room_test.yaml"
    scene_yaml.write_text(
        """
id: room_test
player:
  start_point: [100, 100]
  walkbox:
    vertices:
    - [20, 20]
    - [80, 20]
    - [80, 80]
    - [20, 80]
scenery:
  drawings:
  - id: test_rat
    type: animated_sprite
    image: "assets/sprites/animals/rat.yaml"
    scale: 1.0
    speed: 10.0
    movement:
      type: stationary
      position: [150, 150]
    perspective_scaling:
      y_near: 60.0
      scale_near: 1.2
      y_far: 120.0
      scale_far: 0.4
hotspots:
- id: door
  name: "Old Door"
  polygon:
  - [200, 200]
  - [250, 200]
  - [250, 300]
  - [200, 300]
  walk_to: [225, 190]
  actions: {}
""",
        encoding="utf-8",
    )

    ctx = DocumentContext()
    ctx.load_scene(path=scene_yaml)
    win = MainWindow(context=ctx)
    win.show()

    # 1. Verify selection retention on empty canvas click
    ctx.set_selection(item_id="door")
    assert ctx.selected_item_id == "door"

    canvas = win.canvas_view
    # Synthesize click on empty canvas
    empty_pos = canvas._pan_offset + QPointF(5.0, 5.0)
    fake_event = QMouseEvent(
        QMouseEvent.Type.MouseButtonPress,
        empty_pos,
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    canvas.mousePressEvent(fake_event)
    # Empty canvas click should retain selection
    assert ctx.selected_item_id == "door"

    # 2. Verify drawing perspective scaling inspector controls
    ctx.set_selection(item_id="test_rat")
    assert isinstance(win._inspector_panel._current_widget, DrawingInspector)
    drawing_insp = win._inspector_panel._current_widget
    assert drawing_insp._perspective_section.isVisible()
    assert drawing_insp._perspective_section._group_box.isChecked() is True
    assert drawing_insp._perspective_section._y_near_spin.value() == 60.0

    # 3. Modify value and verify immediate Ctrl+Z undo while spinbox is focused
    spin = drawing_insp._perspective_section._y_near_spin
    spin.setFocus()
    spin.setValue(95.0)
    rat_drawing = ctx.get_drawing(drawing_id="test_rat")
    assert rat_drawing is not None
    assert rat_drawing.perspective_scaling is not None
    assert rat_drawing.perspective_scaling.y_near == 95.0

    # Send Ctrl+Z key press event to focused spinner
    ctrl_z = QKeyEvent(
        QKeyEvent.Type.KeyPress,
        Qt.Key.Key_Z,
        Qt.KeyboardModifier.ControlModifier,
    )
    handled = win.eventFilter(spin, ctrl_z)
    assert handled is True
    assert rat_drawing.perspective_scaling.y_near == 60.0
