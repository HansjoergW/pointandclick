import pytest
from PySide6.QtCore import Qt

from pacdesigner.hierarchy.scene_tree_model import SceneTreeModel
from pacdesigner.hierarchy.scene_tree_view import SceneTreeView
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.interactions.models import EntranceModel, HotspotModel
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox, PixelPoint
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


@pytest.mark.feature("F-DSN-HIERARCHY-002", hash="46129")
@pytest.mark.constraint("F-DSN-HIERARCHY-002-C-001", hash="bf813")
@pytest.mark.spec(
    "F-DSN-HIERARCHY-001-C-001", "F-DSN-HIERARCHY-002-C-002", "F-DSN-HIERARCHY-003-C-001", "F-DSN-HIERARCHY-003-C-002"
)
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
            walk_to=PixelPoint(x=10, y=10),
            actions={},
        )
    )
    model = SceneTreeModel(context=ctx)

    changed_events: list[tuple[int, int]] = []
    model.dataChanged.connect(
        lambda top_left, bottom_right, _roles: changed_events.append((top_left.row(), top_left.column()))
    )

    from pacdesigner.commands.drawing_visual_commands import UpdateDrawingDrawboxCommand
    from pacframework.core.navigation.pixel_geometry import PixelBoundingBox

    ctx.push_command(
        command=UpdateDrawingDrawboxCommand(
            context=ctx,
            drawing_id="lamp_post",
            new_drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=10, y=10), top_right=PixelPoint(x=60, y=90)),
        )
    )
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


@pytest.mark.constraint("F-DSN-HIERARCHY-001-C-008", hash="8ecdb")
@pytest.mark.constraint("F-DSN-HIERARCHY-001-C-009", hash="dcb67")
def test_scene_tree_model_structure(qapp: object) -> None:
    """Verify hierarchy model exposes scene components according to 3-pillar taxonomy with clean labels."""
    ctx = DocumentContext()
    ctx.scene.player.entrances = {"door_tavern": EntranceModel(position=PixelPoint(x=10, y=20))}
    ctx.scene.hotspots.append(
        HotspotModel(
            id="hs_bench",
            name="Wooden Bench",
            walk_to=PixelPoint(x=100, y=100),
            actions={},
        )
    )
    model = SceneTreeModel(context=ctx)

    # Root has 1 child: Scene
    root_idx = model.index(0, 0)
    assert model.data(root_idx, Qt.ItemDataRole.DisplayRole) == f"Scene [{ctx.scene.id}]"

    # Scene container has 4 pillar children: Environment, Player & Navigation, Drawings, Cutscenes
    assert model.rowCount(root_idx) == 4

    env_idx = model.index(0, 0, root_idx)
    assert model.data(env_idx, Qt.ItemDataRole.DisplayRole) == "Environment"

    # Check clean Environment children labels
    bg_idx = model.find_index_by_id(item_id="background")
    assert model.data(bg_idx, Qt.ItemDataRole.DisplayRole) == "Background"
    fg_idx = model.find_index_by_id(item_id="foreground")
    assert model.data(fg_idx, Qt.ItemDataRole.DisplayRole) == "Foreground"
    audio_idx = model.find_index_by_id(item_id="audio")
    assert model.data(audio_idx, Qt.ItemDataRole.DisplayRole) == "Audio"
    hs_group_idx = model.find_index_by_id(item_id="scenery_hotspots")
    assert model.data(hs_group_idx, Qt.ItemDataRole.DisplayRole) == "Scenery Hotspots"

    # Find scenery hotspot index under Environment: clean ID title
    hs_idx = model.find_index_by_id(item_id="hotspot:hs_bench")
    assert hs_idx.isValid()
    assert model.data(hs_idx, Qt.ItemDataRole.DisplayRole) == "hs_bench"
    assert model.data(hs_idx, Qt.ItemDataRole.UserRole) == "hotspot:hs_bench"

    # Player & Navigation clean titles
    nav_idx = model.index(1, 0, root_idx)
    assert model.data(nav_idx, Qt.ItemDataRole.DisplayRole) == "Player & Navigation"
    player_idx = model.find_index_by_id(item_id="player")
    assert model.data(player_idx, Qt.ItemDataRole.DisplayRole) == "Player"
    entrances_idx = model.find_index_by_id(item_id="entrances")
    assert model.data(entrances_idx, Qt.ItemDataRole.DisplayRole) == "Entrances"
    ent_door_idx = model.find_index_by_id(item_id="entrance:door_tavern")
    assert model.data(ent_door_idx, Qt.ItemDataRole.DisplayRole) == "door_tavern"
    walkboxes_idx = model.find_index_by_id(item_id="walkboxes")
    assert model.data(walkboxes_idx, Qt.ItemDataRole.DisplayRole) == "Walkboxes"
    walkbox_child_idx = model.find_index_by_id(item_id="walkbox:main")
    assert model.data(walkbox_child_idx, Qt.ItemDataRole.DisplayRole) == "main"

    # Drawings clean title
    drawings_idx = model.index(2, 0, root_idx)
    assert model.data(drawings_idx, Qt.ItemDataRole.DisplayRole) == "Drawings"


