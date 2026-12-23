"""Builder service for constructing SceneTreeModel hierarchy according to 3-pillar taxonomy."""

from pacdesigner.hierarchy.tree_node import TreeNode
from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.controllers.stationary import StationaryMovementConfig
from pacframework.core.scene.drawings import DrawingBaseModel
from pacframework.core.scene.models import SceneModel
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel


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

        # 4. Cutscenes Pillar
        TreeBuilder._build_cutscenes_pillar(
            scene=scene,
            parent=scene_node,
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

        env_node.add_child(
            child=TreeNode(
                title="Background",
                item_id="background",
                category="environment",
            )
        )

        env_node.add_child(
            child=TreeNode(
                title="Foreground",
                item_id="foreground",
                category="environment",
            )
        )

        # Parallax Layers (sorted by z_index)
        layers_node = TreeNode(
            title="Layers",
            item_id="layers",
            category="environment",
        )
        for layer in sorted(scene.scenery.layers, key=lambda item: item.z_index):
            layers_node.add_child(
                child=TreeNode(
                    title=f"[{layer.z_index}] {layer.id}",
                    item_id=f"layer:{layer.id}",
                    category="environment",
                )
            )
        env_node.add_child(child=layers_node)

        # Audio / Ambiance
        audio_node = TreeNode(
            title="Audio",
            item_id="audio",
            category="environment",
        )
        if scene.audio is not None:
            for emitter in scene.audio.emitters:
                if emitter.target_entity_id is None:
                    audio_node.add_child(
                        child=TreeNode(
                            title=emitter.id,
                            item_id=f"audio_emitter:{emitter.id}",
                            category="environment",
                            component_type="audio",
                        )
                    )
        env_node.add_child(child=audio_node)

        # Scenery Hotspots
        hs_group = TreeNode(
            title="Scenery Hotspots",
            item_id="scenery_hotspots",
            category="environment",
        )
        for hs in scenery_hotspots:
            hs_group.add_child(
                child=TreeNode(
                    title=hs.id,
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
        player_node = TreeNode(
            title="Player",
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
            title="Entrances",
            item_id="entrances",
            category="player_navigation",
        )
        for ent_id in entrances:
            entrances_group.add_child(
                child=TreeNode(
                    title=ent_id,
                    item_id=f"entrance:{ent_id}",
                    category="player_navigation",
                )
            )
        nav_node.add_child(child=entrances_group)

        # Walkboxes
        walkboxes_group = TreeNode(
            title="Walkboxes",
            item_id="walkboxes",
            category="player_navigation",
        )
        for wb in scene.player.walkboxes:
            walkboxes_group.add_child(
                child=TreeNode(
                    title=wb.id,
                    item_id=f"walkbox:{wb.id}",
                    category="player_navigation",
                )
            )
        nav_node.add_child(child=walkboxes_group)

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
        audio_target_ids: set[str] = set()
        if scene.audio is not None:
            audio_target_ids = {em.target_entity_id for em in scene.audio.emitters if em.target_entity_id}
        drawings_node = TreeNode(
            title="Drawings",
            item_id="drawings",
            category="drawings",
        )
        parent.add_child(child=drawings_node)

        for d in drawings:
            d_id = d.id or "Drawing"
            entity_node = TreeNode(
                title=d_id,
                item_id=d_id,
                category="drawings",
            )
            TreeBuilder._populate_drawing_components(
                drawing=d,
                drawing_id=d_id,
                parent=entity_node,
                bound_hotspots=entity_hotspots.get(d_id, []),
                has_audio=d_id in audio_target_ids,
            )
            drawings_node.add_child(child=entity_node)

    @staticmethod
    def _build_cutscenes_pillar(*, scene: SceneModel, parent: TreeNode) -> None:
        """Construct Cutscenes category node listing all cutscenes defined in SceneModel.cutscenes."""
        cutscenes_node = TreeNode(
            title="Cutscenes",
            item_id="cutscenes",
            category="cutscenes",
        )
        parent.add_child(child=cutscenes_node)

        for cutscene_id in scene.cutscenes:
            title = f"{cutscene_id} (initial)" if scene.initial_cutscene == cutscene_id else cutscene_id
            cutscenes_node.add_child(
                child=TreeNode(
                    title=title,
                    item_id=f"cutscene:{cutscene_id}",
                    category="cutscenes",
                )
            )

    @staticmethod
    def _populate_drawing_components(
        *,
        drawing: DrawingBaseModel,
        drawing_id: str,
        parent: TreeNode,
        bound_hotspots: list[HotspotModel],
        has_audio: bool = False,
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

        # 2. Movement (only present if dynamic movement is configured)
        if isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            mv = drawing.movement
            is_stationary = isinstance(mv, StationaryMovementConfig) or (
                isinstance(mv, dict) and mv.get("type") == "stationary"
            )
            if mv is not None and not is_stationary:
                parent.add_child(
                    child=TreeNode(
                        title="Movement",
                        item_id=f"{drawing_id}:movement",
                        category="drawings",
                        component_type="movement",
                    )
                )

        # 3. Embedded / Bound Hotspot
        all_hotspots = list(bound_hotspots)
        if drawing.hotspot is not None:
            # Avoid duplicate if already mapped via target_entity_id
            embedded_id = drawing.hotspot.id or drawing_id
            if not any(hs.id == embedded_id for hs in all_hotspots):
                all_hotspots.append(
                    drawing.hotspot.to_hotspot_model(
                        default_id=drawing_id,
                        default_visible_if=drawing.visible_if,
                    )
                )

        single_hotspot = len(all_hotspots) == 1
        for hs in all_hotspots:
            hs_title = "Hotspot" if single_hotspot else f"Hotspot ({hs.id})"
            parent.add_child(
                child=TreeNode(
                    title=hs_title,
                    item_id=f"hotspot:{hs.id}",
                    category="drawings",
                    component_type="hotspot",
                )
            )

        # 4. Obstacle footprint
        if drawing.blocks_movement:
            parent.add_child(
                child=TreeNode(
                    title="Obstacle",
                    item_id=f"{drawing_id}:obstacle",
                    category="drawings",
                    component_type="obstacle",
                )
            )

        # 5. Perspective scaling
        if (
            isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel))
            and drawing.perspective_scaling is not None
        ):
            parent.add_child(
                child=TreeNode(
                    title="Perspective Scaling",
                    item_id=f"{drawing_id}:perspective",
                    category="drawings",
                    component_type="perspective",
                )
            )

        # 6. Positional Audio Emitter
        if has_audio:
            parent.add_child(
                child=TreeNode(
                    title="Audio",
                    item_id=f"{drawing_id}:audio",
                    category="drawings",
                    component_type="audio",
                )
            )
