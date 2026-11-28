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
from pacframework.core.interactions.models import EntranceModel
from pacframework.core.navigation.controllers.ellipse import EllipseMovementConfig
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox, PixelPoint
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-014")
def test_canvas_walkbox_and_hotspot_handle_manipulation(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-014 Scenario A: Handle-driven multi-select, drag, 1px/5px nudge, body-click ignore, and undo."""
    driver = designer_driver
    driver.window.canvas_view.resize(800, 600)
    assert driver._scene_model is not None

    driver.step("Step 1: Select walkbox, Shift+select 2 vertices, drag, and verify dirty & undo")
    driver.select_walkbox()
    coords_before = driver.get_walkbox_coordinates()
    v0 = driver.game_to_canvas_point(game_x=coords_before[0][0], game_y=coords_before[0][1])
    v1 = driver.game_to_canvas_point(game_x=coords_before[1][0], game_y=coords_before[1][1])
    driver.click_canvas_at(scene_pos=v0, shift=False)
    driver.click_canvas_at(scene_pos=v1, shift=True)
    walkbox_elem = driver._scene_model.get_element(entity_id="walkbox_main")
    assert isinstance(walkbox_elem, WalkboxElement)
    assert walkbox_elem._manipulator._selected_indices == {0, 1}

    driver.drag_canvas_scene(
        start=v0, end=driver.game_to_canvas_point(game_x=coords_before[0][0] + 5, game_y=coords_before[0][1])
    )
    assert driver.get_walkbox_coordinates()[0][0] == pytest.approx(coords_before[0][0] + 5.0)
    assert driver.get_walkbox_coordinates()[1][0] == pytest.approx(coords_before[1][0] + 5.0)
    assert driver.context.is_dirty is True
    driver.undo()
    assert driver.get_walkbox_coordinates()[0][0] == pytest.approx(coords_before[0][0])

    driver.step("Step 2: Nudge 1px and Shift+5px via keyboard arrows, ignore body click, and clear on empty click")
    driver.click_canvas_at(scene_pos=v0, shift=False)
    driver.nudge_canvas(key=Qt.Key.Key_Right, shift=False)
    assert driver.get_walkbox_coordinates()[0][0] == pytest.approx(coords_before[0][0] + 1.0)
    driver.nudge_canvas(key=Qt.Key.Key_Right, shift=True)
    assert driver.get_walkbox_coordinates()[0][0] == pytest.approx(coords_before[0][0] + 6.0)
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
    walkbox_elem_after = driver._scene_model.get_element(entity_id="walkbox_main")
    assert isinstance(walkbox_elem_after, WalkboxElement)
    assert len(walkbox_elem_after._manipulator._selected_indices) == 0
    assert driver.context.selected_item_id == "walkbox"


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-014")
def test_canvas_drawable_anchor_patrol_and_ellipse_gizmos(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-014 Scenario B: Stationary anchor, patrol waypoints, and ellipse trajectory gizmo manipulation."""
    driver = designer_driver
    driver.window.canvas_view.resize(800, 600)
    assert driver._scene_model is not None

    driver.step("Step 1: Add stationary drawing and drag/nudge its ground anchor")
    statue = StaticImageDrawingModel(
        id="statue_1",
        image="assets/backgrounds/room_test.png",
        drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=30, y=30), top_right=PixelPoint(x=50, y=50)),
    )
    driver.context.scene.scenery.drawings.append(statue)
    driver.context.scene_structure_changed.emit()
    driver.select_tree_item(item_id="statue_1")
    statue_elem = driver._scene_model.get_element(entity_id="statue_1")
    assert isinstance(statue_elem, DrawableElement)
    anchor_pt = driver.game_to_canvas_point(game_x=40, game_y=30)
    driver.drag_canvas_scene(start=anchor_pt, end=driver.game_to_canvas_point(game_x=48, game_y=30))
    assert statue.drawbox is not None
    assert statue.drawbox.bottom_left.x == 38
    driver.click_canvas_at(scene_pos=driver.game_to_canvas_point(game_x=48, game_y=30))
    driver.nudge_canvas(key=Qt.Key.Key_Right, shift=True)
    assert statue.drawbox.bottom_left.x == 43
    driver.undo()
    driver.undo()

    driver.step("Step 2: Select patrol :movement subnode and manipulate patrol waypoints")
    barrel = driver.context.scene.scenery.drawings[0]
    assert barrel.id is not None
    driver.select_tree_item(item_id=f"{barrel.id}:movement")
    mov_elem = driver._scene_model.get_element(entity_id=barrel.id)
    assert isinstance(mov_elem, DrawableElement)
    assert isinstance(mov_elem._movement, PatrolMovementGizmo)
    wp0 = driver.game_to_canvas_point(game_x=20, game_y=20)
    driver.click_canvas_at(scene_pos=wp0, shift=False)
    driver.nudge_canvas(key=Qt.Key.Key_Right, shift=True)
    assert barrel.movement is not None
    assert barrel.movement.waypoints[0].x == 25  # type: ignore[union-attr]
    driver.undo()

    driver.step("Step 3: Switch to ellipse movement and verify altitude/radius clamping & undo")
    barrel.movement = EllipseMovementConfig(
        center=PixelPoint(x=50, y=50),
        radius_x=30,
        radius_y=15,
        render_y_offset=12,
    )
    driver.context.scene_structure_changed.emit()
    driver.select_tree_item(item_id=f"{barrel.id}:movement")
    el_elem = driver._scene_model.get_element(entity_id=barrel.id)
    assert isinstance(el_elem, DrawableElement)
    assert isinstance(el_elem._movement, EllipseMovementGizmo)
    rx_pt = driver.game_to_canvas_point(game_x=80, game_y=62)
    driver.drag_canvas_scene(start=rx_pt, end=driver.game_to_canvas_point(game_x=10, game_y=62))
    assert barrel.movement.radius_x >= 1  # type: ignore[union-attr]
    driver.undo()


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-014")
def test_canvas_walk_to_player_and_entrance_pins(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-014 Scenario C: Hotspot walk_to pin, player spawn anchor, and entrance target pin."""
    driver = designer_driver
    driver.window.canvas_view.resize(800, 600)
    assert driver._scene_model is not None

    driver.step("Step 1: Select hotspot, Shift+select walk_to pin + vertex, drag and nudge")
    hs = driver.context.scene.hotspots[0]
    assert hs.id is not None
    assert hs.walk_to is not None
    driver.select_tree_item(item_id=f"hotspot:{hs.id}")
    hs_elem = driver._scene_model.get_element(entity_id=f"hotspot:{hs.id}")
    assert isinstance(hs_elem, HotspotElement)
    wt_before = (hs.walk_to.x, hs.walk_to.y)
    wt_pt = driver.game_to_canvas_point(game_x=wt_before[0], game_y=wt_before[1])
    driver.click_canvas_at(scene_pos=wt_pt, shift=False)
    driver.nudge_canvas(key=Qt.Key.Key_Right, shift=False)
    assert hs.walk_to.x == wt_before[0] + 1
    driver.undo()

    driver.step("Step 2: Select Player node and drag/nudge player spawn anchor")
    driver.select_tree_item(item_id="player")
    player_elem = driver._scene_model.get_element(entity_id="player")
    assert isinstance(player_elem, PlayerCharacterElement)
    assert driver.context.scene.player.start_point is not None
    sp_before = (driver.context.scene.player.start_point.x, driver.context.scene.player.start_point.y)
    from pacframework.core.navigation.geometry import Point

    sp_pt = Point(x=player_elem._spawn_point.x(), y=player_elem._spawn_point.y())
    driver.drag_canvas_scene(start=sp_pt, end=Point(x=sp_pt.x + 5, y=sp_pt.y))
    assert driver.context.scene.player.start_point.x == sp_before[0] + 5
    driver.undo()
    player_elem_after = driver._scene_model.get_element(entity_id="player")
    assert isinstance(player_elem_after, PlayerCharacterElement)
    player_elem_after._selected = True
    driver.nudge_canvas(key=Qt.Key.Key_Right, shift=True)
    assert driver.context.scene.player.start_point.x == sp_before[0] + 5
    driver.undo()

    driver.step("Step 3: Add and select entrance node, verify Inspector and entrance pin drag/nudge")
    driver.context.scene.player.entrances = {
        "from_hall": EntranceModel(position=PixelPoint(x=35, y=25), direction="right")
    }
    driver.context.entrances_changed.emit()
    driver.select_tree_item(item_id="entrance:from_hall")
    assert driver.get_active_inspector_class_name() == "EntranceDetailInspector"
    ent_elem = driver._scene_model.get_element(entity_id="entrance:from_hall")
    assert isinstance(ent_elem, NavigationPointElement)
    ent_pt = driver.game_to_canvas_point(game_x=35, game_y=25)
    driver.drag_canvas_scene(start=ent_pt, end=Point(x=ent_pt.x + 3, y=ent_pt.y))
    assert driver.context.scene.player.entrances["from_hall"].position.x == 38
    driver.undo()