@pytest.mark.constraint("F-DSN-HIERARCHY-001-C-006", hash="145ec")
def test_scene_tree_model_drawings_composite_nodes(qapp: object) -> None:
    """Verify drawings are listed with clean ID and conditional component nodes."""
    ctx = DocumentContext()
    ctx.scene.scenery.drawings.append(
        StaticImageDrawingModel(
            id="lantern_1",
            image="objects/lantern.png",
            blocks_movement=True,
        )
    )
    ctx.scene.scenery.drawings.append(
        MovingImageDrawingModel(
            id="cat_1",
            image="objects/cat.png",
            movement=PatrolMovementConfig(type="patrol", waypoints=[PixelPoint(x=0, y=0), PixelPoint(x=50, y=0)]),
        )
    )
    model = SceneTreeModel(context=ctx)

    # 1. Static drawing: lantern_1 has Visual and Obstacle, but NO Movement node
    drawing_idx = model.find_index_by_id(item_id="lantern_1")
    assert drawing_idx.isValid()
    assert model.data(drawing_idx, Qt.ItemDataRole.DisplayRole) == "lantern_1"
    assert model.data(drawing_idx, Qt.ItemDataRole.UserRole) == "lantern_1"
    assert model.rowCount(drawing_idx) == 2  # Visual, Obstacle (no Movement)

    visual_idx = model.find_index_by_id(item_id="lantern_1:visual")
    assert visual_idx.isValid()
    assert model.data(visual_idx, Qt.ItemDataRole.DisplayRole) == "Visual"

    movement_idx = model.find_index_by_id(item_id="lantern_1:movement")
    assert movement_idx.isValid() is False

    obstacle_idx = model.find_index_by_id(item_id="lantern_1:obstacle")
    assert obstacle_idx.isValid()
    assert model.data(obstacle_idx, Qt.ItemDataRole.DisplayRole) == "Obstacle"

    # 2. Dynamic moving drawing: cat_1 has Visual and Movement
    cat_idx = model.find_index_by_id(item_id="cat_1")
    assert cat_idx.isValid()
    assert model.data(cat_idx, Qt.ItemDataRole.DisplayRole) == "cat_1"
    assert model.find_index_by_id(item_id="cat_1:visual").isValid() is True
    assert model.find_index_by_id(item_id="cat_1:movement").isValid() is True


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
            walk_to=PixelPoint(x=50, y=50),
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
        MovingImageDrawingModel(
            id="barrel_1",
            image="objects/barrel.png",
            movement=PatrolMovementConfig(type="patrol", waypoints=[PixelPoint(x=10, y=10), PixelPoint(x=50, y=10)]),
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
    assert ctx.get_item_visible(entity_id="barrel_1:movement", pane="guide") is False
    model.setData(mov_guide_idx, Qt.CheckState.Checked, Qt.ItemDataRole.CheckStateRole)
    assert ctx.get_item_visible(entity_id="barrel_1:movement", pane="guide") is True
    # Parent reflects partial state
    assert model.data(d_guide_idx, Qt.ItemDataRole.CheckStateRole) == Qt.CheckState.PartiallyChecked

    # 5. Navigation items: only Guide column checkable
    wb_game_idx = model.find_index_by_id(item_id="walkbox:main", column=SceneTreeModel.COL_GAME)
    wb_guide_idx = model.find_index_by_id(item_id="walkbox:main", column=SceneTreeModel.COL_GUIDE)
    assert bool(model.flags(wb_game_idx) & Qt.ItemFlag.ItemIsUserCheckable) is False
    assert bool(model.flags(wb_guide_idx) & Qt.ItemFlag.ItemIsUserCheckable) is True
    model.setData(wb_guide_idx, Qt.CheckState.Unchecked, Qt.ItemDataRole.CheckStateRole)
    assert ctx.get_item_visible(entity_id="walkbox:main", pane="guide") is False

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


@pytest.mark.constraint("F-DSN-HIERARCHY-003-C-008", hash="8b171")
def test_scene_tree_view_sync_and_deselection(qapp: object) -> None:
    """Verify SceneTreeView syncs selection with DocumentContext and clears on empty click."""
    from PySide6.QtCore import QPointF
    from PySide6.QtGui import QMouseEvent
    from PySide6.QtWidgets import QHeaderView

    ctx = DocumentContext()
    view = SceneTreeView(context=ctx)

    header = view.header()
    assert header is not None
    assert header.sectionResizeMode(SceneTreeModel.COL_LABEL) == QHeaderView.ResizeMode.Stretch
    assert header.sectionResizeMode(SceneTreeModel.COL_GAME) == QHeaderView.ResizeMode.Fixed
    assert header.sectionResizeMode(SceneTreeModel.COL_GUIDE) == QHeaderView.ResizeMode.Fixed
    assert header.sectionSize(SceneTreeModel.COL_GAME) == 50
    assert header.sectionSize(SceneTreeModel.COL_GUIDE) == 50

    ctx.set_selection(item_id="walkbox:main")
    assert view.currentIndex().isValid()

    ctx.set_selection(item_id=None)
    assert not view.currentIndex().isValid()

    # Click empty space clears selection
    ctx.set_selection(item_id="walkbox:main")
    assert ctx.selected_item_id == "walkbox:main"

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


def test_scene_tree_view_delete_action() -> None:
    """Verify SceneTreeView _delete_drawing helper."""
    from pacframework.rendering.drawables.static_image import StaticImageDrawingModel

    context = DocumentContext()
    drawing = StaticImageDrawingModel(
        id="chest_box",
        image="box.png",
        drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=0, y=0), top_right=PixelPoint(x=10, y=10)),
    )
    context.scene.scenery.drawings = [drawing]
    view = SceneTreeView(context=context)
    view._delete_drawing(drawing_id="chest_box")
    assert context.get_drawing(drawing_id="chest_box") is None
    context.undo_stack.undo()
    assert context.get_drawing(drawing_id="chest_box") is not None


