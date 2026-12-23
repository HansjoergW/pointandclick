"""Geometry projection functions for walkboxes, hotspots, and navigation markers."""

from PySide6.QtCore import QLineF, QPointF
from PySide6.QtGui import QPolygonF

from pacdesigner.canvaspane.elements.drawable_element import DrawableElement
from pacdesigner.canvaspane.elements.hotspot_element import HotspotElement
from pacdesigner.canvaspane.elements.navigation_element import NavigationPointElement
from pacdesigner.canvaspane.elements.static_audio_emitter_element import StaticAudioEmitterElement
from pacdesigner.canvaspane.elements.walkbox_element import WalkboxConnectivityElement, WalkboxElement
from pacdesigner.canvaspane.protocols import BoundedElement
from pacdesigner.canvaspane.scene_model import CanvasSceneModel
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.walkbox_graph import find_walkbox_connections


def _project_walkbox_connectivity_elements(
    *,
    context: DocumentContext,
    scene_model: CanvasSceneModel,
    scene_height: float,
) -> None:
    """Projects subtle GuidePane connectivity highlights between pairs of visible connected walkboxes."""
    visible_polys = [
        wb.polygon.to_polygon()
        for wb in context.scene.player.walkboxes
        if context.get_item_visible(entity_id=f"walkbox:{wb.id}", pane="guide") and len(wb.polygon.vertices) >= 3
    ]
    if len(visible_polys) < 2:
        return
    connections = find_walkbox_connections(walkboxes=visible_polys)
    if not connections:
        return

    overlap_polygons: list[QPolygonF] = []
    shared_edges: list[QLineF] = []
    for conn in connections:
        if len(conn.overlap_polygon) >= 3:
            overlap_polygons.append(
                QPolygonF([QPointF(float(p.x), scene_height - float(p.y)) for p in conn.overlap_polygon])
            )
        for s1, s2 in conn.shared_edges:
            shared_edges.append(
                QLineF(
                    QPointF(float(s1.x), scene_height - float(s1.y)),
                    QPointF(float(s2.x), scene_height - float(s2.y)),
                )
            )
    if overlap_polygons or shared_edges:
        scene_model.add_element(
            element=WalkboxConnectivityElement(
                overlap_polygons=overlap_polygons,
                shared_edges=shared_edges,
                visible=True,
            )
        )


def _project_walkbox(
    *,
    context: DocumentContext,
    scene_model: CanvasSceneModel,
    scene_height: float,
) -> None:
    """Projects all walkbox polygons and their GuidePane connectivity highlights."""
    scene = context.scene
    if scene.player is None:
        return
    for wb in scene.player.walkboxes:
        item_key = f"walkbox:{wb.id}"
        walkbox_visible = context.get_item_visible(entity_id=item_key, pane="guide")
        points = [QPointF(float(p.x), scene_height - float(p.y)) for p in wb.polygon.vertices]
        wb_elem = WalkboxElement(
            element_id=item_key,
            walkbox_id=wb.id,
            is_conditional=wb.enabled_if is not None,
            polygon=QPolygonF(points),
            name=wb.id,
            visible=walkbox_visible,
            context=context,
            scene_height=scene_height,
        )
        scene_model.add_element(element=wb_elem)
    _project_walkbox_connectivity_elements(context=context, scene_model=scene_model, scene_height=scene_height)


def _resolve_hotspot_points(
    *,
    hs: HotspotModel,
    scene_model: CanvasSceneModel,
    scene_height: float,
) -> list[QPointF]:
    """Resolves polygon vertices from direct definition or target entity bounds."""
    if hs.polygon is not None and hs.polygon.vertices:
        return [QPointF(float(p.x), scene_height - float(p.y)) for p in hs.polygon.vertices]
    if hs.target_entity_id:
        target_elem = scene_model.get_element(entity_id=hs.target_entity_id)
        if isinstance(target_elem, DrawableElement):
            bound_rect = target_elem.get_bounding_rect()
            if bound_rect is not None and not bound_rect.isEmpty():
                return [
                    bound_rect.topLeft(),
                    bound_rect.topRight(),
                    bound_rect.bottomRight(),
                    bound_rect.bottomLeft(),
                ]
    return []


