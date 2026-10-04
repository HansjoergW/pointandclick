"""Property Inspector Panel rendering structured read-only cards for the active selection."""

from collections.abc import Callable

import arcade.gui

from pacframework.editor.state.editor_context import EditorContext, ElementType, SelectionTarget
from pacframework.editor.ui.toolbar.toolbar_styles import (
    COLOR_CARD_BG,
    COLOR_PANEL_BG,
    COLOR_PANEL_BORDER,
    COLOR_TEXT_ACCENT,
    COLOR_TEXT_MUTED,
    COLOR_TEXT_PRIMARY,
    STYLE_TOOLBAR_BUTTON,
)
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


class PropertyInspectorPanel:
    """Collapsible right-docked Property Inspector panel displaying read-only selection cards."""

    def __init__(
        self,
        *,
        context: EditorContext,
        on_toggle_collapse: Callable[[], None] | None = None,
        width: int = 280,
    ) -> None:
        """Initialize PropertyInspectorPanel.

        Args:
            context: EditorContext containing the active SceneModel and selection.
            on_toggle_collapse: Optional callback when collapse button is clicked.
            width: Fixed panel width in pixels.
        """
        self._context = context
        self._on_toggle_collapse = on_toggle_collapse
        self._width = width
        self._is_collapsed = False

        self._container = arcade.gui.UIBoxLayout(vertical=True, space_between=6, width=self._width)
        self._cards_box = arcade.gui.UIBoxLayout(vertical=True, space_between=8, width=self._width - 16)
        self._collapse_btn: arcade.gui.UIFlatButton | None = None

        self._build_panel()

    @property
    def widget(self) -> arcade.gui.UIWidget:
        """Return root UIWidget for the inspector dock."""
        return self._container

    @property
    def is_collapsed(self) -> bool:
        """Return whether inspector panel is collapsed."""
        return self._is_collapsed

    def toggle_panel_collapse(self) -> None:
        """Toggle inspector collapse state."""
        self._is_collapsed = not self._is_collapsed
        if self._is_collapsed:
            self._container.visible = False
            if self._collapse_btn is not None:
                self._collapse_btn.text = "◀"
        else:
            self._container.visible = True
            if self._collapse_btn is not None:
                self._collapse_btn.text = "▶"
        if self._on_toggle_collapse is not None:
            self._on_toggle_collapse()

    def update_selection(self) -> None:
        """Re-render inspector cards based on active context.selection."""
        self._cards_box.clear()
        selection = self._context.selection

        if selection.element_type == ElementType.NONE:
            self._render_empty_state()
        elif selection.element_type in (ElementType.HOTSPOT, ElementType.HOTSPOT_VERTEX):
            self._render_hotspot_cards(selection=selection)
        elif selection.element_type == ElementType.WALKBOX_VERTEX:
            self._render_walkbox_cards(selection=selection)
        elif selection.element_type == ElementType.ENTRANCE:
            self._render_entrance_cards(selection=selection)
        elif selection.element_type == ElementType.DRAWING:
            self._render_drawing_cards(selection=selection)
        else:
            self._render_empty_state()

    def _build_panel(self) -> None:
        """Construct panel chrome and header."""
        self._container.clear()
        (
            self._container.with_background(color=COLOR_PANEL_BG)
            .with_border(width=1, color=COLOR_PANEL_BORDER)
            .with_padding(left=8, right=8, top=6, bottom=6)
        )

        header_bar = arcade.gui.UIBoxLayout(vertical=False, space_between=6, width=self._width - 16, height=28)

        self._collapse_btn = arcade.gui.UIFlatButton(
            text="▶",
            width=28,
            height=24,
            style=STYLE_TOOLBAR_BUTTON,
        )
        self._collapse_btn.set_handler("on_click", lambda _e: self.toggle_panel_collapse())
        header_bar.add(self._collapse_btn)

        title_label = arcade.gui.UILabel(
            text="🛠️ INSPECTOR",
            font_size=11,
            bold=True,
            text_color=COLOR_TEXT_PRIMARY,
            width=self._width - 56,
            height=26,
        )
        header_bar.add(title_label)

        self._container.add(header_bar)
        self._container.add(self._cards_box)
        self.update_selection()

    def _create_card(self, *, title: str, lines: list[str]) -> arcade.gui.UIWidget:
        """Create a styled visual card containing titled key-value lines."""
        card = (
            arcade.gui.UIBoxLayout(vertical=True, space_between=3, width=self._width - 16)
            .with_background(color=COLOR_CARD_BG)
            .with_border(width=1, color=COLOR_PANEL_BORDER)
            .with_padding(left=8, right=8, top=6, bottom=6)
        )

        card_title = arcade.gui.UILabel(
            text=title,
            font_size=10,
            bold=True,
            text_color=COLOR_TEXT_ACCENT,
            width=self._width - 32,
        )
        card.add(card_title)

        for line in lines:
            line_label = arcade.gui.UILabel(
                text=line,
                font_size=9,
                text_color=COLOR_TEXT_PRIMARY,
                width=self._width - 32,
            )
            card.add(line_label)

        return card

    def _render_empty_state(self) -> None:
        """Render placeholder when nothing is selected."""
        card = (
            arcade.gui.UIBoxLayout(vertical=True, space_between=6, width=self._width - 16)
            .with_background(color=COLOR_CARD_BG)
            .with_border(width=1, color=COLOR_PANEL_BORDER)
            .with_padding(all=12)
        )
        icon_label = arcade.gui.UILabel(
            text="🔍 No Component Selected",
            font_size=10,
            bold=True,
            text_color=COLOR_TEXT_MUTED,
            width=self._width - 40,
        )
        desc_label = arcade.gui.UILabel(
            text="Click an object in the Scene Tree\nor click directly on the canvas\nto inspect its properties.",
            font_size=9,
            text_color=COLOR_TEXT_MUTED,
            width=self._width - 40,
        )
        card.add(icon_label)
        card.add(desc_label)
        self._cards_box.add(card)

    def _render_hotspot_cards(self, *, selection: SelectionTarget) -> None:
        """Render property cards for a selected hotspot."""
        if not selection.element_id:
            self._render_empty_state()
            return
        hotspot = self._context.get_hotspot_by_id(hotspot_id=selection.element_id)
        if hotspot is None:
            self._render_empty_state()
            return

        # Card 1: Identification
        lines_id = [
            f"ID: {hotspot.id}",
            "Type: Hotspot",
            f"Enabled: {hotspot.enabled}",
        ]
        if hotspot.name:
            lines_id.append(f"Name: {hotspot.name}")
        if hotspot.name_key:
            lines_id.append(f"Name Key: {hotspot.name_key}")
        self._cards_box.add(self._create_card(title="IDENTIFICATION", lines=lines_id))

        # Card 2: Navigation Target
        walk_to_str = f"[{int(hotspot.walk_to.x)}, {int(hotspot.walk_to.y)}]" if hotspot.walk_to is not None else "None"
        lines_nav = [f"Walk-To: {walk_to_str}"]
        self._cards_box.add(self._create_card(title="NAVIGATION", lines=lines_nav))

        # Card 3: Polygon Boundary
        vertex_count = len(hotspot.polygon.vertices) if hotspot.polygon is not None else 0
        lines_poly = [f"Vertices: {vertex_count} points"]
        if hotspot.polygon is not None:
            for idx, pt in enumerate(hotspot.polygon.vertices[:6]):
                lines_poly.append(f" #{idx}: [{int(pt.x)}, {int(pt.y)}]")
            if len(hotspot.polygon.vertices) > 6:
                lines_poly.append(f" ... and {len(hotspot.polygon.vertices) - 6} more")
        self._cards_box.add(self._create_card(title="BOUNDARY POLYGON", lines=lines_poly))

        # Card 4: Action Handlers
        lines_act = [f"Actions ({len(hotspot.actions)}):"]
        for verb, act_str in hotspot.actions.items():
            lines_act.append(f" • {verb}: {act_str}")
        self._cards_box.add(self._create_card(title="ACTIONS", lines=lines_act))

    def _render_walkbox_cards(self, *, selection: SelectionTarget) -> None:
        """Render property cards for the Walkbox."""
        walkbox = self._context.scene.player.walkbox
        if walkbox is None:
            self._render_empty_state()
            return

        lines_info = [
            "Type: Walkbox Navigation Polygon",
            f"Total Points: {len(walkbox.vertices)}",
        ]
        if selection.sub_index is not None:
            lines_info.append(f"Selected Vertex: #{selection.sub_index}")
        self._cards_box.add(self._create_card(title="WALKBOX NAVIGATION", lines=lines_info))

        lines_vertices = []
        for idx, pt in enumerate(walkbox.vertices[:10]):
            mark = " ➔" if idx == selection.sub_index else "  "
            lines_vertices.append(f"{mark} #{idx}: [{int(pt.x)}, {int(pt.y)}]")
        if len(walkbox.vertices) > 10:
            lines_vertices.append(f" ... and {len(walkbox.vertices) - 10} more")
        self._cards_box.add(self._create_card(title="POLYGON VERTICES", lines=lines_vertices))

    def _render_entrance_cards(self, *, selection: SelectionTarget) -> None:
        """Render property cards for an Entrance or Start Point."""
        if selection.element_id == "start_point":
            start_pt = self._context.scene.player.start_point
            pos_str = f"[{int(start_pt.x)}, {int(start_pt.y)}]" if start_pt is not None else "None"
            lines = [
                "Type: Player Spawn Position",
                f"Coordinates: {pos_str}",
                f"Action: {self._context.scene.player.initial_action}",
            ]
            self._cards_box.add(self._create_card(title="START POINT", lines=lines))
        else:
            entrances = self._context.scene.player.entrances or {}
            ent = entrances.get(selection.element_id or "")
            if ent is not None:
                lines = [
                    f"Entrance ID: {selection.element_id}",
                    f"Position: [{int(ent.position.x)}, {int(ent.position.y)}]",
                ]
                if ent.direction is not None:
                    lines.append(f"Direction: {ent.direction}")
                self._cards_box.add(self._create_card(title="SCENE ENTRANCE", lines=lines))
            else:
                self._render_empty_state()

    def _render_drawing_cards(self, *, selection: SelectionTarget) -> None:
        """Render property cards for Scenery drawings."""
        drawings = self._context.scene.scenery.drawings
        target_drawing = None
        for d in drawings:
            if d.id and d.id == selection.element_id:
                target_drawing = d
                break

        if target_drawing is None:
            self._render_empty_state()
            return

        draw_id = target_drawing.id if target_drawing.id is not None else "scenery_obj"
        lines = [
            f"ID: {draw_id}",
            f"Ground Offset: {target_drawing.ground_offset}",
            f"Blocks Movement: {target_drawing.blocks_movement}",
        ]
        if isinstance(target_drawing, AnimatedSpriteDrawingModel):
            lines.insert(1, "Type: animated_sprite")
            lines.append(f"Image: {target_drawing.image}")
            lines.append(f"Scale: {target_drawing.scale}")
            lines.append(f"Speed: {target_drawing.speed}")
        elif isinstance(target_drawing, StaticImageDrawingModel):
            lines.insert(1, "Type: static_img_object")
            lines.append(f"Image: {target_drawing.image}")
        else:
            lines.insert(1, "Type: custom_drawing")

        self._cards_box.add(self._create_card(title="SCENERY OBJECT", lines=lines))
