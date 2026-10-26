import pytest
from PySide6.QtCore import Qt

from pacdesigner.hierarchy.scene_tree_model import SceneTreeModel
from pacdesigner.hierarchy.scene_tree_view import SceneTreeView
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.geometry import Point
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


@pytest.mark.feature("F-DSN-HIERARCHY-002")
@pytest.mark.constraint("F-DSN-HIERARCHY-002-C-001")
def test_scene_tree_model_granular_updates(qapp: object) -> None:
    """Verify granular updates emit dataChanged without full model reset (F-DSN-HIERARCHY-002)."""
    ctx = DocumentContext()
    ctx.scene.scenery.drawings.append(
        StaticImageDrawingModel(
            id="lamp_post",
            image="objects/lamp.png",
        )
    )
    ctx.scene.hotspots.append(
        HotspotModel(
            id="hs_clock",
            name="Old Clock",
            walk_to=Point(x=10, y=10),
            actions={},
        )
    )
    model = SceneTreeModel(context=ctx)

    changed_events: list[tuple[int, int]] = []
    model.dataChanged.connect(
        lambda top_left, bottom_right, _roles: changed_events.append((top_left.row(), top_left.column()))
    )

    ctx.update_drawing_properties(drawing_id="lamp_post", ground_offset=15)
    assert len(changed_events) == 1
    assert changed_events[0][1] == 0  # Column 0 (Label) updated

    # Test hotspot property update
    ctx.update_hotspot_properties(hotspot_id="hs_clock", name="Grandfather Clock")
    assert len(changed_events) == 2

    # Test scenery hotspot guide toggle
    hs_idx = model.find_index_by_id(item_id="hotspot:hs_clock", column=SceneTreeModel.COL_GUIDE)
    model.setData(hs_idx, Qt.CheckState.Unchecked, Qt.ItemDataRole.CheckStateRole)
    assert ctx.get_item_visible(entity_id="hs_clock", pane="guide") is False

    # Test entity visibility changed signal on hotspot
    ctx.set_entity_visible(entity_id="hs_clock", visible=True)
    assert ctx.get_entity_visible(entity_id="hs_clock") is True


def test_scene_tree_model_structure(qapp: object) -> None:
    """Verify hierarchy model exposes scene components according to 3-pillar taxonomy."""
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

    # Scene container has 3 pillar children: Environment, Player & Navigation, Drawings
    assert model.rowCount(root_idx) == 3

    env_idx = model.index(0, 0, root_idx)
    assert model.data(env_idx, Qt.ItemDataRole.DisplayRole) == "Environment"

    nav_idx = model.index(1, 0, root_idx)
    assert model.data(nav_idx, Qt.ItemDataRole.DisplayRole) == "Player & Navigation"

    drawings_idx = model.index(2, 0, root_idx)
    assert "Drawings" in str(model.data(drawings_idx, Qt.ItemDataRole.DisplayRole))

    # Find scenery hotspot index under Environment
    hs_idx = model.find_index_by_id(item_id="hotspot:hs_bench")
    assert hs_idx.isValid()
    assert model.data(hs_idx, Qt.ItemDataRole.UserRole) == "hotspot:hs_bench"


def test_scene_tree_model_drawings_composite_nodes(qapp: object) -> None:
    """Verify drawings are listed with composite component nodes (Visual, Movement, Obstacle)."""
    ctx = DocumentContext()
    ctx.scene.scenery.drawings.append(
        StaticImageDrawingModel(
            id="lantern_1",
            image="objects/lantern.png",
            blocks_movement=True,
        )
    )
    model = SceneTreeModel(context=ctx)

    drawing_idx = model.find_index_by_id(item_id="lantern_1")
    assert drawing_idx.isValid()
    assert model.data(drawing_idx, Qt.ItemDataRole.DisplayRole) == "Drawing: lantern_1"
    assert model.data(drawing_idx, Qt.ItemDataRole.UserRole) == "lantern_1"

    # Verify component sub-nodes under drawing
    assert model.rowCount(drawing_idx) >= 3  # Visual, Movement, Obstacle
    visual_idx = model.find_index_by_id(item_id="lantern_1:visual")
    assert visual_idx.isValid()
    assert model.data(visual_idx, Qt.ItemDataRole.DisplayRole) == "Visual"

    movement_idx = model.find_index_by_id(item_id="lantern_1:movement")
    assert movement_idx.isValid()
    assert model.data(movement_idx, Qt.ItemDataRole.DisplayRole) == "Movement"

    obstacle_idx = model.find_index_by_id(item_id="lantern_1:obstacle")
    assert obstacle_idx.isValid()
    assert "Obstacle" in str(model.data(obstacle_idx, Qt.ItemDataRole.DisplayRole))


def test_scene_tree_model_entity_bound_hotspot(qapp: object) -> None:
    """Verify entity-bound hotspot is located under its parent drawing and not scenery hotspots."""
    ctx = DocumentContext()
    ctx.scene.scenery.drawings.append(
        StaticImageDrawingModel(
            id="chest_1",
            image="objects/chest.png",
        )
    )
    ctx.scene.hotspots.append(
        HotspotModel(
            id="hs_chest",
            name="Treasure Chest",
            target_entity_id="chest_1",
            walk_to=Point(x=50, y=50),
            actions={},
        )
    )
    model = SceneTreeModel(context=ctx)

    hs_idx = model.find_index_by_id(item_id="hotspot:hs_chest")
    assert hs_idx.isValid()
    parent_idx = hs_idx.parent()
    assert parent_idx.isValid()
    assert model.data(parent_idx, Qt.ItemDataRole.UserRole) == "chest_1"


