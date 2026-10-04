"""Builder constructing a 3-level TreeNode hierarchy from SceneModel."""

from pacframework.core.scene.models import SceneModel
from pacframework.editor.ui.tree.tree_node import TreeNode, TreeNodeType
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel


def build_scene_tree(*, scene: SceneModel) -> TreeNode:
    """Build a 3-level TreeNode hierarchy from a SceneModel.

    Args:
        scene: The target SceneModel to inspect.

    Returns:
        The root TreeNode representing the scene.
    """
    root = TreeNode(
        node_id=f"scene_{scene.id}",
        label=f"{scene.id}",
        node_type=TreeNodeType.SCENE_ROOT,
        icon="🏠",
        depth=0,
        is_expanded=True,
        metadata={"scene_id": scene.id},
    )

    # 1. Scenery Branch
    scenery_drawings = scene.scenery.drawings if scene.scenery is not None else []
    scenery_branch = TreeNode(
        node_id="branch_scenery",
        label=f"Scenery ({len(scenery_drawings)})",
        node_type=TreeNodeType.SCENERY_BRANCH,
        icon="🖼️",
        depth=1,
        is_expanded=True,
    )
    root.add_child(child=scenery_branch)

    for idx, drawing in enumerate(scenery_drawings):
        draw_id = drawing.id if drawing.id is not None else f"object_{idx}"
        is_entity = isinstance(drawing, AnimatedSpriteDrawingModel)
        node_type = TreeNodeType.SCENERY_ENTITY if is_entity else TreeNodeType.SCENERY_STATIC
        icon = "👾" if is_entity else "🖼️"
        draw_type = "animated_sprite" if is_entity else "static_img_object"
        label_text = f"{draw_id} ({draw_type})"

        child_node = TreeNode(
            node_id=f"scenery_{draw_id}",
            label=label_text,
            node_type=node_type,
            icon=icon,
            metadata={"id": draw_id, "drawing": drawing},
        )
        scenery_branch.add_child(child=child_node)

    # 2. Navigation & Player Branch
    nav_branch = TreeNode(
        node_id="branch_navigation",
        label="Navigation & Player",
        node_type=TreeNodeType.NAVIGATION_BRANCH,
        icon="🚶",
        depth=1,
        is_expanded=True,
    )
    root.add_child(child=nav_branch)

    # Walkbox Node
    walkbox_poly = scene.player.walkbox if (scene.player is not None and scene.player.walkbox is not None) else None
    walkbox_point_count = len(walkbox_poly.vertices) if walkbox_poly is not None else 0
    walkbox_node = TreeNode(
        node_id="element_walkbox",
        label=f"Walkbox ({walkbox_point_count} pts)",
        node_type=TreeNodeType.WALKBOX,
        icon="📐",
        metadata={"walkbox": walkbox_poly},
    )
    nav_branch.add_child(child=walkbox_node)

    # Start Point Node
    if scene.player is not None and scene.player.start_point is not None:
        start_pt = scene.player.start_point
        start_node = TreeNode(
            node_id="element_start_point",
            label=f"Start Point [{int(start_pt.x)}, {int(start_pt.y)}]",
            node_type=TreeNodeType.START_POINT,
            icon="🎯",
            metadata={"point": start_pt, "action": scene.player.initial_action},
        )
        nav_branch.add_child(child=start_node)

    # Entrances
    if scene.player is not None and scene.player.entrances:
        for ent_id, ent_data in scene.player.entrances.items():
            pos = ent_data.position
            ent_node = TreeNode(
                node_id=f"entrance_{ent_id}",
                label=f"Entrance: {ent_id} [{int(pos.x)}, {int(pos.y)}]",
                node_type=TreeNodeType.ENTRANCE,
                icon="🚪",
                metadata={"entrance_id": ent_id, "entrance": ent_data},
            )
            nav_branch.add_child(child=ent_node)

    # 3. Hotspots Branch
    hotspots_branch = TreeNode(
        node_id="branch_hotspots",
        label=f"Hotspots ({len(scene.hotspots)})",
        node_type=TreeNodeType.HOTSPOTS_BRANCH,
        icon="📦",
        depth=1,
        is_expanded=True,
    )
    root.add_child(child=hotspots_branch)

    for hs in scene.hotspots:
        action_count = len(hs.actions) if hs.actions else 0
        hs_node = TreeNode(
            node_id=f"hotspot_{hs.id}",
            label=f"{hs.id} ({action_count} actions)",
            node_type=TreeNodeType.HOTSPOT,
            icon="📦",
            is_expanded=False,
            metadata={"hotspot_id": hs.id, "hotspot": hs},
        )
        hotspots_branch.add_child(child=hs_node)

        # Level 3: Action Handlers
        if hs.actions:
            for verb, action_str in hs.actions.items():
                action_node = TreeNode(
                    node_id=f"action_{hs.id}_{verb}",
                    label=f"{verb}: {action_str}",
                    node_type=TreeNodeType.ACTION_HANDLER,
                    icon="⚡",
                    metadata={"hotspot_id": hs.id, "verb": verb, "action": action_str},
                )
                hs_node.add_child(child=action_node)

    return root
