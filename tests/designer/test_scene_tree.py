"""Unit tests for SceneTreeModel and SceneTreeView."""

from PySide6.QtCore import Qt

from pacdesigner.hierarchy.scene_tree_model import SceneTreeModel
from pacdesigner.hierarchy.scene_tree_view import SceneTreeView
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.geometry import Point


def test_scene_tree_model_structure(qapp: object) -> None:
    """Verify hierarchy model exposes scene components."""
    ctx = DocumentContext()
    ctx.scene.hotspots.append(
        HotspotModel(
            id="hs_bench",
            name="Wooden Bench",
            walk_to=Point(x=100, y=100),
            actions={},
        )
    )
    model = SceneTreeModel(context=ctx)

    # Root has 1 child: Scene
    root_idx = model.index(0, 0)
    assert model.data(root_idx, Qt.ItemDataRole.DisplayRole) == f"Scene [{ctx.scene.id}]"

    # Scene has 3 children: Scenery, Navigation, Hotspots
    assert model.rowCount(root_idx) == 3

    # Find hotspot index
    hs_idx = model.find_index_by_id(item_id="hs_bench")
    assert hs_idx.isValid()
    assert model.data(hs_idx, Qt.ItemDataRole.UserRole) == "hs_bench"


def test_scene_tree_view_sync(qapp: object) -> None:
    """Verify SceneTreeView syncs with context selection."""
    ctx = DocumentContext()
    view = SceneTreeView(context=ctx)

    ctx.set_selection(item_id="walkbox")
    assert view.currentIndex().isValid()

    ctx.set_selection(item_id=None)
    assert not view.currentIndex().isValid()
