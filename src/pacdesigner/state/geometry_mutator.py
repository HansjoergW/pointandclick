"""Mutators for modifying scene geometry (walkbox vertices and hotspots)."""

from pacdesigner.state.scene_io import SceneIO
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon
from pacframework.core.scene.models import SceneModel


class GeometryMutator:
    """Encapsulates mutation operations on scene walkbox and hotspots."""

    @classmethod
    def update_walkbox_vertices(
        cls,
        *,
        scene: SceneModel,
        walkbox_id: str,
        vertices: list[tuple[int, int]],
    ) -> bool:
        """Update polygon vertices for a specific named walkbox.

        Args:
            scene: Target SceneModel.
            walkbox_id: Identifier of the target WalkboxModel.
            vertices: List of (x, y) integer virtual-pixel coordinates.

        Returns:
            True if walkbox exists and was updated, False otherwise.
        """
        if scene.player is None:
            return False
        wb = next((item for item in scene.player.walkboxes if item.id == walkbox_id), None)
        if wb is None:
            return False
        wb.polygon = PixelPolygon(vertices=[PixelPoint(x=round(x), y=round(y)) for x, y in vertices])
        return True

    @classmethod
    def update_hotspot_polygon(
        cls,
        *,
        scene: SceneModel,
        hotspot_id: str,
        polygon: list[tuple[int, int]],
    ) -> bool:
        """Update polygon bounds of a hotspot.

        Args:
            scene: Target SceneModel.
            hotspot_id: Hotspot identifier.
            polygon: List of (x, y) integer virtual-pixel coordinates.

        Returns:
            True if hotspot exists and was updated, False otherwise.
        """
        hotspot = SceneIO.find_hotspot(scene=scene, hotspot_id=hotspot_id)
        if hotspot is None:
            return False
        hotspot.polygon = PixelPolygon(vertices=[PixelPoint(x=round(x), y=round(y)) for x, y in polygon])
        return True

    @classmethod
    def update_hotspot_properties(
        cls,
        *,
        scene: SceneModel,
        hotspot_id: str,
        name: str | None = None,
        walk_to: PixelPoint | None = None,
        actions: dict[str, str] | None = None,
    ) -> bool:
        """Update attributes of a hotspot.

        Args:
            scene: Target SceneModel.
            hotspot_id: Hotspot identifier.
            name: Optional new name.
            walk_to: Optional new walk-to point.
            actions: Optional action mapping.

        Returns:
            True if hotspot exists and was updated, False otherwise.
        """
        hotspot = SceneIO.find_hotspot(scene=scene, hotspot_id=hotspot_id)
        if hotspot is None:
            return False
        if name is not None:
            hotspot.name = name
        if walk_to is not None:
            hotspot.walk_to = walk_to
        if actions is not None:
            hotspot.actions = actions
        return True

    @classmethod
    def delete_hotspot(
        cls,
        *,
        scene: SceneModel,
        hotspot_id: str,
    ) -> bool:
        """Remove a hotspot from the scene.

        Args:
            scene: Target SceneModel.
            hotspot_id: Identifier of hotspot to remove.

        Returns:
            True if hotspot was removed, False otherwise.
        """
        initial_len = len(scene.hotspots)
        scene.hotspots = [h for h in scene.hotspots if h.id != hotspot_id]
        return len(scene.hotspots) < initial_len
