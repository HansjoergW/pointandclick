"""Unit tests for SceneTreeModel and SceneTreeView."""

import pytest
from PySide6.QtCore import Qt

from pacdesigner.hierarchy.scene_tree_model import SceneTreeModel
from pacdesigner.hierarchy.scene_tree_view import SceneTreeView
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.geometry import Point


@pytest.mark.feature("F-DSN-HIERARCHY-001", hash="af015")
@pytest.mark.constraint("F-DSN-HIERARCHY-001-C-001", hash="34b04")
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
    hs_idx = model.find_index_by_id(item_id="hotspot:hs_bench")
    assert hs_idx.isValid()
    assert model.data(hs_idx, Qt.ItemDataRole.UserRole) == "hotspot:hs_bench"


@pytest.mark.constraint("F-DSN-HIERARCHY-001-C-003", hash="3f66d")
def test_scene_tree_view_sync(qapp: object) -> None:
    """Verify SceneTreeView syncs with context selection."""
    ctx = DocumentContext()
    view = SceneTreeView(context=ctx)

    ctx.set_selection(item_id="walkbox")
    assert view.currentIndex().isValid()

    ctx.set_selection(item_id=None)
    assert not view.currentIndex().isValid()


@pytest.mark.feature("F-DSN-HIERARCHY-003", hash="9c9e3")
@pytest.mark.constraint("F-DSN-HIERARCHY-003-C-001", hash="e2bba")
def test_scene_tree_model_layer_visibility(qapp: object) -> None:
    """Verify checkable flags, CheckStateRole querying and updating DocumentContext."""
    ctx = DocumentContext()
    model = SceneTreeModel(context=ctx)

    # Check background layer index
    bg_idx = model.find_index_by_id(item_id="background")
    assert bg_idx.isValid()
    flags = model.flags(bg_idx)
    assert bool(flags & Qt.ItemFlag.ItemIsUserCheckable) is True
    assert model.data(bg_idx, Qt.ItemDataRole.CheckStateRole) == Qt.CheckState.Checked

    # Uncheck background via setData
    model.setData(bg_idx, Qt.CheckState.Unchecked, Qt.ItemDataRole.CheckStateRole)
    assert ctx.get_layer_visible(layer="background") is False
    assert model.data(bg_idx, Qt.ItemDataRole.CheckStateRole) == Qt.CheckState.Unchecked

    # Re-check background
    model.setData(bg_idx, Qt.CheckState.Checked, Qt.ItemDataRole.CheckStateRole)
    assert ctx.get_layer_visible(layer="background") is True
    assert model.data(bg_idx, Qt.ItemDataRole.CheckStateRole) == Qt.CheckState.Checked


@pytest.mark.feature("F-DSN-HIERARCHY-002", hash="46129")
@pytest.mark.constraint("F-DSN-HIERARCHY-002-C-001", hash="bf813")
def test_scene_tree_model_granular_hotspot_update(qapp: object) -> None:
    """Verify modifying a hotspot emits dataChanged without resetting model."""
    ctx = DocumentContext()
    ctx.scene.hotspots.append(
        HotspotModel(
            id="hs_door",
            name="Old Door",
            walk_to=Point(x=10, y=10),
            actions={},
        )
    )
    model = SceneTreeModel(context=ctx)

    reset_count = 0
    model.modelReset.connect(lambda: nonlocal_inc())

    def nonlocal_inc() -> None:
        nonlocal reset_count
        reset_count += 1

    hs_idx = model.find_index_by_id(item_id="hs_door")
    assert hs_idx.isValid()
    assert model.data(hs_idx, Qt.ItemDataRole.DisplayRole) == "hs_door: Old Door"

    # Granular update
    ctx.update_hotspot_properties(hotspot_id="hs_door", name="Golden Gate")
    assert reset_count == 0, "Granular hotspot change must not trigger full modelReset!"
    assert model.data(hs_idx, Qt.ItemDataRole.DisplayRole) == "hs_door: Golden Gate"


def test_scene_tree_model_drawings(qapp: object) -> None:
    """Verify drawings are listed under scenery and update fine-grained."""
    from pacframework.rendering.drawables.static_image import StaticImageDrawingModel

    ctx = DocumentContext()
    ctx.scene.scenery.drawings.append(
        StaticImageDrawingModel(
            id="lantern_1",
            image="objects/lantern.png",
        )
    )
    model = SceneTreeModel(context=ctx)

    drawing_idx = model.find_index_by_id(item_id="lantern_1")
    assert drawing_idx.isValid()
    assert model.data(drawing_idx, Qt.ItemDataRole.DisplayRole) == "Drawing: lantern_1"
    assert model.data(drawing_idx, Qt.ItemDataRole.UserRole) == "lantern_1"


