"""Unit tests for navigation protocols."""

from pacframework.core.navigation.protocols import NavigableEntity
from pacframework.core.scene.entities import MovingEntity


def test_moving_entity_satisfies_navigable_entity_protocol() -> None:
    """Verify MovingEntity conforms to NavigableEntity protocol at runtime."""
    entity = MovingEntity()
    assert isinstance(entity, NavigableEntity)
    assert hasattr(entity, "current_scale")
    assert hasattr(entity, "on_destination_reached")
