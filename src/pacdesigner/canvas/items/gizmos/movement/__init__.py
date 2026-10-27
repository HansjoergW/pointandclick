"""Movement trajectory gizmo subsystem for pacdesigner canvas.

.. deprecated:: 0.2.0
    DEPRECATED: Legacy canvas architecture scheduled for decommissioning in favor of pacdesigner.canvaspane.
"""

from pacdesigner.canvas.items.gizmos.movement.default_spawn_gizmo import DefaultSpawnGizmo
from pacdesigner.canvas.items.gizmos.movement.ellipse_gizmo import EllipseGizmo
from pacdesigner.canvas.items.gizmos.movement.patrol_gizmo import PatrolGizmo
from pacdesigner.canvas.items.gizmos.movement.protocol import MovementGizmoProtocol
from pacdesigner.canvas.items.gizmos.movement.registry import (
    MovementGizmoRegistry,
    default_movement_gizmo_registry,
)

__all__ = [
    "DefaultSpawnGizmo",
    "EllipseGizmo",
    "MovementGizmoProtocol",
    "MovementGizmoRegistry",
    "PatrolGizmo",
    "default_movement_gizmo_registry",
]
