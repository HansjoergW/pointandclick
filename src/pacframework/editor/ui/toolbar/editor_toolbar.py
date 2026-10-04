"""Top Action Toolbar widget for Visual Scene Editor."""

from collections.abc import Callable

import arcade.gui
from arcade.types.color import Color

from pacframework.editor.canvas.overlays.layer_filters import LayerVisibility
from pacframework.editor.ui.toolbar.toolbar_styles import (
    COLOR_PANEL_BG,
    COLOR_PANEL_BORDER,
    COLOR_TEXT_MUTED,
    STYLE_TOOLBAR_BUTTON,
    STYLE_TOOLBAR_TOGGLE_ACTIVE,
)


class EditorToolbar:
    """Top-docked action toolbar built with arcade.gui."""

    def __init__(
        self,
        *,
        layers: LayerVisibility,
        on_save: Callable[[], None],
        on_undo: Callable[[], None],
        on_redo: Callable[[], None],
        on_debug: Callable[[], None],
        on_open_scene: Callable[[], None],
        on_layer_toggle_changed: Callable[[str, bool], None] | None = None,
    ) -> None:
        """Initialize EditorToolbar.

        Args:
            layers: Current layer visibility state.
            on_save: Callback triggered by save button.
            on_undo: Callback triggered by undo button.
            on_redo: Callback triggered by redo button.
            on_debug: Callback triggered by debug simulation button.
            on_open_scene: Callback triggered by open scene button.
            on_layer_toggle_changed: Optional callback when a layer filter toggle is clicked.
        """
        self._layers = layers
        self._on_save = on_save
        self._on_undo = on_undo
        self._on_redo = on_redo
        self._on_debug = on_debug
        self._on_open_scene = on_open_scene
        self._on_layer_toggle_changed = on_layer_toggle_changed

        self._walkbox_btn: arcade.gui.UIFlatButton | None = None
        self._hotspots_btn: arcade.gui.UIFlatButton | None = None
        self._grid_btn: arcade.gui.UIFlatButton | None = None
        self._scenery_btn: arcade.gui.UIFlatButton | None = None

        self._widget = self._build_layout()

    @property
    def widget(self) -> arcade.gui.UIWidget:
        """Return the root UIWidget representing the toolbar."""
        return self._widget

    def _build_layout(self) -> arcade.gui.UIWidget:
        """Build the horizontal toolbar layout with grouped action buttons."""
        bar = (
            arcade.gui.UIBoxLayout(vertical=False, space_between=6, height=36)
            .with_background(color=COLOR_PANEL_BG)
            .with_border(width=1, color=COLOR_PANEL_BORDER)
            .with_padding(left=8, right=8, top=4, bottom=4)
        )

        # File & History Group
        btn_save = arcade.gui.UIFlatButton(
            text="💾 Save (Ctrl+S)",
            width=105,
            height=26,
            style=STYLE_TOOLBAR_BUTTON,
        )
        btn_save.set_handler("on_click", lambda _e: self._on_save())
        bar.add(btn_save)

        btn_undo = arcade.gui.UIFlatButton(
            text="↩ Undo (Ctrl+Z)",
            width=105,
            height=26,
            style=STYLE_TOOLBAR_BUTTON,
        )
        btn_undo.set_handler("on_click", lambda _e: self._on_undo())
        bar.add(btn_undo)

        btn_redo = arcade.gui.UIFlatButton(
            text="↪ Redo (Ctrl+Y)",
            width=105,
            height=26,
            style=STYLE_TOOLBAR_BUTTON,
        )
        btn_redo.set_handler("on_click", lambda _e: self._on_redo())
        bar.add(btn_redo)

        # Divider
        bar.add(self._create_divider())

        # Session / Run Group
        btn_debug = arcade.gui.UIFlatButton(
            text="▶ Debug (F5)",
            width=95,
            height=26,
            style=STYLE_TOOLBAR_BUTTON,
        )
        btn_debug.set_handler("on_click", lambda _e: self._on_debug())
        bar.add(btn_debug)

        btn_open = arcade.gui.UIFlatButton(
            text="📂 Open (Ctrl+O)",
            width=105,
            height=26,
            style=STYLE_TOOLBAR_BUTTON,
        )
        btn_open.set_handler("on_click", lambda _e: self._on_open_scene())
        bar.add(btn_open)

        # Divider
        bar.add(self._create_divider())

        # Layer Overlays Group
        label_overlays = arcade.gui.UILabel(
            text="Overlays:",
            font_size=10,
            text_color=COLOR_TEXT_MUTED,
            width=55,
            height=26,
        )
        bar.add(label_overlays)

        self._walkbox_btn = arcade.gui.UIFlatButton(
            text="Walkbox [1]",
            width=80,
            height=26,
            style=STYLE_TOOLBAR_TOGGLE_ACTIVE if self._layers.show_walkbox else STYLE_TOOLBAR_BUTTON,
        )
        self._walkbox_btn.set_handler("on_click", lambda _e: self._toggle_layer(layer_name="walkbox"))
        bar.add(self._walkbox_btn)

        self._hotspots_btn = arcade.gui.UIFlatButton(
            text="Hotspots [2]",
            width=85,
            height=26,
            style=STYLE_TOOLBAR_TOGGLE_ACTIVE if self._layers.show_hotspots else STYLE_TOOLBAR_BUTTON,
        )
        self._hotspots_btn.set_handler("on_click", lambda _e: self._toggle_layer(layer_name="hotspots"))
        bar.add(self._hotspots_btn)

        self._grid_btn = arcade.gui.UIFlatButton(
            text="Grid [G]",
            width=70,
            height=26,
            style=STYLE_TOOLBAR_TOGGLE_ACTIVE if self._layers.show_grid else STYLE_TOOLBAR_BUTTON,
        )
        self._grid_btn.set_handler("on_click", lambda _e: self._toggle_layer(layer_name="grid"))
        bar.add(self._grid_btn)

        self._scenery_btn = arcade.gui.UIFlatButton(
            text="Scenery [3]",
            width=80,
            height=26,
            style=STYLE_TOOLBAR_TOGGLE_ACTIVE if self._layers.show_background else STYLE_TOOLBAR_BUTTON,
        )
        self._scenery_btn.set_handler("on_click", lambda _e: self._toggle_layer(layer_name="scenery"))
        bar.add(self._scenery_btn)

        return bar

    def _create_divider(self) -> arcade.gui.UIWidget:
        """Create a vertical divider between button groups."""
        return arcade.gui.UILabel(
            text="|",
            font_size=12,
            text_color=Color(70, 80, 100, 255),
            width=10,
            height=26,
        )

    def _toggle_layer(self, *, layer_name: str) -> None:
        """Toggle layer visibility and update button styles."""
        handlers = {
            "walkbox": lambda: self._apply_toggle(
                layer_name="walkbox", new_val=not self._layers.show_walkbox, btn=self._walkbox_btn
            ),
            "hotspots": lambda: self._apply_toggle(
                layer_name="hotspots", new_val=not self._layers.show_hotspots, btn=self._hotspots_btn
            ),
            "grid": lambda: self._apply_toggle(
                layer_name="grid", new_val=not self._layers.show_grid, btn=self._grid_btn
            ),
            "scenery": self._toggle_scenery,
        }
        handler = handlers.get(layer_name)
        if handler:
            handler()

    def _apply_toggle(self, *, layer_name: str, new_val: bool, btn: arcade.gui.UIFlatButton | None) -> None:
        if layer_name == "walkbox":
            self._layers.show_walkbox = new_val
        elif layer_name == "hotspots":
            self._layers.show_hotspots = new_val
        elif layer_name == "grid":
            self._layers.show_grid = new_val

        if btn is not None:
            btn.style = STYLE_TOOLBAR_TOGGLE_ACTIVE if new_val else STYLE_TOOLBAR_BUTTON
        if self._on_layer_toggle_changed is not None:
            self._on_layer_toggle_changed(layer_name, new_val)

    def _toggle_scenery(self) -> None:
        new_val = not self._layers.show_background
        self._layers.show_background = new_val
        self._layers.show_foreground = new_val
        if self._scenery_btn is not None:
            self._scenery_btn.style = STYLE_TOOLBAR_TOGGLE_ACTIVE if new_val else STYLE_TOOLBAR_BUTTON
        if self._on_layer_toggle_changed is not None:
            self._on_layer_toggle_changed("scenery", new_val)

    def refresh_layer_toggles(self) -> None:
        """Refresh toggle button styles based on external LayerVisibility changes."""
        if self._walkbox_btn is not None:
            self._walkbox_btn.style = STYLE_TOOLBAR_TOGGLE_ACTIVE if self._layers.show_walkbox else STYLE_TOOLBAR_BUTTON
        if self._hotspots_btn is not None:
            self._hotspots_btn.style = (
                STYLE_TOOLBAR_TOGGLE_ACTIVE if self._layers.show_hotspots else STYLE_TOOLBAR_BUTTON
            )
        if self._grid_btn is not None:
            self._grid_btn.style = STYLE_TOOLBAR_TOGGLE_ACTIVE if self._layers.show_grid else STYLE_TOOLBAR_BUTTON
        if self._scenery_btn is not None:
            self._scenery_btn.style = (
                STYLE_TOOLBAR_TOGGLE_ACTIVE if self._layers.show_background else STYLE_TOOLBAR_BUTTON
            )
