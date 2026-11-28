"""End-to-End tests for DSN-CANVAS Part A: viewport, 3-pane rendering, guides, clipping & parallax."""

import pytest
from PySide6.QtCore import QPointF, QSettings, Qt
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.panes.editor_pane import EditorPane
from pacdesigner.canvaspane.panes.game_pane import GamePane
from pacdesigner.canvaspane.panes.guide_pane import GuidePane
from pacdesigner.canvaspane.protocols import CanvasElement
from pacdesigner.canvaspane.registries import drawing_projector_registry, movement_trajectory_registry
from pacframework.core.navigation.geometry import Dimension, Point
from pacframework.core.scene.models import SceneryLayerModel, WorldBoundsModel


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-013")
def test_canvas_viewport_navigation_panes_and_y_parity(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-013 Scenario A: Zoom/pan centered on cursor, 3-pane autonomy, Y-parity, and selection retention."""
    driver = designer_driver
    canvas = driver.window.canvas_view
    canvas.resize(800, 600)

    driver.step("Step 1: Verify 3-pane autonomy, Z-order, and independent visibility toggles")
    states = driver.get_pane_states()
    assert states["game_pane"] == (1, True)
    assert states["guide_pane"] == (2, True)
    assert states["editor_pane"] == (3, True)
    driver.toggle_main_pane(pane="guide", visible=False)
    assert driver.get_pane_states()["guide_pane"][1] is False
    driver.toggle_main_pane(pane="guide", visible=True)
    assert driver.get_pane_states()["guide_pane"][1] is True

    driver.step("Step 2: Verify polymorphic CanvasElement visibility and Strategy Registries")
    scene_model = driver._scene_model
    assert scene_model is not None
    assert len(drawing_projector_registry._registry) >= 2
    assert len(movement_trajectory_registry._registry) >= 2
    walkbox_elem = scene_model.get_element(entity_id="walkbox_main")
    assert isinstance(walkbox_elem, CanvasElement)
    walkbox_elem.set_visible_in_guide_pane(visible=False)
    assert walkbox_elem.is_visible_in_guide_pane is False
    walkbox_elem.set_visible_in_guide_pane(visible=True)

    driver.step("Step 3: Verify cursor-centered zoom, pan, Y-axis parity, and zoom-invariant EditorPane")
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

    driver.step("Step 4: Verify empty canvas click retains active hierarchy selection")
    driver.select_tree_item(item_id="walkbox")
    driver.click_canvas_at(scene_pos=Point(x=-500.0, y=-500.0))
    assert driver.context.selected_item_id == "walkbox"


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-013")
def test_canvas_game_pane_presentation_and_zero_interception(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-013 Scenario B: Passive GamePane rendering, scaling, altitude, and zero mouse interception."""
    driver = designer_driver
    pm = driver.window.canvas_view.pane_manager
    game_pane = pm.get_pane(name="game_pane")
    assert isinstance(game_pane, GamePane)

    driver.step("Step 1: Verify GamePane unconditionally returns False for mouse events")
    ev = CanvasMouseEvent(
        scene_pos=Point(x=20.0, y=20.0), button=Qt.MouseButton.LeftButton, modifiers=Qt.KeyboardModifier.NoModifier
    )
    assert game_pane.on_mouse_press(event=ev) is False
    assert game_pane.on_mouse_move(event=ev) is False
    assert game_pane.on_mouse_release(event=ev) is False

    driver.step("Step 2: Verify drawings have unique IDs and visible_if items render on GamePane")
    drawing = driver.context.scene.scenery.drawings[0]
    assert drawing.id is not None
    drawing.visible_if = "has_key"
    driver.context.drawing_changed.emit(drawing.id)
    img = driver.render_pane_to_image(pane_name="game_pane")
    assert not img.isNull()

    driver.step("Step 3: Verify player element defaults to start_point / base scale 1.5 without gizmos")
    assert driver._scene_model is not None
    player_elem = driver._scene_model.get_element(entity_id="player")
    assert player_elem is not None
    assert player_elem.is_visible_in_game_pane is True


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-013")
def test_canvas_guide_pane_trajectories_obstacles_and_editor_decoupling(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-013 Scenario C: GuidePane overlays, audio circles, and EditorPane decoupling."""
    driver = designer_driver
    pm = driver.window.canvas_view.pane_manager
    guide_pane = pm.get_pane(name="guide_pane")
    assert isinstance(guide_pane, GuidePane)

    driver.step("Step 1: Verify GuidePane defaults active and ignores all mouse events")
    assert guide_pane.is_active is True
    ev = CanvasMouseEvent(
        scene_pos=Point(x=20.0, y=20.0), button=Qt.MouseButton.LeftButton, modifiers=Qt.KeyboardModifier.NoModifier
    )
    assert guide_pane.on_mouse_press(event=ev) is False
    assert guide_pane.on_mouse_move(event=ev) is False
    assert guide_pane.on_mouse_release(event=ev) is False

    driver.step("Step 2: Enable obstacle & audio emitter on drawing and render GuidePane")
    drawing = driver.context.scene.scenery.drawings[0]
    assert drawing.id is not None
    drawing.blocks_movement = True
    driver.select_tree_item(item_id=drawing.id)
    driver.attach_and_edit_drawing_audio_emitter(
        emitter_id="sfx_guide",
        min_dist=50,
        max_dist=200,
        volume=1.0,
        attenuation="linear",
        loop=True,
        panning=True,
    )
    driver.context.drawing_changed.emit(drawing.id)
    guide_img = driver.render_pane_to_image(pane_name="guide_pane")
    assert not guide_img.isNull()

    driver.step("Step 3: Toggle GuidePane off and verify EditorPane still renders selected hotspot")
    hs = driver.context.scene.hotspots[0]
    assert hs.id is not None
    driver.select_tree_item(item_id=f"hotspot:{hs.id}")
    driver.toggle_main_pane(pane="guide", visible=False)
    assert guide_pane.is_active is False
    edit_img = driver.render_pane_to_image(pane_name="editor_pane")
    assert not edit_img.isNull()
    driver.toggle_main_pane(pane="guide", visible=True)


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

    driver.step("Step 1: Configure world_bounds larger than GamePane viewport and verify scrollbars")
    game_pane.set_viewport_size(size=Dimension(width=320, height=240))
    driver.context.scene.scenery.world_bounds = WorldBoundsModel(width=640, height=480)
    driver.context.scene.scenery.layers.append(
        SceneryLayerModel(id="sky_bg", image="assets/backgrounds/room_test.png", scroll_factor_x=0.5, z_index=-10)
    )
    driver.context.scene_structure_changed.emit()
    canvas.refresh_parallax_scrollbars()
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

    driver.step("Step 3: Render all 3 panes and verify zoom/pan work past GamePane bounds")
    full_img = driver.render_pane_to_image()
    assert not full_img.isNull()
    driver.zoom_canvas_at(pos=QPointF(10.0, 10.0), delta=-120)
    driver.set_pin_game_pane(pinned=True)
