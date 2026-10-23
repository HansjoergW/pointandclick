"""Canvas mouse event abstraction decoupled from Qt widgets for headless testing."""

from dataclasses import dataclass

from PySide6.QtCore import Qt

from pacframework.core.navigation.geometry import Point


@dataclass(frozen=True)
class CanvasMouseEvent:
    """Canvas mouse event carrying scene coordinates, button, and modifier state.

    Attributes:
        scene_pos: Position of the cursor in scene coordinate space.
        button: The mouse button that triggered the event (default: NoButton).
        modifiers: Keyboard modifiers active during the event.
    """

    scene_pos: Point
    button: Qt.MouseButton = Qt.MouseButton.NoButton
    modifiers: Qt.KeyboardModifier = Qt.KeyboardModifier.NoModifier
