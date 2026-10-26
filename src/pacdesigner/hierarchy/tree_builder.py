"""Builder service for constructing SceneTreeModel hierarchy according to 3-pillar taxonomy."""

from pacdesigner.hierarchy.tree_node import TreeNode
from pacframework.core.interactions.models import HotspotModel
from pacframework.core.scene.drawings import DrawingBaseModel
from pacframework.core.scene.models import SceneModel


class TreeBuilder:
    """Builds the 3-pillar hierarchical tree structure for a scene."""

    @staticmethod
    def build_scene_tree(*, scene: SceneModel, root: TreeNode) -> None:
        """Populate the root node with 3 pillars: Environment, Player & Navigation, Drawings.

        Args:
            scene: Active SceneModel to extract elements from.
            root: Root TreeNode to populate.
        """
        root.children.clear()

        # Build top-level Scene container
        scene_node = TreeNode(
            title=f"Scene [{scene.id}]",
            item_id="scene_root",
        )
        root.add_child(child=scene_node)

        # Separate entity-bound hotspots from scenery hotspots
        entity_hotspots: dict[str, list[HotspotModel]] = {}
        scenery_hotspots: list[HotspotModel] = []
        for hs in scene.hotspots:
            if hs.target_entity_id:
                entity_hotspots.setdefault(hs.target_entity_id, []).append(hs)
            else:
                scenery_hotspots.append(hs)

        # 1. Environment Pillar
        TreeBuilder._build_environment_pillar(
            scene=scene,
            parent=scene_node,
            scenery_hotspots=scenery_hotspots,
        )

        # 2. Player & Navigation Pillar
        TreeBuilder._build_player_navigation_pillar(
            scene=scene,
            parent=scene_node,
        )

        # 3. Drawings Pillar
        TreeBuilder._build_drawings_pillar(
            scene=scene,
            parent=scene_node,
            entity_hotspots=entity_hotspots,
        )

    @staticmethod
    def _build_environment_pillar(
        *,
        scene: SceneModel,
        parent: TreeNode,
        scenery_hotspots: list[HotspotModel],
    ) -> None:
        """Construct Environment group with background, foreground, audio, and scenery hotspots."""
        env_node = TreeNode(
            title="Environment",
            item_id="environment",
            category="environment",
        )
        parent.add_child(child=env_node)

        bg_name = scene.scenery.background_image or "(None)"
        env_node.add_child(
            child=TreeNode(
                title=f"Background: {bg_name}",
                item_id="background",
                category="environment",
            )
        )

        fg_name = scene.scenery.foreground_image or "(None)"
        env_node.add_child(
            child=TreeNode(
                title=f"Foreground: {fg_name}",
                item_id="foreground",
                category="environment",
            )
        )

        # Audio / Ambiance
        audio_name = "(None)"
        if scene.audio and scene.audio.music:
            audio_name = (
                scene.audio.music
                if isinstance(scene.audio.music, str)
                else getattr(scene.audio.music, "file", "(None)")
            )
        env_node.add_child(
            child=TreeNode(
                title=f"Audio: {audio_name}",
                item_id="audio",
                category="environment",
            )
        )

        # Scenery Hotspots
        hs_group = TreeNode(
            title=f"Scenery Hotspots ({len(scenery_hotspots)})",
            item_id="scenery_hotspots",
            category="environment",
        )
        for hs in scenery_hotspots:
            hs_group.add_child(
                child=TreeNode(
                    title=f"{hs.id}: {hs.name or '(No Name)'}",
                    item_id=f"hotspot:{hs.id}",
                    category="environment",
                )
            )
        env_node.add_child(child=hs_group)

    @staticmethod
    def _build_player_navigation_pillar(
        *,
        scene: SceneModel,
        parent: TreeNode,
    ) -> None:
        """Construct Player & Navigation group with player, entrances, walkbox, and static obstacles."""
        nav_node = TreeNode(
            title="Player & Navigation",
            item_id="player_navigation",
            category="player_navigation",
        )
        parent.add_child(child=nav_node)

        # Player composite node
        sp = scene.player.start_point
        sp_text = f"[{sp.x}, {sp.y}]" if sp else "[None]"
        player_node = TreeNode(
            title=f"Player (Start {sp_text})",
            item_id="player",
            category="player_navigation",
        )
        if scene.player.perspective_scaling is not None:
            player_node.add_child(
                child=TreeNode(
                    title="Perspective Scaling",
                    item_id="player:perspective",
                    category="player_navigation",
                    component_type="perspective",
                )
            )
        nav_node.add_child(child=player_node)

        # Entrances
        entrances = scene.player.entrances or {}
        entrances_group = TreeNode(
            title=f"Entrances ({len(entrances)})",
            item_id="entrances",
            category="player_navigation",
        )
        for ent_id, ent in entrances.items():
            ep = ent.position
            entrances_group.add_child(
                child=TreeNode(
                    title=f"Entrance: {ent_id} [{ep.x}, {ep.y}]",
                    item_id=f"entrance_{ent_id}",
                    category="player_navigation",
                )
            )
        nav_node.add_child(child=entrances_group)

        # Walkbox
        wb_vertices_cnt = len(scene.player.walkbox.vertices)
        nav_node.add_child(
            child=TreeNode(
                title=f"Walkbox ({wb_vertices_cnt} vertices)",
                item_id="walkbox",
                category="player_navigation",
            )
        )

        # Static Obstacles
        nav_node.add_child(
            child=TreeNode(
                title="Static Obstacles",
                item_id="static_obstacles",
                category="player_navigation",
            )
        )

    @staticmethod
    def _build_drawings_pillar(
        *,
        scene: SceneModel,
        parent: TreeNode,
        entity_hotspots: dict[str, list[HotspotModel]],
    ) -> None:
        """Construct Drawings group with composite drawing parent nodes and component sub-nodes."""
        drawings = scene.scenery.drawings or []
        drawings_node = TreeNode(
            title=f"Drawings ({len(drawings)})",
            item_id="drawings",
            category="drawings",
        )
        parent.add_child(child=drawings_node)

        for d in drawings:
            d_id = d.id or "Drawing"
            entity_node = TreeNode(
                title=f"Drawing: {d_id}",
                item_id=d_id,
                category="drawings",
            )
            TreeBuilder._populate_drawing_components(
                drawing=d,
                drawing_id=d_id,
                parent=entity_node,
                bound_hotspots=entity_hotspots.get(d_id, []),
            )
            drawings_node.add_child(child=entity_node)

    @staticmethod
    def _populate_drawing_components(
        *,
        drawing: DrawingBaseModel,
        drawing_id: str,
        parent: TreeNode,
        bound_hotspots: list[HotspotModel],
    ) -> None:
        """Populate component sub-nodes for a composite drawing entity."""
        # 1. Visual (always present)
        parent.add_child(
            child=TreeNode(
                title="Visual",
                item_id=f"{drawing_id}:visual",
                category="drawings",
                component_type="visual",
            )
        )

        # 2. Movement (always present)
        parent.add_child(
            child=TreeNode(
                title="Movement",
                item_id=f"{drawing_id}:movement",
                category="drawings",
                component_type="movement",
            )
        )

        # 3. Embedded / Bound Hotspot
        for hs in bound_hotspots:
            parent.add_child(
                child=TreeNode(
                    title=f"Hotspot: {hs.id}",
                    item_id=f"hotspot:{hs.id}",
                    category="drawings",
                    component_type="hotspot",
                )
            )

        # 4. Obstacle footprint
        if drawing.blocks_movement:
            parent.add_child(
                child=TreeNode(
                    title=f"Obstacle (w={drawing.obstacle_width or 'auto'}, d={drawing.obstacle_depth_y})",
                    item_id=f"{drawing_id}:obstacle",
                    category="drawings",
                    component_type="obstacle",
                )
            )

        # 5. Perspective scaling
        perspective = getattr(drawing, "perspective_scaling", None)
        if perspective is not None:
            parent.add_child(
                child=TreeNode(
                    title="Perspective Scaling",
                    item_id=f"{drawing_id}:perspective",
                    category="drawings",
                    component_type="perspective",
                )
            )

        # 6. Positional Audio
        audio = getattr(drawing, "audio", None)
        if audio is not None:
            parent.add_child(
                child=TreeNode(
                    title="Audio Emitter",
                    item_id=f"{drawing_id}:audio",
                    category="drawings",
                    component_type="audio",
                )
            )
