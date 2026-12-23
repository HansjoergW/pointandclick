"""Unit tests for GeometryMutator walkbox and hotspot mutations."""

from pacdesigner.state.geometry_mutator import GeometryMutator
from pacdesigner.state.scene_io import SceneIO
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon
from pacframework.core.scene.models import WalkboxModel


class TestGeometryMutator:
    """Tests for GeometryMutator multi-walkbox vertex updates."""

    def test_update_walkbox_vertices_targets_specific_walkbox_id(self) -> None:
        """Updating vertices mutates only the targeted WalkboxModel and returns False for unknown IDs."""
        scene = SceneIO.create_empty_scene(scene_id="room_test")
        scene.player.walkboxes.append(
            WalkboxModel(
                id="alcove",
                polygon=PixelPolygon(
                    vertices=[
                        PixelPoint(x=10, y=10),
                        PixelPoint(x=20, y=10),
                        PixelPoint(x=20, y=20),
                    ]
                ),
            )
        )

        updated = GeometryMutator.update_walkbox_vertices(
            scene=scene,
            walkbox_id="alcove",
            vertices=[(1, 2), (3, 4), (5, 6)],
        )
        assert updated is True
        assert [(v.x, v.y) for v in scene.player.walkboxes[1].polygon.vertices] == [(1, 2), (3, 4), (5, 6)]
        assert len(scene.player.walkboxes[0].polygon.vertices) == 4

        assert (
            GeometryMutator.update_walkbox_vertices(scene=scene, walkbox_id="nonexistent", vertices=[(0, 0)]) is False
        )