def test_scene_tree_model_dual_column_visibility_toggles(qapp: object) -> None:
    """Verify dual-column Game and Guide toggles on background, drawings, and components."""
    ctx = DocumentContext()
    ctx.scene.scenery.drawings.append(
        StaticImageDrawingModel(
            id="barrel_1",
            image="objects/barrel.png",
        )
    )
    model = SceneTreeModel(context=ctx)

    # 1. Background layer: Game column checkable, Guide column not checkable
    bg_game_idx = model.find_index_by_id(item_id="background", column=SceneTreeModel.COL_GAME)
    bg_guide_idx = model.find_index_by_id(item_id="background", column=SceneTreeModel.COL_GUIDE)
    assert bool(model.flags(bg_game_idx) & Qt.ItemFlag.ItemIsUserCheckable) is True
    assert bool(model.flags(bg_guide_idx) & Qt.ItemFlag.ItemIsUserCheckable) is False
    assert model.data(bg_game_idx, Qt.ItemDataRole.CheckStateRole) == Qt.CheckState.Checked

    # Toggle background via Game column
    model.setData(bg_game_idx, Qt.CheckState.Unchecked, Qt.ItemDataRole.CheckStateRole)
    assert ctx.get_layer_visible(layer="background") is False

    # 2. Parent Drawing: checkable in both Game and Guide columns
    d_game_idx = model.find_index_by_id(item_id="barrel_1", column=SceneTreeModel.COL_GAME)
    d_guide_idx = model.find_index_by_id(item_id="barrel_1", column=SceneTreeModel.COL_GUIDE)
    assert bool(model.flags(d_game_idx) & Qt.ItemFlag.ItemIsUserCheckable) is True
    assert bool(model.flags(d_guide_idx) & Qt.ItemFlag.ItemIsUserCheckable) is True

    # 3. Visual component sub-node: only Game column checkable
    vis_game_idx = model.find_index_by_id(item_id="barrel_1:visual", column=SceneTreeModel.COL_GAME)
    vis_guide_idx = model.find_index_by_id(item_id="barrel_1:visual", column=SceneTreeModel.COL_GUIDE)
    assert bool(model.flags(vis_game_idx) & Qt.ItemFlag.ItemIsUserCheckable) is True
    assert bool(model.flags(vis_guide_idx) & Qt.ItemFlag.ItemIsUserCheckable) is False

    # 4. Movement component sub-node: only Guide column checkable
    mov_game_idx = model.find_index_by_id(item_id="barrel_1:movement", column=SceneTreeModel.COL_GAME)
    mov_guide_idx = model.find_index_by_id(item_id="barrel_1:movement", column=SceneTreeModel.COL_GUIDE)
    assert bool(model.flags(mov_game_idx) & Qt.ItemFlag.ItemIsUserCheckable) is False
    assert bool(model.flags(mov_guide_idx) & Qt.ItemFlag.ItemIsUserCheckable) is True

    # Toggle drawing and movement via Guide column
    model.setData(d_guide_idx, Qt.CheckState.Unchecked, Qt.ItemDataRole.CheckStateRole)
    assert ctx.get_item_visible(entity_id="barrel_1", pane="guide") is False
    model.setData(mov_guide_idx, Qt.CheckState.Checked, Qt.ItemDataRole.CheckStateRole)
    assert ctx.get_item_visible(entity_id="barrel_1", pane="guide") is True

    # 5. Navigation items: only Guide column checkable
    wb_game_idx = model.find_index_by_id(item_id="walkbox", column=SceneTreeModel.COL_GAME)
    wb_guide_idx = model.find_index_by_id(item_id="walkbox", column=SceneTreeModel.COL_GUIDE)
    assert bool(model.flags(wb_game_idx) & Qt.ItemFlag.ItemIsUserCheckable) is False
    assert bool(model.flags(wb_guide_idx) & Qt.ItemFlag.ItemIsUserCheckable) is True
    model.setData(wb_guide_idx, Qt.CheckState.Unchecked, Qt.ItemDataRole.CheckStateRole)
    assert ctx.get_item_visible(entity_id="walkbox", pane="guide") is False

    # 6. Signals triggering granular model refresh
    ctx.set_layer_visible(layer="background", visible=True)
    ctx.set_entity_visible(entity_id="barrel_1", visible=False)
    # Check dimming on label column
    d_label_idx = model.find_index_by_id(item_id="barrel_1", column=SceneTreeModel.COL_LABEL)
    assert model.data(d_label_idx, Qt.ItemDataRole.ForegroundRole) is not None

    # 7. Header titles
    assert model.headerData(SceneTreeModel.COL_LABEL, Qt.Orientation.Horizontal) == "Scene Hierarchy"
    assert model.headerData(SceneTreeModel.COL_GAME, Qt.Orientation.Horizontal) == "Game"
    assert model.headerData(SceneTreeModel.COL_GUIDE, Qt.Orientation.Horizontal) == "Guide"
    assert model.headerData(0, Qt.Orientation.Vertical) is None


def test_scene_tree_view_sync_and_deselection(qapp: object) -> None:
    """Verify SceneTreeView syncs selection with DocumentContext and clears on empty click."""
    from PySide6.QtCore import QPointF
    from PySide6.QtGui import QMouseEvent

    ctx = DocumentContext()
    view = SceneTreeView(context=ctx)

    ctx.set_selection(item_id="walkbox")
    assert view.currentIndex().isValid()

    ctx.set_selection(item_id=None)
    assert not view.currentIndex().isValid()

    # Click empty space clears selection
    ctx.set_selection(item_id="walkbox")
    assert ctx.selected_item_id == "walkbox"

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
