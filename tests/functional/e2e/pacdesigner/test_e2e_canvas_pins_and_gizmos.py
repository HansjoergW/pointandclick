"""End-to-End tests for DSN-CANVAS Part B: direct manipulation gizmos and pins in EditorPane."""

import pytest
from PySide6.QtCore import Qt
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

from pacdesigner.canvaspane.elements.drawable_element import DrawableElement
from pacdesigner.canvaspane.elements.hotspot_element import HotspotElement
from pacdesigner.canvaspane.elements.navigation_element import NavigationPointElement
from pacdesigner.canvaspane.elements.player_element import PlayerCharacterElement
from pacdesigner.canvaspane.elements.walkbox_element import WalkboxElement
from pacdesigner.canvaspane.ellipse_movement_gizmo import EllipseMovementGizmo
from pacdesigner.canvaspane.movement_gizmos import PatrolMovementGizmo
from pacframework.core.navigation.controllers.ellipse import EllipseMovementConfig
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.core.navigation.geometry import Point
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


def _load_ellipse_scene(*, driver: DesignerAppDriver) -> None:
    """Write and load a clean ellipse-movement scene into the sandbox."""
    assert driver.context.project_root is not None
    ellipse_bundle = driver.context.project_root / "assets" / "scenes" / "room_ellipse_canvas"
    ellipse_bundle.mkdir(parents=True, exist_ok=True)
    ellipse_scene = ellipse_bundle / "scene.yaml"
    ellipse_scene.write_text(
        "id: room_ellipse_canvas\n"
        "name: Ellipse Canvas Room\n"
        "scenery:\n"
        "  background_image: assets/backgrounds/room_test.png\n"
        "  drawings:\n"
        "    - id: bird_1\n"
        "      type: animated_sprite\n"
        "      image: assets/sprites/manifests/barrel_manifest.yaml\n"
        "      elevation: 12\n"
        "      movement:\n"
        "        type: ellipse\n"
        "        center: [120, 80]\n"
        "        radius_x: 30\n"
        "        radius_y: 15\n"
        "player:\n"
        "  start_point: [50, 50]\n"
        "  walkboxes:\n  - id: main\n    polygon: [[10, 10], [100, 10], [100, 100], [10, 100]]\n"
        "hotspots: []\n",
        encoding="utf-8",
    )
    driver.context.load_scene(path=ellipse_scene)


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-014")
def test_canvas_walkbox_and_hotspot_handle_manipulation(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-014 Scenario A: Handle-driven multi-select, drag, 1px/5px nudge, body-click ignore, and undo."""
    driver = designer_driver
    driver.window.canvas_view.resize(800, 600)
    assert driver._scene_model is not None

    driver.step("Step 1: Select walkbox, Shift+select 2 vertices, drag, and verify dirty & undo")
    driver.select_tree_item(item_id="walkbox:main")
    coords_before = driver.get_walkbox_coordinates()
    v0 = driver.game_to_canvas_point(game_x=coords_before[0][0], game_y=coords_before[0][1])
    v1 = driver.game_to_canvas_point(game_x=coords_before[1][0], game_y=coords_before[1][1])
    driver.click_canvas_at(scene_pos=v0, shift=False)
    driver.click_canvas_at(scene_pos=v1, shift=True)
    walkbox_elem = driver._scene_model.get_element(entity_id="walkbox:main")
    assert isinstance(walkbox_elem, WalkboxElement)
    assert walkbox_elem.selected_vertex_indices == {0, 1}

    driver.drag_canvas_scene(
        start=v0,
        end=driver.game_to_canvas_point(game_x=coords_before[0][0] + 5, game_y=coords_before[0][1]),
    )
    assert driver.get_walkbox_coordinates()[0][0] == pytest.approx(coords_before[0][0] + 5.0, abs=1.0)
    assert driver.get_walkbox_coordinates()[1][0] == pytest.approx(coords_before[1][0] + 5.0, abs=1.0)
    assert driver.context.is_dirty is True
    driver.undo()
    assert driver.get_walkbox_coordinates()[0][0] == pytest.approx(coords_before[0][0], abs=0.5)

    driver.step("Step 2: Nudge 1px and Shift+5px via keyboard arrows, ignore body click, and clear on empty click")
    driver.click_canvas_at(scene_pos=v0, shift=False)
    driver.nudge_canvas(key=Qt.Key.Key_Right, shift=False)
    assert driver.get_walkbox_coordinates()[0][0] == pytest.approx(coords_before[0][0] + 1.0, abs=0.5)
    driver.nudge_canvas(key=Qt.Key.Key_Right, shift=True)
    assert driver.get_walkbox_coordinates()[0][0] == pytest.approx(coords_before[0][0] + 6.0, abs=0.5)
    driver.undo()
    driver.undo()

    center_x = sum(p[0] for p in coords_before) / len(coords_before)
    center_y = sum(p[1] for p in coords_before) / len(coords_before)
    driver.drag_canvas_scene(
        start=driver.game_to_canvas_point(game_x=center_x, game_y=center_y),
        end=driver.game_to_canvas_point(game_x=center_x + 10, game_y=center_y),
    )
    assert driver.get_walkbox_coordinates() == coords_before

    driver.click_canvas_at(scene_pos=driver.game_to_canvas_point(game_x=-200, game_y=-200))
    walkbox_elem_after = driver._scene_model.get_element(entity_id="walkbox:main")
    assert isinstance(walkbox_elem_after, WalkboxElement)
    assert len(walkbox_elem_after.selected_vertex_indices) == 0
    assert driver.context.selected_item_id == "walkbox:main"


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-014")
def test_canvas_drawable_anchor_patrol_and_ellipse_gizmos(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-014 Scenario B: Stationary anchor, patrol Shift multi-select, and ellipse gizmo handles."""
    driver = designer_driver
    driver.window.canvas_view.resize(800, 600)
    assert driver._scene_model is not None

    driver.step("Step 1: Add stationary drawing via QMenu and drag/nudge its ground anchor")
    driver.add_drawing_via_tree_context_menu(
        drawing_id="statue_1",
        image_path="assets/backgrounds/room_test.png",
        drawing_type="static_img_object",
    )
    statue = driver.context.get_drawing(drawing_id="statue_1")
    assert isinstance(statue, StaticImageDrawingModel)
    driver.select_tree_item(item_id="statue_1")
    statue_elem = driver._scene_model.get_element(entity_id="statue_1")
    assert isinstance(statue_elem, DrawableElement)
    pos_x_before = statue.position.x
    anchor_x = float(statue.position.x)
    anchor_y = float(statue.position.y)
    driver.drag_canvas_scene(
        start=driver.game_to_canvas_point(game_x=anchor_x, game_y=anchor_y),
        end=driver.game_to_canvas_point(game_x=anchor_x + 8, game_y=anchor_y),
    )
    assert abs(statue.position.x - (pos_x_before + 8)) <= 1
    driver.click_canvas_at(scene_pos=driver.game_to_canvas_point(game_x=anchor_x + 8, game_y=anchor_y))
    driver.nudge_canvas(key=Qt.Key.Key_Right, shift=True)
    assert abs(statue.position.x - (pos_x_before + 13)) <= 1
    driver.undo()
    driver.undo()

    driver.step("Step 2: Select patrol :movement subnode, Shift multi-select waypoints, and nudge with Undo")
    barrel = driver.context.scene.scenery.drawings[0]
    assert barrel.id is not None
    assert isinstance(barrel.movement, PatrolMovementConfig)
    driver.select_tree_item(item_id=f"{barrel.id}:movement")
    mov_elem = driver._scene_model.get_element(entity_id=barrel.id)
    assert isinstance(mov_elem, DrawableElement)
    assert isinstance(mov_elem._movement, PatrolMovementGizmo)
    wp0_before = barrel.movement.waypoints[0].x
    wp1_before = barrel.movement.waypoints[1].x
    driver.click_canvas_at(scene_pos=driver.game_to_canvas_point(game_x=wp0_before, game_y=20), shift=False)
    driver.click_canvas_at(scene_pos=driver.game_to_canvas_point(game_x=wp1_before, game_y=20), shift=True)
    driver.nudge_canvas(key=Qt.Key.Key_Right, shift=True)
    assert barrel.movement.waypoints[0].x == wp0_before + 5
    assert barrel.movement.waypoints[1].x == wp1_before + 5
    driver.undo()
    assert barrel.movement.waypoints[0].x == wp0_before

    driver.step("Step 3: Load ellipse scene and drag radius_x handle with exact delta & Undo")
    _verify_ellipse_gizmo_drag(driver=driver)


def _verify_ellipse_gizmo_drag(*, driver: DesignerAppDriver) -> None:
    """Load ellipse scene and verify dragging radius_x handle updates model and supports Undo."""
    _load_ellipse_scene(driver=driver)
    bird = driver.context.get_drawing(drawing_id="bird_1")
    assert bird is not None
    assert isinstance(bird.movement, EllipseMovementConfig)
    driver.select_tree_item(item_id="bird_1:movement")
    assert driver._scene_model is not None
    el_elem = driver._scene_model.get_element(entity_id="bird_1")
    assert isinstance(el_elem, DrawableElement)
    assert isinstance(el_elem._movement, EllipseMovementGizmo)
    rx_before = bird.movement.radius_x
    rx_pt = driver.game_to_canvas_point(game_x=150, game_y=92)
    driver.drag_canvas_scene(start=rx_pt, end=driver.game_to_canvas_point(game_x=165, game_y=92))
    assert abs(bird.movement.radius_x - (rx_before + 15)) <= 2
    driver.undo()
    assert bird.movement.radius_x == rx_before


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-014")
def test_canvas_walk_to_player_and_entrance_pins(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-014 Scenario C: Hotspot walk_to pin Shift multi-select, click-select player pin, entrance pin."""
    driver = designer_driver
    driver.window.canvas_view.resize(800, 600)
    assert driver._scene_model is not None

    driver.step("Step 1: Select hotspot, Shift+select walk_to pin + vertex, nudge 1px & 5px, and Undo")
    hs = driver.context.scene.hotspots[0]
    assert hs.id is not None
    assert hs.walk_to is not None
    assert hs.polygon is not None
    driver.select_tree_item(item_id=f"hotspot:{hs.id}")
    hs_elem = driver._scene_model.get_element(entity_id=f"hotspot:{hs.id}")
    assert isinstance(hs_elem, HotspotElement)
    wt_before = (hs.walk_to.x, hs.walk_to.y)
    wt_pt = driver.game_to_canvas_point(game_x=wt_before[0], game_y=wt_before[1])
    driver.click_canvas_at(scene_pos=wt_pt, shift=False)
    driver.nudge_canvas(key=Qt.Key.Key_Right, shift=False)
    assert hs.walk_to.x == wt_before[0] + 1
    wt_moved = driver.game_to_canvas_point(game_x=hs.walk_to.x, game_y=hs.walk_to.y)
    driver.click_canvas_at(scene_pos=wt_moved, shift=False)
    driver.nudge_canvas(key=Qt.Key.Key_Right, shift=True)
    assert hs.walk_to.x == wt_before[0] + 6
    driver.undo()
    driver.undo()
    assert hs.walk_to.x == wt_before[0]

    driver.step("Step 2: Select Player node, drag & click-select player spawn pin for Shift+5px nudge")
    driver.select_tree_item(item_id="player")
    player_elem = driver._scene_model.get_element(entity_id="player")
    assert isinstance(player_elem, PlayerCharacterElement)
    assert driver.context.scene.player is not None
    assert driver.context.scene.player.start_point is not None
    sp_before = (driver.context.scene.player.start_point.x, driver.context.scene.player.start_point.y)
    sp_pt = Point(x=player_elem._spawn_point.x(), y=player_elem._spawn_point.y())
    driver.drag_canvas_scene(start=sp_pt, end=Point(x=sp_pt.x + 5, y=sp_pt.y))
    assert abs(driver.context.scene.player.start_point.x - (sp_before[0] + 5)) <= 1
    driver.undo()
    assert driver.context.scene.player.start_point.x == sp_before[0]

    player_elem_after = driver._scene_model.get_element(entity_id="player")
    assert isinstance(player_elem_after, PlayerCharacterElement)
    sp_after = Point(x=player_elem_after._spawn_point.x(), y=player_elem_after._spawn_point.y())
    driver.click_canvas_at(scene_pos=sp_after, shift=False)
    driver.nudge_canvas(key=Qt.Key.Key_Right, shift=True)
    assert driver.context.scene.player.start_point.x == sp_before[0] + 5
    driver.undo()

    driver.step("Step 3: Add entrance via Inspector, drag entrance pin, and verify Undo")
    _verify_entrance_pin_drag(driver=driver)


def _verify_entrance_pin_drag(*, driver: DesignerAppDriver) -> None:
    """Add entrance via Inspector, drag entrance pin on canvas, and verify Undo."""
    driver.select_tree_item(item_id="entrances")
    driver.add_entrance_in_inspector(entrance_id="from_hall")
    driver.select_tree_item(item_id="entrance:from_hall")
    assert driver.get_active_inspector_class_name() == "EntranceDetailInspector"
    driver.edit_entrance_detail_in_inspector(x=35, y=25, direction="right")
    assert driver._scene_model is not None
    ent_elem = driver._scene_model.get_element(entity_id="entrance:from_hall")
    assert isinstance(ent_elem, NavigationPointElement)
    ent_pt = driver.game_to_canvas_point(game_x=35, game_y=25)
    driver.drag_canvas_scene(start=ent_pt, end=Point(x=ent_pt.x + 4, y=ent_pt.y))
    assert driver.context.scene.player is not None
    assert driver.context.scene.player.entrances is not None
    assert abs(driver.context.scene.player.entrances["from_hall"].position.x - 39) <= 1
    driver.undo()
    assert driver.context.scene.player.entrances["from_hall"].position.x == 35


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-014")
@pytest.mark.constraint("F-DSN-CANVAS-008-C-016", hash="927e7")
@pytest.mark.constraint("F-DSN-CANVAS-011-C-012", hash="78b4f")
@pytest.mark.constraint("F-DSN-CANVAS-011-C-013", hash="736b8")
def test_canvas_drawable_five_handle_resize_and_undo(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-014 Scenario D: 5-handle EditorPane resize preserves bottom-center anchor and commits atomic Undo."""
    driver = designer_driver
    driver.window.canvas_view.resize(800, 600)
    assert driver._scene_model is not None

    driver.step("Step 1: Add static drawing with explicit integer size and select it on canvas")
    driver.add_drawing_via_tree_context_menu(
        drawing_id="resize_crate",
        image_path="assets/backgrounds/room_test.png",
        drawing_type="static_img_object",
    )
    crate = driver.context.get_drawing(drawing_id="resize_crate")
    assert isinstance(crate, StaticImageDrawingModel)
    driver.select_tree_item(item_id="resize_crate")
    driver.edit_drawing_transform_in_inspector(pos_x=200, pos_y=80, width=80, height=60, lock_aspect=False)

    elem = driver._scene_model.get_element(entity_id="resize_crate")
    assert isinstance(elem, DrawableElement)
    rect = elem.get_bounding_rect()
    assert rect is not None
    assert rect.width() == pytest.approx(80.0)
    assert rect.height() == pytest.approx(60.0)

    driver.step("Step 2: Drag E edge handle +15px right -> width expands symmetrically by +30px, anchor fixed")
    handles = elem.resize_handles.get_handle_positions(rect=rect)
    assert set(handles.keys()) == {"nw", "n", "ne", "w", "e"}
    e_pt = handles["e"]
    driver.drag_canvas_scene(
        start=Point(x=e_pt.x(), y=e_pt.y()),
        end=Point(x=e_pt.x() + 15.0, y=e_pt.y()),
    )
    assert crate.position.x == 200
    assert crate.position.y == 80
    assert crate.width is not None
    assert abs(crate.width - 110) <= 2
    assert crate.height == 60

    driver.step("Step 3: Undo restores pre-resize integer dimensions atomically")
    driver.undo()
    assert crate.width == 80
    assert crate.height == 60
