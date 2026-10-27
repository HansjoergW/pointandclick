"""Registry mapping movement configuration types to canvas gizmo factory classes.

.. deprecated:: 0.2.0
    DEPRECATED: Legacy canvas architecture scheduled for decommissioning in favor of pacdesigner.canvaspane.
"""

from collections.abc import Callable
from typing import Any

from pacdesigner.canvas.items.gizmos.movement.default_spawn_gizmo import DefaultSpawnGizmo
from pacdesigner.canvas.items.gizmos.movement.protocol import MovementGizmoProtocol
from pacframework.core.navigation.controllers.base import BaseMovementConfig

# Factory type accepting drawing_id, config, scene_height, and optional parent
GizmoFactory = Callable[..., MovementGizmoProtocol]


class MovementGizmoRegistry:
    """Registry for instantiating movement trajectory gizmo items."""

    def __init__(self) -> None:
        """Initialize registry with default fallback."""
        self._factories: dict[str, GizmoFactory] = {}

    def register(self, *, movement_type: str, factory: GizmoFactory) -> None:
        """Register a gizmo factory for a movement configuration type.

        Args:
            movement_type: Discriminator string matching movement config type (e.g. 'patrol', 'ellipse').
            factory: Callable producing a MovementGizmoProtocol instance.
        """
        self._factories[movement_type] = factory

    def unregister(self, *, movement_type: str) -> None:
        """Unregister a gizmo factory.

        Args:
            movement_type: Movement type to unregister.
        """
        self._factories.pop(movement_type, None)

    def create_gizmo(
        self,
        *,
        drawing_id: str,
        config: BaseMovementConfig,
        scene_height: float,
        parent: Any = None,
    ) -> MovementGizmoProtocol:
        """Create a movement gizmo for the given config, falling back to DefaultSpawnGizmo.

        Args:
            drawing_id: Identifier of the owner drawing entity.
            config: Movement configuration instance.
            scene_height: Scene height for inverted-Y coordinate translation.
            parent: Optional parent QGraphicsItem.

        Returns:
            MovementGizmoProtocol instance for scene rendering.
        """
        config_type = type(config).__name__.lower().replace("movementconfig", "")
        factory = self._factories.get(config_type)
        if factory is not None:
            return factory(
                drawing_id=drawing_id,
                config=config,
                scene_height=scene_height,
                parent=parent,
            )
        return DefaultSpawnGizmo(
            drawing_id=drawing_id,
            config=config,
            scene_height=scene_height,
            parent=parent,
        )

    def register_defaults(self) -> None:
        """Register built-in framework movement gizmos."""
        from pacdesigner.canvas.items.gizmos.movement.ellipse_gizmo import EllipseGizmo
        from pacdesigner.canvas.items.gizmos.movement.patrol_gizmo import PatrolGizmo

        self.register(movement_type="patrol", factory=PatrolGizmo)
        self.register(movement_type="ellipse", factory=EllipseGizmo)


# Global default instance
default_movement_gizmo_registry = MovementGizmoRegistry()
default_movement_gizmo_registry.register_defaults()
