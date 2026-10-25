"""Geometry projection functions for walkboxes, hotspots, and navigation markers."""

from PySide6.QtCore import QPointF
from PySide6.QtGui import QPolygonF

from pacdesigner.canvaspane.elements.hotspot_element import HotspotElement
from pacdesigner.canvaspane.elements.navigation_element import NavigationPointElement
from pacdesigner.canvaspane.elements.walkbox_element import WalkboxElement
from pacdesigner.canvaspane.scene_model import CanvasSceneModel
from pacdesigner.state.document_context import DocumentContext


def project_geometry_elements(
    *,
    context: DocumentContext,
    scene_model: CanvasSceneModel,
    scene_height: float,
) -> None:
    """Projects walkbox, hotspots, entrances, and spawn point into CanvasSceneModel.

    Args:
        context: Active DocumentContext containing scene data and visibility states.
        scene_model: CanvasSceneModel to populate.
        scene_height: Total scene height used for inverted-Y coordinate translation.
    """
    scene = context.scene

    # 1. Walkbox
    if scene.player is not None and scene.player.walkbox is not None:
        walkbox_visible = context.get_layer_visible(layer="walkbox")
        points = [QPointF(float(p.x), scene_height - float(p.y)) for p in scene.player.walkbox.vertices]
        wb_elem = WalkboxElement(
            element_id="walkbox_main",
            polygon=QPolygonF(points),
            name="Walkbox",
            visible=walkbox_visible,
        )
        scene_model.add_element(element=wb_elem)

    # 2. Hotspots
    hotspots_visible = context.get_layer_visible(layer="hotspots")
    for hs in scene.hotspots:
        hs_id = hs.id
        if not hs_id or hs.polygon is None:
            continue
        entity_vis = context.get_entity_visible(entity_id=hs_id)
        points = [QPointF(float(p.x), scene_height - float(p.y)) for p in hs.polygon.vertices]
        walk_to_pt = None
        if hs.walk_to is not None:
            walk_to_pt = QPointF(float(hs.walk_to.x), scene_height - float(hs.walk_to.y))
        is_exit = "exit" in hs.actions or (hs.actions.get("walk_to", "").startswith("exit_"))
        hs_elem = HotspotElement(
            element_id=hs_id,
            polygon=QPolygonF(points),
            name=hs.name or hs_id,
            is_exit=is_exit,
            walk_to=walk_to_pt,
            visible=hotspots_visible and entity_vis,
        )
        scene_model.add_element(element=hs_elem)

    # 3. Navigation Points (Player Spawn and Entrances)
    if scene.player is not None:
        if scene.player.start_point is not None:
            spawn_y = scene_height - float(scene.player.start_point.y)
            spawn_elem = NavigationPointElement(
                element_id="spawn_start_point",
                position=QPointF(float(scene.player.start_point.x), spawn_y),
                name="Start Point",
                is_spawn=True,
                visible=True,
            )
            scene_model.add_element(element=spawn_elem)

        if scene.player.entrances:
            for entrance_id, entrance in scene.player.entrances.items():
                ent_y = scene_height - float(entrance.position.y)
                direction = entrance.direction or "down"
                ent_elem = NavigationPointElement(
                    element_id=f"entrance_{entrance_id}",
                    position=QPointF(float(entrance.position.x), ent_y),
                    name=f"Entrance: {entrance_id}",
                    direction=direction,
                    is_spawn=False,
                    visible=True,
                )
                scene_model.add_element(element=ent_elem)
