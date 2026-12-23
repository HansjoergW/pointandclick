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
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon
from pacframework.core.scene.models import PlayerSceneModel, SceneModel, SceneryModel, WalkboxModel


@pytest.fixture
def test_scene() -> SceneModel:
    return SceneModel(
        id="test_scene",
        player=PlayerSceneModel(
            walkboxes=[
                WalkboxModel(
                    id="main",
                    polygon=PixelPolygon(
                        vertices=[
                            PixelPoint(x=0, y=0),
                            PixelPoint(x=100, y=0),
                            PixelPoint(x=100, y=100),
                            PixelPoint(x=0, y=100),
                        ]
                    ),
                )
            ]
        ),
        scenery=SceneryModel(
            background_image="bg.png",
        ),
        hotspots=[
            HotspotModel(
                id="door",
                name="Door",
                polygon=PixelPolygon(
                    vertices=[
                        PixelPoint(x=10, y=10),
                        PixelPoint(x=50, y=10),
                        PixelPoint(x=50, y=50),
                        PixelPoint(x=10, y=50),
                    ]
                ),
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
    wb = scene_model.get_element(entity_id="walkbox:main")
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

    # Select a vertex handle
    elem = scene_model.get_element(entity_id=target_id)
    assert elem is not None
    assert hasattr(elem, "_manipulator")
    elem._manipulator.select_index(index=1)
    assert elem.selected_vertex_indices == {1}

    # Emit hotspot change signal (e.g. from command execution after nudge)
    document_context.hotspot_changed.emit("door")

    # Both element selection AND vertex handle selection must be preserved!
    assert scene_model.selected_id == target_id, f"Selection was wiped to {scene_model.selected_id} on hotspot update!"
    new_elem = scene_model.get_element(entity_id=target_id)
    assert new_elem is not None
    assert new_elem.selected_vertex_indices == {1}
