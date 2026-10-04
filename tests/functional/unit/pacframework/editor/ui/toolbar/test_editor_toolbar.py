"""Functional unit tests for EditorToolbar widget."""

import arcade
import arcade.gui

from pacframework.editor.canvas.overlays.layer_filters import LayerVisibility
from pacframework.editor.ui.toolbar.editor_toolbar import EditorToolbar


def test_editor_toolbar_construction(headless_arcade_window: arcade.Window) -> None:
    """Verify EditorToolbar constructs with correct widgets and initial states."""
    layers = LayerVisibility()
    layers.show_walkbox = True
    layers.show_hotspots = False

    saved = False
    undone = False
    redone = False
    debugged = False
    opened = False

    def on_save() -> None:
        nonlocal saved
        saved = True

    def on_undo() -> None:
        nonlocal undone
        undone = True

    def on_redo() -> None:
        nonlocal redone
        redone = True

    def on_debug() -> None:
        nonlocal debugged
        debugged = True

    def on_open() -> None:
        nonlocal opened
        opened = True

    toolbar = EditorToolbar(
        layers=layers,
        on_save=on_save,
        on_undo=on_undo,
        on_redo=on_redo,
        on_debug=on_debug,
        on_open_scene=on_open,
    )

    assert toolbar.widget is not None
    assert isinstance(toolbar.widget, arcade.gui.UIBoxLayout)

    # Trigger action callbacks directly
    toolbar._on_save()
    assert saved is True

    toolbar._on_undo()
    assert undone is True

    toolbar._on_redo()
    assert redone is True

    toolbar._on_debug()
    assert debugged is True

    toolbar._on_open_scene()
    assert opened is True


def test_editor_toolbar_layer_toggles(headless_arcade_window: arcade.Window) -> None:
    """Verify toolbar toggles layer visibility and dispatches callback."""
    layers = LayerVisibility()
    toggled: list[tuple[str, bool]] = []

    def on_toggle(layer: str, active: bool) -> None:
        toggled.append((layer, active))

    toolbar = EditorToolbar(
        layers=layers,
        on_save=lambda: None,
        on_undo=lambda: None,
        on_redo=lambda: None,
        on_debug=lambda: None,
        on_open_scene=lambda: None,
        on_layer_toggle_changed=on_toggle,
    )

    # Toggle walkbox
    initial_walkbox = layers.show_walkbox
    toolbar._toggle_layer(layer_name="walkbox")
    assert layers.show_walkbox == (not initial_walkbox)
    assert toggled[-1] == ("walkbox", not initial_walkbox)

    # Toggle hotspots
    initial_hotspots = layers.show_hotspots
    toolbar._toggle_layer(layer_name="hotspots")
    assert layers.show_hotspots == (not initial_hotspots)
    assert toggled[-1] == ("hotspots", not initial_hotspots)

    # Toggle grid
    initial_grid = layers.show_grid
    toolbar._toggle_layer(layer_name="grid")
    assert layers.show_grid == (not initial_grid)
    assert toggled[-1] == ("grid", not initial_grid)

    # Toggle scenery
    initial_bg = layers.show_background
    toolbar._toggle_layer(layer_name="scenery")
    assert layers.show_background == (not initial_bg)
    assert toggled[-1] == ("scenery", not initial_bg)

    # Refresh layer toggles externally
    toolbar.refresh_layer_toggles()
