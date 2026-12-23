"""Unit reproduction tests isolating SceneTreeModel node label corruption."""

from PySide6.QtCore import Qt

from pacdesigner.hierarchy.scene_tree_model import SceneTreeModel
from pacdesigner.hierarchy.tree_node import TreeNode
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon
from pacframework.core.scene.models import PlayerSceneModel, SceneModel, SceneryModel, WalkboxModel


def test_reproduce_hotspot_tree_node_title_does_not_mutate_format():
    """Tree node titles for hotspots must strictly remain hs.id and not append postfixes."""
    scene = SceneModel(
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
                polygon=PixelPolygon(vertices=[PixelPoint(x=10, y=10), PixelPoint(x=50, y=10)]),
                actions={"look_at": "look"},
            )
        ],
    )
    context = DocumentContext(scene=scene)
    model = SceneTreeModel(context=context)

    # Initial title
    idx = model.find_index_by_id(item_id="hotspot:door")
    assert idx.isValid(), "Index for hotspot:door not found!"
    node: TreeNode = idx.internalPointer()  # type: ignore[reportAssignmentType]
    assert isinstance(node, TreeNode)
    initial_title = model.data(idx, Qt.ItemDataRole.DisplayRole)
    assert initial_title == "door", f"Expected initial title 'door', got '{initial_title}'"

    # Simulate an update (e.g. after moving a vertex or editing)
    context.hotspot_changed.emit("door")

    # Title must remain strictly "door"
    updated_title = model.data(idx, Qt.ItemDataRole.DisplayRole)
    assert updated_title == "door", f"Expected title to remain 'door', but got '{updated_title}'"
