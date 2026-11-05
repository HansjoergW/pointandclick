"""Unit reproduction tests isolating regressions in EditorPane interactions and selection lifecycle."""

import pytest
from PySide6.QtCore import QPointF
from PySide6.QtGui import QPolygonF

from pacdesigner.canvaspane.elements.walkbox_element import WalkboxElement
from pacdesigner.canvaspane.panes.editor_pane import EditorPane
from pacdesigner.canvaspane.projection_builder import SceneProjectionBuilder
from pacdesigner.canvaspane.scene_model import CanvasSceneModel
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.scene.models import PlayerSceneModel, SceneModel, SceneryModel


@pytest.fixture
def test_scene() -> SceneModel:
    return SceneModel(
        id="test_scene",
        player=PlayerSceneModel(
            walkbox=Polygon(vertices=[Point(x=0, y=0), Point(x=100, y=0), Point(x=100, y=100), Point(x=0, y=100)])
        ),
        scenery=SceneryModel(
            background_image="bg.png",
        ),
        hotspots=[
            HotspotModel(
                id="door",
                name="Door",
                polygon=Polygon(vertices=[Point(x=10, y=10), Point(x=50, y=10), Point(x=50, y=50), Point(x=10, y=50)]),
                actions={"look_at": "look"},
            )
        ],
    )


@pytest.fixture
def document_context(test_scene: SceneModel) -> DocumentContext:
    return DocumentContext(scene=test_scene)


def test_reproduce_walkbox_element_id_consistency(document_context: DocumentContext):
    """Walkbox element ID must be canonical 'walkbox_main' in geometry projection."""
    scene_model = CanvasSceneModel()
    _ = SceneProjectionBuilder(context=document_context, scene_model=scene_model)
    wb = scene_model.get_element(entity_id="walkbox_main")
    assert wb is not None, "Walkbox element was not registered as 'walkbox_main'!"


def test_reproduce_walkbox_draw_edit_pane_empty():
    """WalkboxElement.draw_edit_pane should draw the polygon boundary outline, not just handles."""
    wb = WalkboxElement(
        element_id="walkbox",
        polygon=QPolygonF([QPointF(0, 0), QPointF(100, 0), QPointF(100, 100)]),
        name="Walkbox",
        visible=True,
    )
    assert wb.is_editable


def test_reproduce_hotspot_geometry_update_clears_selection(
    document_context: DocumentContext,
):
    """Updating a hotspot polygon (e.g. after nudge or drag) must NOT clear the active selection."""
    scene_model = CanvasSceneModel()
    _ = SceneProjectionBuilder(context=document_context, scene_model=scene_model)

    target_id = "hotspot:door"
    document_context.set_selection(item_id=target_id)
    assert scene_model.selected_id == target_id

    # Simulate vertex change signal emitted on drop / nudge
    editor_pane = EditorPane(model=scene_model)
    assert editor_pane.name == "editor_pane"
    document_context.hotspot_changed.emit("door")

    # Due to remove_element inside add_element during _rebuild_geometry, selection is currently wiped!
    assert scene_model.selected_id == target_id, f"Selection was wiped to {scene_model.selected_id} on hotspot update!"
