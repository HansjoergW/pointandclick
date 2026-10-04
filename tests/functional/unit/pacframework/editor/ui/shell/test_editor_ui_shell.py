"""Functional unit tests for EditorUIShell and layout bounding."""

import arcade

from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.scene.models import PlayerSceneModel, SceneModel, SceneryModel
from pacframework.editor.canvas.overlays.layer_filters import LayerVisibility
from pacframework.editor.state.editor_context import EditorContext, ElementType
from pacframework.editor.ui.shell.editor_ui_shell import EditorUIShell
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


def create_test_context() -> EditorContext:
    """Create EditorContext for testing EditorUIShell."""
    scene = SceneModel(
        id="shell_test_scene",
        scenery=SceneryModel(
            background_image="bg.png",
            drawings=[StaticImageDrawingModel(id="barrel", image="barrel.png")],
        ),
        player=PlayerSceneModel(
            start_point=Point(x=50, y=50),
            walkbox=Polygon(vertices=[Point(x=0, y=0), Point(x=100, y=0), Point(x=100, y=50), Point(x=0, y=50)]),
        ),
        hotspots=[
            HotspotModel(
                id="sign",
                polygon=Polygon(vertices=[Point(x=10, y=10), Point(x=30, y=10), Point(x=30, y=30), Point(x=10, y=30)]),
                actions={"look": "say:Sign"},
            )
        ],
    )
    return EditorContext(scene=scene)


def test_ui_shell_construction_and_bounds(headless_arcade_window: arcade.Window) -> None:
    """Verify EditorUIShell calculates viewport bounds and detects UI coordinates."""
    context = create_test_context()
    layers = LayerVisibility()

    shell = EditorUIShell(
        context=context,
        layers=layers,
        window=headless_arcade_window,
        on_save=lambda: None,
        on_undo=lambda: None,
        on_redo=lambda: None,
        on_debug=lambda: None,
        on_open_scene=lambda: None,
        tree_width=260,
        inspector_width=280,
        top_bar_height=36,
        status_bar_height=24,
    )

    # Both panels open
    bounds = shell.get_viewport_bounds(screen_width=1280.0, screen_height=720.0)
    assert bounds.left == 260.0
    assert bounds.bottom == 24.0
    assert bounds.width == 1280.0 - (260.0 + 280.0)
    assert bounds.height == 720.0 - (36.0 + 24.0)

    # Point detection
    assert shell.is_point_in_ui(x=100.0, y=300.0, screen_width=1280.0, screen_height=720.0) is True
    assert shell.is_point_in_ui(x=1200.0, y=300.0, screen_width=1280.0, screen_height=720.0) is True
    assert shell.is_point_in_ui(x=500.0, y=710.0, screen_width=1280.0, screen_height=720.0) is True
    assert shell.is_point_in_ui(x=500.0, y=10.0, screen_width=1280.0, screen_height=720.0) is True
    assert shell.is_point_in_ui(x=500.0, y=300.0, screen_width=1280.0, screen_height=720.0) is False


def test_ui_shell_collapse_bounds(headless_arcade_window: arcade.Window) -> None:
    """Verify viewport bounds expand when docks are collapsed."""
    context = create_test_context()
    layers = LayerVisibility()

    shell = EditorUIShell(
        context=context,
        layers=layers,
        window=headless_arcade_window,
        on_save=lambda: None,
        on_undo=lambda: None,
        on_redo=lambda: None,
        on_debug=lambda: None,
        on_open_scene=lambda: None,
        tree_width=260,
        inspector_width=280,
    )

    # Collapse left tree
    shell.tree_widget.toggle_panel_collapse()
    bounds = shell.get_viewport_bounds(screen_width=1280.0, screen_height=720.0)
    assert bounds.left == 0.0
    assert bounds.width == 1280.0 - 280.0

    # Collapse right inspector too
    shell.inspector_panel.toggle_panel_collapse()
    bounds_full = shell.get_viewport_bounds(screen_width=1280.0, screen_height=720.0)
    assert bounds_full.left == 0.0
    assert bounds_full.width == 1280.0


def test_ui_shell_sync_selection(headless_arcade_window: arcade.Window) -> None:
    """Verify sync_selection_from_context updates tree and inspector."""
    context = create_test_context()
    layers = LayerVisibility()

    shell = EditorUIShell(
        context=context,
        layers=layers,
        window=headless_arcade_window,
        on_save=lambda: None,
        on_undo=lambda: None,
        on_redo=lambda: None,
        on_debug=lambda: None,
        on_open_scene=lambda: None,
    )

    context.select(element_type=ElementType.HOTSPOT, element_id="sign")
    shell.sync_selection_from_context()

    assert shell.tree_widget.selected_node_id == "hotspot_sign"
    assert len(shell.inspector_panel._cards_box.children) == 4
