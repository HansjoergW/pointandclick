"""End-to-End tests for DSN-HIERARCHY: navigation, visibility columns, entity lifecycle, and parallax."""

import pytest
from PySide6.QtWidgets import QAbstractItemView
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-011")
def test_hierarchy_selection_taxonomy_and_clean_labels(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-011 Scenario A: 3-pillar taxonomy, SingleSelection sync, passive clicks, and clean bare labels."""
    driver = designer_driver

    driver.step("Step 1: Verify 3 top-level taxonomy groups and SingleSelection sync to Inspector & EditorPane")
    groups = driver.get_tree_root_group_labels()
    assert groups[:3] == ["Environment", "Player & Navigation", "Drawings"]
    assert driver.get_tree_selection_mode() == QAbstractItemView.SelectionMode.SingleSelection

    driver.select_tree_item(item_id="walkbox:main")
    assert driver.context.selected_item_id == "walkbox:main"
    assert driver.scene_model is not None
    assert driver.scene_model.selected_id == "walkbox:main"
    assert driver.get_active_inspector_class_name() == "WalkboxInspector"

    driver.step("Step 2: Real canvas clicks on passive items & empty canvas never steal/clear tree selection")
    driver.click_canvas_world(world_x=200.0, world_y=200.0)
    assert driver.context.selected_item_id == "walkbox:main"
    driver.click_canvas_world(world_x=5.0, world_y=5.0)
    assert driver.context.selected_item_id == "walkbox:main"
    driver.click_empty_tree_space()
    assert driver.context.selected_item_id is None

    driver.step("Step 3: Verify composite Drawing & optional Player Perspective Scaling sub-nodes and bare labels")
    drawings = driver.context.scene.scenery.drawings
    assert len(drawings) > 0
    first_drawing = drawings[0]
    assert first_drawing.id is not None
    drawing_label = driver.get_tree_node_label(item_id=first_drawing.id)
    assert drawing_label == first_drawing.id
    assert "Drawing:" not in drawing_label
    assert "/" not in drawing_label
    assert "(" not in drawing_label
    children = driver.get_tree_child_labels(parent_item_id=first_drawing.id)
    assert any("Visual" in c for c in children)
    assert any("Movement" in c for c in children)

    driver.select_tree_item(item_id="entrances")
    driver.add_entrance_in_inspector(entrance_id="north_gate")
    entrance_label = driver.get_tree_node_label(item_id="entrance:north_gate")
    assert entrance_label == "north_gate"
    assert "Entrance:" not in entrance_label
    assert "(" not in entrance_label

    driver.select_tree_item(item_id="player")
    driver.edit_player_in_inspector(perspective_enabled=True, y_near=50, scale_near=1.1, y_far=400, scale_far=0.6)
    player_children = driver.get_tree_child_labels(parent_item_id="player")
    assert any("Perspective" in c for c in player_children)
    driver.edit_player_in_inspector(perspective_enabled=False)
    assert not any("Perspective" in c for c in driver.get_tree_child_labels(parent_item_id="player"))


def _assert_column_checkboxes(*, driver: DesignerAppDriver, drawing_id: str, hs_id: str) -> None:
    """Verify GamePane vs GuidePane column checkboxes across environment, wireframe, and drawing nodes."""
    assert driver.has_tree_checkbox(item_id="background", column="game")
    assert not driver.has_tree_checkbox(item_id="background", column="guide")
    assert driver.has_tree_checkbox(item_id="foreground", column="game")
    assert not driver.get_tree_checkbox_state(item_id="foreground", column="game")

    driver.select_tree_item(item_id="entrances")
    driver.add_entrance_in_inspector(entrance_id="vis_gate")
    for wireframe_node in ("walkbox:main", "player", "entrance:vis_gate", f"hotspot:{hs_id}"):
        assert not driver.has_tree_checkbox(item_id=wireframe_node, column="game"), wireframe_node
        assert driver.has_tree_checkbox(item_id=wireframe_node, column="guide"), wireframe_node

    assert driver.has_tree_checkbox(item_id=drawing_id, column="game")
    assert driver.has_tree_checkbox(item_id=drawing_id, column="guide")
    assert driver.has_tree_checkbox(item_id=f"{drawing_id}:visual", column="game")
    assert not driver.has_tree_checkbox(item_id=f"{drawing_id}:visual", column="guide")
    assert not driver.has_tree_checkbox(item_id=f"{drawing_id}:movement", column="game")
    assert driver.has_tree_checkbox(item_id=f"{drawing_id}:movement", column="guide")


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-011")
def test_hierarchy_visibility_columns_auto_reveal_and_granular_updates(
    designer_driver: DesignerAppDriver,
) -> None:
    """UC-DSN-011 Scenario B: Dual columns, fixed widths, auto-reveal, dimming, and granular updates."""
    driver = designer_driver
    model = driver.window.tree_view._model

    driver.step("Step 1: Verify fixed toggle column widths and column-specific checkboxes across node types")
    stretch_last, col_game_w, col_guide_w = driver.get_tree_header_info()
    assert not stretch_last
    assert col_game_w > 0
    assert col_guide_w > 0

    hs_id = driver.context.scene.hotspots[0].id
    drawing_id = driver.context.scene.scenery.drawings[0].id
    assert drawing_id is not None
    _assert_column_checkboxes(driver=driver, drawing_id=drawing_id, hs_id=hs_id)

    driver.step("Step 2: Unchecking dims node; guide toggle isolates entity visibility; selecting auto-reveals")
    assert driver.get_tree_item_foreground_is_dimmed(item_id="foreground")
    driver.toggle_hierarchy_visibility(item_id="walkbox:main", column="guide", checked=False)
    assert driver.context.get_item_visible(entity_id="walkbox:main", pane="guide") is False
    assert driver.context.get_item_visible(entity_id="walkbox:main", pane="game") is True
    assert driver.context.get_pane_visible(pane="game") is True
    assert driver.context.get_pane_visible(pane="guide") is True

    driver.toggle_hierarchy_visibility(item_id=drawing_id, column="game", checked=False)
    assert driver.get_tree_item_foreground_is_dimmed(item_id=drawing_id)
    driver.select_tree_item(item_id=drawing_id)
    assert driver.get_tree_checkbox_state(item_id=drawing_id, column="game")

    driver.step("Step 3: Granular dataChanged updates without modelReset on Inspector edit & Undo/Redo")
    original_label = driver.get_tree_node_label(item_id=f"hotspot:{hs_id}")
    driver.select_tree_item(item_id=f"hotspot:{hs_id}")
    resets: list[str] = []
    changes: list[str] = []
    model.modelReset.connect(lambda: resets.append("reset"))
    model.dataChanged.connect(lambda *_args: changes.append("changed"))
    driver.edit_hotspot_in_inspector(name="Renamed Door", walk_to_x=100, walk_to_y=100)
    assert len(resets) == 0
    assert len(changes) > 0
    assert driver.context.scene.hotspots[0].name == "Renamed Door"
    driver.undo()
    driver.undo()
    driver.undo()
    assert driver.context.scene.hotspots[0].name != "Renamed Door"
    assert driver.get_tree_node_label(item_id=f"hotspot:{hs_id}") == original_label
    driver.redo()
    driver.redo()
    driver.redo()
    assert driver.context.scene.hotspots[0].name == "Renamed Door"


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-011")
def test_hierarchy_entity_creation_deletion_and_parallax_layers(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-011 Scenario C: Live QMenu hotspot/drawing creation, deletion, and parallax layer lifecycle."""
    driver = designer_driver

    driver.step("Step 1: Context menu on Scenery Hotspots creates unique viewport-centered hotspots")
    assert "Create Hotspot" in driver.get_tree_context_menu_actions(item_id="scenery_hotspots")
    before_count = len(driver.context.scene.hotspots)
    driver.create_hotspot_via_tree_context_menu()
    driver.create_hotspot_via_tree_context_menu()
    assert len(driver.context.scene.hotspots) == before_count + 2
    hs1, hs2 = driver.context.scene.hotspots[-2], driver.context.scene.hotspots[-1]
    assert hs1.id != hs2.id
    assert driver.context.selected_item_id == f"hotspot:{hs2.id}"
    assert hs2.polygon is not None
    assert len(hs2.polygon.vertices) == 4
    assert hs2.walk_to is not None
    cx = sum(v.x for v in hs2.polygon.vertices) / 4.0
    cy = sum(v.y for v in hs2.polygon.vertices) / 4.0
    bg_w, bg_h = driver.context.target_dimensions
    assert 0.0 < cx < bg_w
    assert 0.0 < cy < bg_h

    driver.step("Step 2: AddDrawingDialog type selection & Delete Drawing with Undo/Redo count checks")
    assert "Add Drawing..." in driver.get_tree_context_menu_actions(item_id="drawings")
    initial_drawings = len(driver.context.scene.scenery.drawings)
    driver.add_drawing_via_tree_context_menu(
        drawing_id="lamp_static",
        image_path="assets/backgrounds/room_test.png",
        drawing_type="static_img_object",
    )
    driver.add_drawing_via_tree_context_menu(
        drawing_id="npc_anim",
        image_path="assets/sprites/player.yaml",
        drawing_type="animated_sprite",
    )
    assert isinstance(driver.context.get_drawing(drawing_id="lamp_static"), StaticImageDrawingModel)
    assert isinstance(driver.context.get_drawing(drawing_id="npc_anim"), AnimatedSpriteDrawingModel)
    assert len(driver.context.scene.scenery.drawings) == initial_drawings + 2

    driver.delete_drawing_via_tree_context_menu(drawing_id="lamp_static")
    assert driver.context.get_drawing(drawing_id="lamp_static") is None
    assert not driver.get_tree_item_index_valid(item_id="lamp_static")
    driver.undo()
    assert driver.context.get_drawing(drawing_id="lamp_static") is not None
    assert driver.get_tree_item_index_valid(item_id="lamp_static")
    driver.redo()
    assert driver.context.get_drawing(drawing_id="lamp_static") is None

    driver.step("Step 3: Parallax Layers added via QMenu sort by z_index, toggle GamePane, and Del + Undo/Redo")
    _verify_parallax_layer_lifecycle(driver=driver)

    driver.step("Step 4: Add static_img_object from Object-Sheet Manifest and verify cropped default drawbox")
    _verify_object_sheet_add_drawing(driver=driver)


def _verify_object_sheet_add_drawing(*, driver: DesignerAppDriver) -> None:
    """Verify AddDrawingDialog creates StaticImageDrawingModel with object_id and cropped drawbox dimensions."""
    import yaml
    from PySide6.QtGui import QColor, QImage

    assert driver.context.project_root is not None
    objects_dir = driver.context.project_root / "assets" / "objects"
    objects_dir.mkdir(parents=True, exist_ok=True)
    img = QImage(64, 48, QImage.Format.Format_ARGB32)
    img.fill(QColor(80, 120, 200))
    img.save(str(objects_dir / "hier_sheet.png"))
    (objects_dir / "hier_sheet.yaml").write_text(
        yaml.safe_dump(
            {
                "sheet_id": "hier_sheet",
                "image": "hier_sheet.png",
                "objects": {"signpost": {"x": 2, "y": 2, "width": 30, "height": 22}},
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    driver.add_drawing_via_tree_context_menu(
        drawing_id="hier_signpost",
        drawing_type="static_img_object",
        browse_select_contains="signpost",
    )
    created = driver.context.get_drawing(drawing_id="hier_signpost")
    assert isinstance(created, StaticImageDrawingModel)
    assert created.object_id == "signpost"
    assert created.drawbox is not None
    assert created.drawbox.top_right.x - created.drawbox.bottom_left.x == 30
    assert created.drawbox.top_right.y - created.drawbox.bottom_left.y == 22


def _verify_parallax_layer_lifecycle(*, driver: DesignerAppDriver) -> None:
    """Add two parallax layers via QMenu, edit z_index in Inspector, toggle visibility, and Del + Undo/Redo."""
    driver.add_layer_via_tree_context_menu()
    layer_a_id = driver.context.scene.scenery.layers[-1].id
    driver.select_tree_item(item_id=f"layer:{layer_a_id}")
    driver.edit_layer_in_inspector(z_index=-5, scroll_x=0.6)

    driver.add_layer_via_tree_context_menu()
    layer_b_id = driver.context.scene.scenery.layers[-1].id
    driver.select_tree_item(item_id=f"layer:{layer_b_id}")
    driver.edit_layer_in_inspector(z_index=-30, scroll_x=0.2)

    layer_labels = driver.get_tree_child_labels(parent_item_id="layers")
    far_idx = next(i for i, lbl in enumerate(layer_labels) if layer_b_id in lbl)
    mid_idx = next(i for i, lbl in enumerate(layer_labels) if layer_a_id in lbl)
    assert far_idx < mid_idx

    assert driver.has_tree_checkbox(item_id=f"layer:{layer_b_id}", column="game")
    assert not driver.has_tree_checkbox(item_id=f"layer:{layer_b_id}", column="guide")
    driver.toggle_hierarchy_visibility(item_id=f"layer:{layer_b_id}", column="game", checked=False)
    assert not driver.get_tree_checkbox_state(item_id=f"layer:{layer_b_id}", column="game")
    driver.toggle_hierarchy_visibility(item_id=f"layer:{layer_b_id}", column="game", checked=True)
    assert driver.get_tree_checkbox_state(item_id=f"layer:{layer_b_id}", column="game")

    driver.select_tree_item(item_id=f"layer:{layer_b_id}")
    driver.delete_selected_layer_via_del_key()
    assert not driver.get_tree_item_index_valid(item_id=f"layer:{layer_b_id}")
    driver.undo()
    assert driver.get_tree_item_index_valid(item_id=f"layer:{layer_b_id}")
    driver.redo()
    assert not driver.get_tree_item_index_valid(item_id=f"layer:{layer_b_id}")
