"""End-to-End tests for DSN-CANVAS rendering, GamePane/GuidePane projection, and hotspot manipulation."""

import pytest
from PySide6.QtCore import Qt
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

from pacdesigner.canvaspane.elements.drawable_element import DrawableElement
from pacdesigner.canvaspane.elements.hotspot_element import HotspotElement
from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.movement_gizmos import PatrolMovementGizmo
from pacdesigner.canvaspane.panes.game_pane import GamePane
from pacdesigner.canvaspane.panes.guide_pane import GuidePane
from pacframework.core.navigation.geometry import Point


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-013")
def test_canvas_game_pane_presentation_depth_sort_and_foreground_toggle(
    designer_driver: DesignerAppDriver,
) -> None:
    """UC-DSN-013 Scenario B: Passive GamePane rendering, depth sort, foreground toggle, and zero interception."""
    driver = designer_driver
    pm = driver.window.canvas_view.pane_manager
    game_pane = pm.get_pane(name="game_pane")
    assert isinstance(game_pane, GamePane)
    assert driver._scene_model is not None

    driver.step("Step 1: Verify GamePane unconditionally returns False for mouse events")
    ev = CanvasMouseEvent(
        scene_pos=Point(x=20.0, y=20.0),
        button=Qt.MouseButton.LeftButton,
        modifiers=Qt.KeyboardModifier.NoModifier,
    )
    assert game_pane.on_mouse_press(event=ev) is False
    assert game_pane.on_mouse_move(event=ev) is False
    assert game_pane.on_mouse_release(event=ev) is False

    driver.step("Step 2: Verify GamePane renders real pixels, foreground toggle, and depth-sorted elements")
    game_img = driver.render_pane_to_image(pane_name="game_pane")
    assert driver.count_non_transparent_pixels(image=game_img) > 0

    fg_elem = driver._scene_model.get_element(entity_id="foreground")
    assert fg_elem is not None
    assert fg_elem.is_visible_in_game_pane is False
    driver.toggle_hierarchy_visibility(item_id="foreground", column="game", checked=True)
    fg_after = driver._scene_model.get_element(entity_id="foreground")
    assert fg_after is not None
    assert fg_after.is_visible_in_game_pane is True
    driver.toggle_hierarchy_visibility(item_id="foreground", column="game", checked=False)

    driver.step("Step 3: Verify player element projects on GamePane and drawings render with valid IDs")
    player_elem = driver._scene_model.get_element(entity_id="player")
    assert player_elem is not None
    assert player_elem.is_visible_in_game_pane is True
    drawing = driver.context.scene.scenery.drawings[0]
    assert drawing.id is not None
    draw_elem = driver._scene_model.get_element(entity_id=drawing.id)
    assert isinstance(draw_elem, DrawableElement)
    assert draw_elem.is_visible_in_game_pane is True


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-013")
def test_canvas_guide_pane_overlays_gizmos_and_editor_decoupling(
    designer_driver: DesignerAppDriver,
) -> None:
    """UC-DSN-013 Scenario C: GuidePane overlays, patrol gizmo, audio circles, and EditorPane decoupling."""
    driver = designer_driver
    pm = driver.window.canvas_view.pane_manager
    guide_pane = pm.get_pane(name="guide_pane")
    assert isinstance(guide_pane, GuidePane)
    assert driver._scene_model is not None

    driver.step("Step 1: Verify GuidePane defaults active and ignores all mouse events")
    assert guide_pane.is_active is True
    ev = CanvasMouseEvent(
        scene_pos=Point(x=20.0, y=20.0),
        button=Qt.MouseButton.LeftButton,
        modifiers=Qt.KeyboardModifier.NoModifier,
    )
    assert guide_pane.on_mouse_press(event=ev) is False
    assert guide_pane.on_mouse_move(event=ev) is False
    assert guide_pane.on_mouse_release(event=ev) is False

    driver.step("Step 2: Enable obstacle & audio emitter via Inspector and verify GuidePane renders non-blank pixels")
    drawing = driver.context.scene.scenery.drawings[0]
    assert drawing.id is not None
    driver.select_tree_item(item_id=drawing.id)
    driver.trigger_add_component_action(action_text_contains="Obstacle")
    driver.attach_and_edit_drawing_audio_emitter(
        emitter_id="sfx_guide",
        min_dist=50,
        max_dist=200,
        volume=1.0,
        attenuation="linear",
        loop=True,
        panning=True,
    )
    draw_elem = driver._scene_model.get_element(entity_id=drawing.id)
    assert isinstance(draw_elem, DrawableElement)
    assert isinstance(draw_elem._movement, PatrolMovementGizmo)
    guide_img = driver.render_pane_to_image(pane_name="guide_pane")
    assert driver.count_non_transparent_pixels(image=guide_img) > 0

    driver.step("Step 3: Toggle GuidePane off and verify EditorPane still renders selected hotspot pixels")
    hs = driver.context.scene.hotspots[0]
    assert hs.id is not None
    driver.select_tree_item(item_id=f"hotspot:{hs.id}")
    driver.toggle_main_pane(pane="guide", visible=False)
    assert guide_pane.is_active is False
    selected = driver._scene_model.selected_element
    assert isinstance(selected, HotspotElement)
    assert selected.is_editable is True
    edit_img = driver.render_pane_to_image(pane_name="editor_pane")
    assert driver.count_non_transparent_pixels(image=edit_img, step=1) > 0
    driver.toggle_main_pane(pane="guide", visible=True)


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-014")
def test_canvas_hotspot_vertex_drag_and_inspector_sync(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-014 Scenario D: Drag hotspot vertex handle in EditorPane and verify model + Inspector sync."""
    driver = designer_driver
    driver.window.canvas_view.resize(800, 600)
    assert driver._scene_model is not None

    driver.step("Step 1: Select hotspot in tree and drag vertex 0 in EditorPane")
    hs = driver.context.scene.hotspots[0]
    assert hs.id is not None
    assert hs.polygon is not None
    driver.select_tree_item(item_id=f"hotspot:{hs.id}")
    assert driver.get_active_inspector_class_name() == "HotspotInspector"
    hs_elem = driver._scene_model.get_element(entity_id=f"hotspot:{hs.id}")
    assert isinstance(hs_elem, HotspotElement)

    v0_before = (hs.polygon.vertices[0].x, hs.polygon.vertices[0].y)
    v0_canvas = driver.game_to_canvas_point(game_x=v0_before[0], game_y=v0_before[1])
    v0_target = driver.game_to_canvas_point(game_x=v0_before[0] + 12, game_y=v0_before[1] + 8)
    driver.drag_canvas_scene(start=v0_canvas, end=v0_target)

    assert abs(hs.polygon.vertices[0].x - (v0_before[0] + 12)) <= 1
    assert abs(hs.polygon.vertices[0].y - (v0_before[1] + 8)) <= 1

    driver.step("Step 2: Undo & Redo hotspot vertex drag and verify coordinates restore")
    driver.undo()
    assert hs.polygon.vertices[0].x == v0_before[0]
    assert hs.polygon.vertices[0].y == v0_before[1]
    driver.redo()
    assert abs(hs.polygon.vertices[0].x - (v0_before[0] + 12)) <= 1


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-013")
def test_canvas_object_sheet_subregion_rendering_parity(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-013 Scenario E: StaticDrawing crops Object-Sheet QPixmap on GamePane in 1:1 parity."""
    import yaml
    from PySide6.QtGui import QColor, QImage

    from pacdesigner.canvaspane.drawing.static_drawing import StaticDrawing

    driver = designer_driver
    assert driver.context.project_root is not None
    assert driver._scene_model is not None
    objects_dir = driver.context.project_root / "assets" / "objects"
    objects_dir.mkdir(parents=True, exist_ok=True)

    sheet_img = QImage(64, 48, QImage.Format.Format_ARGB32)
    sheet_img.fill(QColor(0, 180, 90))
    sheet_img.save(str(objects_dir / "props_canvas.png"))
    (objects_dir / "props_canvas.yaml").write_text(
        yaml.safe_dump(
            {
                "sheet_id": "props_canvas",
                "image": "props_canvas.png",
                "objects": {"crate": {"x": 8, "y": 6, "width": 22, "height": 14}},
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )

    driver.step("Step 1: Add Object-Sheet static drawing and verify GamePane renders cropped QPixmap")
    driver.add_drawing_via_tree_context_menu(
        drawing_id="canvas_crate",
        drawing_type="static_img_object",
        browse_select_contains="crate",
    )
    draw_elem = driver._scene_model.get_element(entity_id="canvas_crate")
    assert isinstance(draw_elem, DrawableElement)
    assert isinstance(draw_elem.drawing, StaticDrawing)
    assert draw_elem.drawing.source_rect == (8, 6, 22, 14)
    pix = draw_elem.drawing.get_pixmap()
    assert pix is not None
    assert (pix.width(), pix.height()) == (22, 14)
