"""Unit tests for core.interactions.models EntranceModel and HotspotModel."""

from pacframework.core.interactions.models import EntranceModel, HotspotModel
from pacframework.core.navigation.geometry import Point, Polygon


def test_entrance_model_coercion_and_properties() -> None:
    """Verifies EntranceModel list coercion and explicit initialization."""
    # List coercion
    ent1 = EntranceModel.model_validate([100.0, 50.0])
    assert ent1.position == Point(x=100.0, y=50.0)
    assert ent1.direction is None

    # Explicit constructor
    ent2 = EntranceModel(position=Point(x=200, y=80), direction="right", initial_action="walk")
    assert ent2.position.x == 200
    assert ent2.direction == "right"
    assert ent2.initial_action == "walk"


def test_hotspot_model_instantiation() -> None:
    """Verifies HotspotModel configuration attributes and defaults."""
    poly = Polygon(vertices=[Point(x=0, y=0), Point(x=50, y=0), Point(x=50, y=50), Point(x=0, y=50)])
    hotspot = HotspotModel(
        id="door",
        name="Front Door",
        name_key="hotspot.door",
        polygon=poly,
        actions={"look": "It's closed.", "use": "ink:open_door"},
    )

    assert hotspot.id == "door"
    assert hotspot.name == "Front Door"
    assert hotspot.name_key == "hotspot.door"
    assert hotspot.enabled is True
    assert hotspot.actions["use"] == "ink:open_door"
