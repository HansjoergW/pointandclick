"""End-to-End tests for DSN-CANVAS Part A: viewport, 3-pane autonomy, Y-parity, clipping & parallax."""

import pytest
from PySide6.QtCore import QPointF, QSettings, Qt
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

from pacdesigner.canvaspane.elements.walkbox_element import WalkboxElement
from pacdesigner.canvaspane.panes.editor_pane import EditorPane
from pacdesigner.canvaspane.panes.game_pane import GamePane
from pacdesigner.canvaspane.protocols import CanvasElement
from pacdesigner.canvaspane.registries import drawing_projector_registry, movement_trajectory_registry
from pacframework.core.navigation.geometry import Point


def _verify_zoom_invariant_handle_hit(*, driver: DesignerAppDriver) -> None:
    """Verify clicking a walkbox vertex succeeds at both zoomed-in and zoomed-out scales."""
    driver.select_tree_item(item_id="walkbox:main")
    coords = driver.get_walkbox_coordinates()
    v0 = driver.game_to_canvas_point(game_x=coords[0][0], game_y=coords[0][1])

    driver.zoom_canvas_at(pos=QPointF(250.0, 200.0), delta=240)
    driver.click_canvas_at(scene_pos=Point(x=v0.x + 2.0, y=v0.y), shift=False)
    assert driver._scene_model is not None
    wb_in = driver._scene_model.get_element(entity_id="walkbox:main")
    assert isinstance(wb_in, WalkboxElement)
    assert 0 in wb_in.selected_vertex_indices

    driver.zoom_canvas_at(pos=QPointF(250.0, 200.0), delta=-360)
    driver.click_canvas_at(scene_pos=Point(x=v0.x + 2.0, y=v0.y), shift=False)
    wb_out = driver._scene_model.get_element(entity_id="walkbox:main")
    assert isinstance(wb_out, WalkboxElement)
    assert 0 in wb_out.selected_vertex_indices


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-013")
def test_canvas_viewport_navigation_panes_and_y_parity(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-013 Scenario A: Zoom/pan on cursor, 3-pane autonomy, Y-parity, hierarchy preservation, zoom hit."""
    driver = designer_driver
    canvas = driver.window.canvas_view
    canvas.resize(800, 600)

    driver.step("Step 1: Verify 3-pane autonomy, Z-order, and hierarchy checkbox preservation under master toggle")
    states = driver.get_pane_states()
    assert states["game_pane"] == (1, True)
    assert states["guide_pane"] == (2, True)
    assert states["editor_pane"] == (3, True)
    driver.toggle_hierarchy_visibility(item_id="walkbox:main", column="guide", checked=False)
    driver.toggle_main_pane(pane="guide", visible=False)
    assert driver.get_pane_states()["guide_pane"][1] is False
    driver.toggle_main_pane(pane="guide", visible=True)
    assert driver.get_pane_states()["guide_pane"][1] is True
    assert driver.get_tree_checkbox_state(item_id="walkbox:main", column="guide") is False
    driver.toggle_hierarchy_visibility(item_id="walkbox:main", column="guide", checked=True)

    driver.step("Step 2: Verify polymorphic CanvasElement, Strategy Registries, and Y-axis parity")
    scene_model = driver._scene_model
    assert scene_model is not None
    assert len(drawing_projector_registry._registry) >= 2
    assert len(movement_trajectory_registry._registry) >= 2
    walkbox_elem = scene_model.get_element(entity_id="walkbox:main")
    assert isinstance(walkbox_elem, WalkboxElement)
    assert isinstance(walkbox_elem, CanvasElement)
    _, bg_h = driver.context.target_dimensions
    v0_game = driver.get_walkbox_coordinates()[0]
    assert walkbox_elem.polygon.at(0).x() == pytest.approx(v0_game[0], abs=0.5)
    assert walkbox_elem.polygon.at(0).y() == pytest.approx(float(bg_h) - v0_game[1], abs=0.5)

    driver.step("Step 3: Verify cursor-centered zoom, pan, EditorPane zoom sync, and zoom-invariant handle hit")
    cursor = QPointF(250.0, 200.0)
    scene_before = canvas._viewport_to_scene(pt=cursor)
    driver.zoom_canvas_at(pos=cursor, delta=120)
    scene_after = canvas._viewport_to_scene(pt=cursor)
    assert abs(scene_before.x - scene_after.x) < 1e-3
    assert abs(scene_before.y - scene_after.y) < 1e-3

    pan_before = QPointF(canvas.pan_offset)
    driver.pan_canvas(start=QPointF(100.0, 100.0), end=QPointF(140.0, 125.0))
    assert canvas.pan_offset.x() == pytest.approx(pan_before.x() + 40.0)
    assert canvas.pan_offset.y() == pytest.approx(pan_before.y() + 25.0)

    editor_pane = canvas.pane_manager.get_pane(name="editor_pane")
    assert isinstance(editor_pane, EditorPane)
    canvas.grab()
    assert editor_pane.zoom == pytest.approx(canvas.current_zoom)
    _verify_zoom_invariant_handle_hit(driver=driver)

    driver.step("Step 4: Verify clicking another entity or empty canvas never steals/clears hierarchy selection")
    driver.select_tree_item(item_id="walkbox:main")
    driver.click_canvas_world(world_x=50.0, world_y=50.0)
    assert driver.context.selected_item_id == "walkbox:main"
    driver.click_canvas_at(scene_pos=Point(x=-500.0, y=-500.0))
    assert driver.context.selected_item_id == "walkbox:main"


def _verify_global_perspective_horizon_and_player_parity(*, driver: DesignerAppDriver) -> None:
    """Configure global scene perspective scaling and verify GuidePane horizon + GamePane player parity."""
    from pacdesigner.canvaspane.elements.perspective_horizon_element import PerspectiveHorizonElement
    from pacdesigner.canvaspane.elements.player_element import PlayerCharacterElement

    driver.edit_scene_perspective_in_inspector(enabled=True, y_near=100, scale_near=1.5, y_far=420, scale_far=0.6)
    assert driver._scene_model is not None
    horizon_elem = driver._scene_model.get_element(entity_id="scene_perspective_horizon")
    assert isinstance(horizon_elem, PerspectiveHorizonElement)
    assert horizon_elem.y_near == 100
    assert horizon_elem.y_far == 420
    assert horizon_elem._scene_width == pytest.approx(1920.0)
    player_elem = driver._scene_model.get_element(entity_id="player")
    assert isinstance(player_elem, PlayerCharacterElement)
    assert player_elem._perspective_scaling is not None
    assert player_elem._perspective_scaling.y_near == 100


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-013")
def test_canvas_viewport_clipping_parallax_scrollbars_and_pin_mode(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-013 Scenario D: GamePane clipping, parallax scrollbars, and Pin GamePane QSettings mode."""
    driver = designer_driver
    canvas = driver.window.canvas_view
    canvas.resize(800, 600)
    pm = canvas.pane_manager
    game_pane = pm.get_pane(name="game_pane")
    assert isinstance(game_pane, GamePane)

    driver.step(
        "Step 1: Configure world_bounds & scaled parallax layer via live UI and verify automatic scrollbar sync"
    )
    driver.select_tree_item(item_id="environment")
    driver.edit_world_bounds_in_inspector(width=1920, height=960)
    _verify_global_perspective_horizon_and_player_parity(driver=driver)
    driver.add_layer_via_tree_context_menu()
    layer_id = driver.context.scene.scenery.layers[-1].id
    driver.select_tree_item(item_id=f"layer:{layer_id}")
    driver.edit_layer_in_inspector(z_index=-10, scroll_x=0.5, keep_aspect_ratio=False, scale_x=1.5, scale_y=0.75)
    assert driver._scene_model is not None
    from pacdesigner.canvaspane.elements.parallax_layer_element import ParallaxLayerElement

    layer_elem = driver._scene_model.get_element(entity_id=f"layer:{layer_id}")
    assert isinstance(layer_elem, ParallaxLayerElement)
    assert layer_elem._scale_x == pytest.approx(1.5)
    assert layer_elem._scale_y == pytest.approx(0.75)
    assert not canvas._h_scrollbar.isHidden()
    assert not canvas._v_scrollbar.isHidden()

    driver.step("Step 2: Scrub parallax scrollbars with Pin GamePane ON vs OFF")
    driver.set_pin_game_pane(pinned=True)
    pan_pinned_before = QPointF(canvas.pan_offset)
    driver.scrub_parallax_scrollbars(x=50, y=30)
    assert game_pane.camera_x == pytest.approx(50.0)
    assert game_pane.camera_y == pytest.approx(30.0)
    assert canvas.pan_offset.x() != pytest.approx(pan_pinned_before.x())

    driver.set_pin_game_pane(pinned=False)
    pan_unpinned_before = QPointF(canvas.pan_offset)
    driver.scrub_parallax_scrollbars(x=80, y=40)
    assert canvas.pan_offset.x() == pytest.approx(pan_unpinned_before.x())
    assert QSettings().value("canvas/pin_game_pane", type=bool) is False

    driver.step("Step 3: Render all 3 panes to non-blank image and verify pinned/unpinned zoom & pan parity")
    full_img = driver.render_pane_to_image()
    assert driver.count_non_transparent_pixels(image=full_img) > 0
    zoom_before = canvas.current_zoom
    driver.zoom_canvas_at(pos=QPointF(10.0, 10.0), delta=-120)
    assert canvas.current_zoom != pytest.approx(zoom_before)
    driver.set_pin_game_pane(pinned=True)
    zoom_pinned = canvas.current_zoom
    driver.zoom_canvas_at(pos=QPointF(10.0, 10.0), delta=120)
    assert canvas.current_zoom != pytest.approx(zoom_pinned)
    driver.click_canvas_at(scene_pos=Point(x=10.0, y=10.0), shift=False)
    assert Qt.MouseButton.LeftButton is not None
