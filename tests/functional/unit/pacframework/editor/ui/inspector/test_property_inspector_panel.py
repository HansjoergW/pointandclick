"""Functional unit tests for PropertyInspectorPanel."""

import arcade

from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.scene.models import EntranceModel, PlayerSceneModel, SceneModel, SceneryModel
from pacframework.editor.state.editor_context import EditorContext, ElementType
from pacframework.editor.ui.inspector.property_inspector_panel import PropertyInspectorPanel
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


def create_test_context() -> EditorContext:
    """Create EditorContext initialized with a test scene."""
    scene = SceneModel(
        id="test_scene",
        scenery=SceneryModel(
            background_image="bg.png",
            drawings=[
                StaticImageDrawingModel(id="lantern", image="lantern.png", ground_offset=5),
                AnimatedSpriteDrawingModel(
                    id="bat",
                    image="bat.png",
                    movement={"type": "stationary", "position": [10, 20], "animation": "idle"},
                    ground_offset=20,
                    scale=1.5,
                    speed=2.0,
                ),
            ],
        ),
        player=PlayerSceneModel(
            start_point=Point(x=100, y=100),
            walkbox=Polygon(vertices=[Point(x=10, y=10), Point(x=200, y=10), Point(x=200, y=100), Point(x=10, y=100)]),
            entrances={"front_door": EntranceModel(position=Point(x=30, y=30), direction="up")},
        ),
        hotspots=[
            HotspotModel(
                id="chest",
                polygon=Polygon(vertices=[Point(x=50, y=50), Point(x=80, y=50), Point(x=80, y=80), Point(x=50, y=80)]),
                walk_to=Point(x=65, y=45),
                actions={"look": "say:An antique chest", "use": "say:It is locked"},
            )
        ],
    )
    return EditorContext(scene=scene)


def test_property_inspector_empty_and_collapse(headless_arcade_window: arcade.Window) -> None:
    """Verify inspector starts in empty state and toggles collapse."""
    context = create_test_context()
    panel = PropertyInspectorPanel(context=context, width=280)

    assert panel.widget is not None
    assert panel.is_collapsed is False

    panel.toggle_panel_collapse()
    assert panel.is_collapsed is True

    panel.toggle_panel_collapse()
    assert panel.is_collapsed is False


def test_property_inspector_render_hotspot(headless_arcade_window: arcade.Window) -> None:
    """Verify inspector renders cards for a selected hotspot."""
    context = create_test_context()
    panel = PropertyInspectorPanel(context=context, width=280)

    context.select(element_type=ElementType.HOTSPOT, element_id="chest")
    panel.update_selection()
    assert len(panel._cards_box.children) == 4

    # Hotspot vertex selection
    context.select(element_type=ElementType.HOTSPOT_VERTEX, element_id="chest", sub_index=0)
    panel.update_selection()
    assert len(panel._cards_box.children) == 4


def test_property_inspector_render_walkbox(headless_arcade_window: arcade.Window) -> None:
    """Verify inspector renders cards for walkbox vertex selection."""
    context = create_test_context()
    panel = PropertyInspectorPanel(context=context, width=280)

    context.select(element_type=ElementType.WALKBOX_VERTEX, sub_index=1)
    panel.update_selection()

    assert len(panel._cards_box.children) == 2


def test_property_inspector_render_entrance(headless_arcade_window: arcade.Window) -> None:
    """Verify inspector renders cards for start point and named entrances."""
    context = create_test_context()
    panel = PropertyInspectorPanel(context=context, width=280)

    # Start Point
    context.select(element_type=ElementType.ENTRANCE, element_id="start_point")
    panel.update_selection()
    assert len(panel._cards_box.children) == 1

    # Named entrance
    context.select(element_type=ElementType.ENTRANCE, element_id="front_door")
    panel.update_selection()
    assert len(panel._cards_box.children) == 1

    # Unknown entrance
    context.select(element_type=ElementType.ENTRANCE, element_id="missing_door")
    panel.update_selection()
    assert len(panel._cards_box.children) == 1


def test_property_inspector_render_drawing(headless_arcade_window: arcade.Window) -> None:
    """Verify inspector renders cards for static and animated scenery drawings."""
    context = create_test_context()
    panel = PropertyInspectorPanel(context=context, width=280)

    # Static drawing
    context.select(element_type=ElementType.DRAWING, element_id="lantern")
    panel.update_selection()
    assert len(panel._cards_box.children) == 1

    # Animated drawing
    context.select(element_type=ElementType.DRAWING, element_id="bat")
    panel.update_selection()
    assert len(panel._cards_box.children) == 1

    # Unknown drawing
    context.select(element_type=ElementType.DRAWING, element_id="missing_item")
    panel.update_selection()
    assert len(panel._cards_box.children) == 1

    # Deselect / None
    context.clear_selection()
    panel.update_selection()
    assert len(panel._cards_box.children) == 1