def _project_hotspots(
    *,
    context: DocumentContext,
    scene_model: CanvasSceneModel,
    scene_height: float,
) -> None:
    """Projects all regular and entity-targeted hotspots."""
    hotspots_visible = context.get_layer_visible(layer="hotspots")
    for hs in context.scene.hotspots:
        hs_id = hs.id
        if not hs_id:
            continue

        points = _resolve_hotspot_points(hs=hs, scene_model=scene_model, scene_height=scene_height)
        if not points:
            continue

        entity_vis = context.get_entity_visible(entity_id=hs_id)
        walk_to_pt = None
        if hs.walk_to is not None:
            walk_to_pt = QPointF(float(hs.walk_to.x), scene_height - float(hs.walk_to.y))
        is_exit = "exit" in hs.actions or (hs.actions.get("walk_to", "").startswith("exit_"))
        target_elem = scene_model.get_element(entity_id=hs.target_entity_id) if hs.target_entity_id else None
        target_drawable = target_elem if isinstance(target_elem, BoundedElement) else None
        hs_elem = HotspotElement(
            element_id=f"hotspot:{hs_id}",
            polygon=QPolygonF(points),
            name=hs.name or hs_id,
            is_exit=is_exit,
            walk_to=walk_to_pt,
            visible=hotspots_visible and entity_vis,
            target_entity_id=hs.target_entity_id,
            target_drawable=target_drawable,
            context=context,
            scene_height=scene_height,
        )
        scene_model.add_element(element=hs_elem)

    # Project embedded hotspots on scenery drawings
    existing_ids = {hs.id for hs in context.scene.hotspots if hs.id}
    drawings = context.scene.scenery.drawings if context.scene.scenery else []
    for drawing in drawings:
        if drawing.hotspot is None:
            continue
        d_id = drawing.id or "drawing"
        hs_id = drawing.hotspot.id or d_id
        if hs_id in existing_ids:
            continue

        hs_model = drawing.hotspot.to_hotspot_model(
            default_id=d_id,
            default_visible_if=drawing.visible_if,
        )
        points = _resolve_hotspot_points(hs=hs_model, scene_model=scene_model, scene_height=scene_height)
        if not points:
            continue

        entity_vis = context.get_entity_visible(entity_id=d_id)
        walk_to_pt = None
        if hs_model.walk_to is not None:
            walk_to_pt = QPointF(float(hs_model.walk_to.x), scene_height - float(hs_model.walk_to.y))
        target_elem = scene_model.get_element(entity_id=d_id)
        target_drawable = target_elem if isinstance(target_elem, BoundedElement) else None

        hs_elem = HotspotElement(
            element_id=f"hotspot:{hs_id}",
            polygon=QPolygonF(points),
            name=hs_model.name or hs_id,
            is_exit=False,
            walk_to=walk_to_pt,
            visible=hotspots_visible and entity_vis,
            target_entity_id=d_id,
            target_drawable=target_drawable,
            context=context,
            scene_height=scene_height,
        )
        scene_model.add_element(element=hs_elem)


def _project_navigation_points(
    *,
    context: DocumentContext,
    scene_model: CanvasSceneModel,
    scene_height: float,
) -> None:
    """Projects spawn start point and entrance navigation pins."""
    player = context.scene.player
    if player is None:
        return

    if player.start_point is not None:
        spawn_y = scene_height - float(player.start_point.y)
        spawn_elem = NavigationPointElement(
            element_id="spawn_start_point",
            position=QPointF(float(player.start_point.x), spawn_y),
            name="Start Point",
            is_spawn=True,
            visible=True,
            context=context,
            scene_height=scene_height,
        )
        scene_model.add_element(element=spawn_elem)

    if player.entrances:
        for entrance_id, entrance in player.entrances.items():
            ent_y = scene_height - float(entrance.position.y)
            direction = entrance.direction or "down"
            ent_elem = NavigationPointElement(
                element_id=f"entrance:{entrance_id}",
                position=QPointF(float(entrance.position.x), ent_y),
                name=entrance_id,
                direction=direction,
                is_spawn=False,
                visible=True,
                context=context,
                scene_height=scene_height,
            )
            scene_model.add_element(element=ent_elem)


def _project_static_audio_emitters(
    *,
    context: DocumentContext,
    scene_model: CanvasSceneModel,
    scene_height: float,
) -> None:
    """Projects static positional audio emitters into CanvasSceneModel."""
    for emitter in context.list_static_audio_emitters():
        if emitter.position is None:
            continue
        element_key = f"audio_emitter:{emitter.id}"
        guide_visible = context.get_item_visible(entity_id=element_key, pane="guide")
        canvas_pos = QPointF(float(emitter.position.x), scene_height - float(emitter.position.y))
        emitter_elem = StaticAudioEmitterElement(
            emitter_id=emitter.id,
            position=canvas_pos,
            min_distance=float(emitter.min_distance),
            max_distance=float(emitter.max_distance),
            visible=guide_visible,
            context=context,
            scene_height=scene_height,
        )
        scene_model.add_element(element=emitter_elem)


def project_geometry_elements(
    *,
    context: DocumentContext,
    scene_model: CanvasSceneModel,
    scene_height: float,
) -> None:
    """Projects walkbox, hotspots, entrances, spawn point, and static audio emitters into CanvasSceneModel.

    Args:
        context: Active DocumentContext containing scene data and visibility states.
        scene_model: CanvasSceneModel to populate.
        scene_height: Total scene height used for inverted-Y coordinate translation.
    """
    _project_walkbox(context=context, scene_model=scene_model, scene_height=scene_height)
    _project_hotspots(context=context, scene_model=scene_model, scene_height=scene_height)
    _project_navigation_points(context=context, scene_model=scene_model, scene_height=scene_height)
    _project_static_audio_emitters(context=context, scene_model=scene_model, scene_height=scene_height)
