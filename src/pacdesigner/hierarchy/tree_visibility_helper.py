"""Helper classes and logic for SceneTreeModel visibility toggles and state resolution."""

from PySide6.QtCore import Qt

from pacdesigner.hierarchy.tree_node import TreeNode
from pacdesigner.state.document_context import DocumentContext


class TreeVisibilityHelper:
    """Helper resolving column checkability, check states, and visibility mutations."""

    COL_LABEL: int = 0
    COL_GAME: int = 1
    COL_GUIDE: int = 2

    NON_CHECKABLE_CATEGORIES: frozenset[str] = frozenset(
        {
            "scene_root",
            "environment",
            "player_navigation",
            "drawings",
            "scenery_hotspots",
            "entrances",
        }
    )

    @classmethod
    def is_column_checkable(cls, *, node: TreeNode, column: int) -> bool:
        """Check whether a node displays a toggle in the specified column."""
        if not node.item_id or node.item_id in cls.NON_CHECKABLE_CATEGORIES:
            return False

        if node.item_id in ("background", "foreground") or node.item_id.startswith("layer:"):
            return column == cls.COL_GAME

        if node.item_id.startswith("hotspot:") and node.category == "environment":
            return column == cls.COL_GUIDE

        if node.item_id.startswith("audio_emitter:") and node.category == "environment":
            return column == cls.COL_GUIDE

        if node.category == "player_navigation":
            return column == cls.COL_GUIDE

        if node.category == "drawings":
            if node.component_type is None:
                return column in (cls.COL_GAME, cls.COL_GUIDE)
            if node.component_type == "visual":
                return column == cls.COL_GAME
            return column == cls.COL_GUIDE

        return False

    @classmethod
    def get_game_check_state(cls, *, node: TreeNode, context: DocumentContext) -> Qt.CheckState:
        """Retrieve check state for GamePane column."""
        if node.item_id in ("background", "foreground"):
            is_visible = context.get_layer_visible(layer=node.item_id)
            return Qt.CheckState.Checked if is_visible else Qt.CheckState.Unchecked

        if node.item_id and node.item_id.startswith("layer:"):
            is_visible = context.get_item_visible(entity_id=node.item_id, pane="game")
            return Qt.CheckState.Checked if is_visible else Qt.CheckState.Unchecked

        if node.category == "drawings":
            parent_id = node.parent.item_id if node.parent else None
            raw_id = (parent_id if node.component_type else node.item_id) or ""
            is_visible = context.get_entity_visible(entity_id=raw_id)
            return Qt.CheckState.Checked if is_visible else Qt.CheckState.Unchecked

        return Qt.CheckState.Checked

    @classmethod
    def get_guide_check_state(cls, *, node: TreeNode, context: DocumentContext) -> Qt.CheckState:
        """Retrieve check state for GuidePane column."""
        if node.category == "player_navigation":
            if node.item_id == "walkboxes" and node.children:
                child_states = [cls.get_guide_check_state(node=c, context=context) for c in node.children]
                if all(s == Qt.CheckState.Checked for s in child_states):
                    return Qt.CheckState.Checked
                if all(s == Qt.CheckState.Unchecked for s in child_states):
                    return Qt.CheckState.Unchecked
                return Qt.CheckState.PartiallyChecked
            is_visible = context.get_item_visible(entity_id=node.item_id or "", pane="guide")
            return Qt.CheckState.Checked if is_visible else Qt.CheckState.Unchecked

        if node.category == "environment" and node.item_id and node.item_id.startswith("hotspot:"):
            raw_hs_id = node.item_id.removeprefix("hotspot:")
            is_visible = context.get_item_visible(entity_id=raw_hs_id, pane="guide")
            return Qt.CheckState.Checked if is_visible else Qt.CheckState.Unchecked

        if node.category == "environment" and node.item_id and node.item_id.startswith("audio_emitter:"):
            is_visible = context.get_item_visible(entity_id=node.item_id, pane="guide")
            return Qt.CheckState.Checked if is_visible else Qt.CheckState.Unchecked

        if node.category == "drawings":
            if node.component_type is not None:
                item_id = node.item_id or ""
                raw_id = item_id.removeprefix("hotspot:")
                is_visible = context.get_item_visible(entity_id=raw_id, pane="guide")
                return Qt.CheckState.Checked if is_visible else Qt.CheckState.Unchecked

            parent_visible = context.get_item_visible(entity_id=node.item_id or "", pane="guide")
            guide_children = [c for c in node.children if cls.is_column_checkable(node=c, column=cls.COL_GUIDE)]
            if not guide_children:
                return Qt.CheckState.Checked if parent_visible else Qt.CheckState.Unchecked

            child_states = [cls.get_guide_check_state(node=c, context=context) for c in guide_children]
            all_checked = parent_visible and all(s == Qt.CheckState.Checked for s in child_states)
            all_unchecked = (not parent_visible) and all(s == Qt.CheckState.Unchecked for s in child_states)

            if all_checked:
                return Qt.CheckState.Checked
            if all_unchecked:
                return Qt.CheckState.Unchecked
            return Qt.CheckState.PartiallyChecked

        return Qt.CheckState.Checked

    @classmethod
    def set_game_visibility(cls, *, node: TreeNode, context: DocumentContext, visible: bool) -> None:
        """Update GamePane visibility in DocumentContext."""
        if node.item_id in ("background", "foreground"):
            context.set_layer_visible(layer=node.item_id, visible=visible)
        elif node.item_id and node.item_id.startswith("layer:"):
            context.set_item_visibility(entity_id=node.item_id, pane="game", visible=visible)
        elif node.category == "drawings":
            parent_id = node.parent.item_id if node.parent else None
            raw_id = (parent_id if node.component_type else node.item_id) or ""
            context.set_entity_visible(entity_id=raw_id, visible=visible)
            context.set_item_visibility(entity_id=raw_id, pane="game", visible=visible)

    @classmethod
    def set_guide_visibility(cls, *, node: TreeNode, context: DocumentContext, visible: bool) -> None:
        """Update GuidePane visibility in DocumentContext."""
        if node.category == "environment" and node.item_id and node.item_id.startswith("hotspot:"):
            raw_hs_id = node.item_id.removeprefix("hotspot:")
            context.set_item_visibility(entity_id=raw_hs_id, pane="guide", visible=visible)
        elif node.category == "player_navigation" and node.item_id == "walkboxes":
            for child in node.children:
                if child.item_id:
                    context.set_item_visibility(entity_id=child.item_id, pane="guide", visible=visible)
            context.set_item_visibility(entity_id="walkboxes", pane="guide", visible=visible)
        elif (node.category == "environment" and node.item_id and node.item_id.startswith("audio_emitter:")) or (
            node.category == "player_navigation" and node.item_id
        ):
            context.set_item_visibility(entity_id=node.item_id, pane="guide", visible=visible)
        elif node.category == "drawings":
            if node.component_type is not None:
                item_id = node.item_id or ""
                raw_id = item_id.removeprefix("hotspot:")
                context.set_item_visibility(entity_id=raw_id, pane="guide", visible=visible)
            else:
                for child in node.children:
                    if cls.is_column_checkable(node=child, column=cls.COL_GUIDE):
                        c_id = child.item_id or ""
                        raw_c_id = c_id.removeprefix("hotspot:")
                        context.set_item_visibility(entity_id=raw_c_id, pane="guide", visible=visible)
                context.set_item_visibility(entity_id=node.item_id or "", pane="guide", visible=visible)

    @classmethod
    def is_node_visible(cls, *, node: TreeNode, context: DocumentContext) -> bool:
        """Check if node is considered visible for label text coloring."""
        if not node.item_id or node.item_id in cls.NON_CHECKABLE_CATEGORIES:
            return True
        if node.item_id in ("background", "foreground"):
            return context.get_layer_visible(layer=node.item_id)
        if node.item_id.startswith("layer:"):
            return context.get_item_visible(entity_id=node.item_id, pane="game")
        if node.item_id.startswith(("audio_emitter:", "walkbox:")) or node.item_id == "walkboxes":
            return context.get_item_visible(entity_id=node.item_id, pane="guide")
        raw_id = node.item_id.removeprefix("hotspot:")
        return context.get_entity_visible(entity_id=raw_id) and context.get_item_visible(entity_id=raw_id, pane="game")