@pytest.mark.feature("F-DSN-HIERARCHY-003", hash="9c9e3")
@pytest.mark.constraint("F-DSN-HIERARCHY-003-C-001", hash="e2bba")
@pytest.mark.constraint("F-DSN-HIERARCHY-003-C-002", hash="e96d2")
@pytest.mark.constraint("F-DSN-HIERARCHY-003-C-003", hash="5412f")
@pytest.mark.constraint("F-DSN-HIERARCHY-003-C-005", hash="675d7")
def test_scene_tree_model_entity_checkboxes_and_dimmed_styling(qapp: object) -> None:
    """Verify individual scene entities have independent checkboxes and dimmed styling when unchecked."""
    from pacframework.rendering.drawables.static_image import StaticImageDrawingModel

    ctx = DocumentContext()
    ctx.scene.scenery.drawings.append(
        StaticImageDrawingModel(
            id="lantern_1",
            image="objects/lantern.png",
        )
    )
    ctx.scene.hotspots.append(
        HotspotModel(
            id="hs_safe",
            name="Iron Safe",
            walk_to=Point(x=30, y=30),
            actions={},
        )
    )
    model = SceneTreeModel(context=ctx)

    # 1. Foreground layer defaults to unchecked
    fg_idx = model.find_index_by_id(item_id="foreground")
    assert fg_idx.isValid()
    assert model.data(fg_idx, Qt.ItemDataRole.CheckStateRole) == Qt.CheckState.Unchecked
    # Foreground is dimmed when unchecked
    assert model.data(fg_idx, Qt.ItemDataRole.ForegroundRole) is not None

    # 2. Individual drawing checkbox
    d_idx = model.find_index_by_id(item_id="lantern_1")
    assert d_idx.isValid()
    assert bool(model.flags(d_idx) & Qt.ItemFlag.ItemIsUserCheckable) is True
    assert model.data(d_idx, Qt.ItemDataRole.CheckStateRole) == Qt.CheckState.Checked
    assert model.data(d_idx, Qt.ItemDataRole.ForegroundRole) is None

    # Toggle individual drawing off
    model.setData(d_idx, Qt.CheckState.Unchecked, Qt.ItemDataRole.CheckStateRole)
    assert ctx.get_entity_visible(entity_id="lantern_1") is False
    assert model.data(d_idx, Qt.ItemDataRole.CheckStateRole) == Qt.CheckState.Unchecked
    assert model.data(d_idx, Qt.ItemDataRole.ForegroundRole) is not None

    # 3. Individual hotspot checkbox
    hs_idx = model.find_index_by_id(item_id="hs_safe")
    assert hs_idx.isValid()
    assert bool(model.flags(hs_idx) & Qt.ItemFlag.ItemIsUserCheckable) is True
    assert model.data(hs_idx, Qt.ItemDataRole.CheckStateRole) == Qt.CheckState.Checked

    model.setData(hs_idx, Qt.CheckState.Unchecked, Qt.ItemDataRole.CheckStateRole)
    assert ctx.get_entity_visible(entity_id="hs_safe") is False
    # 4. Parent category headers do not have checkboxes (F-DSN-HIERARCHY-003-C-003)
    drawings_cat_idx = model.find_index_by_id(item_id="drawings")
    assert drawings_cat_idx.isValid()
    assert bool(model.flags(drawings_cat_idx) & Qt.ItemFlag.ItemIsUserCheckable) is False
    assert model.data(drawings_cat_idx, Qt.ItemDataRole.CheckStateRole) is None

    hotspots_cat_idx = model.find_index_by_id(item_id="hotspots_group")
    assert hotspots_cat_idx.isValid()
    assert bool(model.flags(hotspots_cat_idx) & Qt.ItemFlag.ItemIsUserCheckable) is False
    assert model.data(hotspots_cat_idx, Qt.ItemDataRole.CheckStateRole) is None


def test_scene_tree_view_empty_click_deselection(qapp: object) -> None:
    """Verify clicking on empty tree view viewport clears selection."""
    from PySide6.QtCore import QPointF
    from PySide6.QtGui import QMouseEvent

    ctx = DocumentContext()
    ctx.set_selection(item_id="walkbox")
    view = SceneTreeView(context=ctx)
    assert ctx.selected_item_id == "walkbox"

    # Simulate mouse press on out-of-bounds / empty area (e.g. y=999)
    event = QMouseEvent(
        QMouseEvent.Type.MouseButtonPress,
        QPointF(500, 999),
        QPointF(500, 999),
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    view.mousePressEvent(event)
    assert ctx.selected_item_id is None
    assert not view.currentIndex().isValid()