def test_scene_tree_model_on_drawing_changed_preserves_bare_id() -> None:
    """Verify SceneTreeModel._on_drawing_changed preserves bare drawing ID without 'Drawing: ' prefix."""
    from pacframework.rendering.drawables.static_image import StaticImageDrawingModel

    context = DocumentContext()
    drawing = StaticImageDrawingModel(
        id="chest_box",
        image="box.png",
        drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=0, y=0), top_right=PixelPoint(x=10, y=10)),
    )
    context.scene.scenery.drawings = [drawing]
    model = SceneTreeModel(context=context)
    context.scene_loaded.emit()

    context.drawing_changed.emit("chest_box")
    idx = model.find_index_by_id(item_id="chest_box")
    assert idx.isValid()
    assert idx.data() == "chest_box"


def test_scene_tree_model_static_audio_emitter_guide_toggle() -> None:
    """Verify static audio emitter child toggles COL_GUIDE visibility independently."""
    from pacframework.core.audio.models import AudioBus, AudioEmitterModel
    from pacframework.core.scene.models import SceneAudioConfig

    context = DocumentContext()
    context.scene.audio = SceneAudioConfig(
        emitters=[
            AudioEmitterModel(
                id="wind_emitter",
                file="",
                bus=AudioBus.AMBIENCE,
                position=PixelPoint(x=200, y=150),
            )
        ]
    )
    model = SceneTreeModel(context=context)

    guide_idx = model.find_index_by_id(item_id="audio_emitter:wind_emitter", column=SceneTreeModel.COL_GUIDE)
    game_idx = model.find_index_by_id(item_id="audio_emitter:wind_emitter", column=SceneTreeModel.COL_GAME)
    assert guide_idx.isValid()
    assert game_idx.isValid()
    assert model.data(guide_idx, Qt.ItemDataRole.CheckStateRole) == Qt.CheckState.Checked
    assert model.data(game_idx, Qt.ItemDataRole.CheckStateRole) is None

    assert model.setData(guide_idx, Qt.CheckState.Unchecked, Qt.ItemDataRole.CheckStateRole) is True
    assert context.get_item_visible(entity_id="audio_emitter:wind_emitter", pane="guide") is False
    assert model.data(guide_idx, Qt.ItemDataRole.CheckStateRole) == Qt.CheckState.Unchecked

    assert model.setData(guide_idx, Qt.CheckState.Checked, Qt.ItemDataRole.CheckStateRole) is True
    assert context.get_item_visible(entity_id="audio_emitter:wind_emitter", pane="guide") is True
