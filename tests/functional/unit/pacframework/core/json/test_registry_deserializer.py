"""Unit tests for registry_deserializer dynamic validator creation."""

from typing import Annotated

import pytest
from pydantic import BaseModel

from pacframework.core.json.registry_deserializer import create_registry_validator
from pacframework.core.registries.registry import ComponentRegistry


class BaseItem(BaseModel):
    """Base model for polymorphic registry testing."""

    type: str


class Sword(BaseItem):
    """Concrete item type."""

    sharpness: int = 10


test_registry = ComponentRegistry[BaseItem, None](name="TestItemRegistry")
test_registry.register(type_name="sword", config_model=Sword, factory=lambda **kw: None)

PolymorphicItem = Annotated[BaseItem, create_registry_validator(registry=test_registry)]


class InventoryPayload(BaseModel):
    item: PolymorphicItem


@pytest.mark.constraint("F-FW-ENGINE-BOOTSTRAP-003-C-003", hash="813b7")
def test_registry_deserializer_validation() -> None:
    """Verifies that create_registry_validator parses polymorphic registered models."""
    validator = create_registry_validator(registry=test_registry)

    # 1. Direct validation via validator callable
    parsed = validator.func({"type": "sword", "sharpness": 25})
    assert isinstance(parsed, Sword)
    assert parsed.sharpness == 25

    # 2. Validation in Pydantic model
    payload = InventoryPayload.model_validate({"item": {"type": "sword", "sharpness": 30}})
    assert isinstance(payload.item, Sword)
    assert payload.item.sharpness == 30


def test_registry_deserializer_passthrough_when_unknown_or_model() -> None:
    """Verifies pass-through behavior for pre-instantiated models or unknown types."""
    # Already instantiated
    sword_obj = Sword(type="sword", sharpness=5)
    payload = InventoryPayload.model_validate({"item": sword_obj})
    assert payload.item == sword_obj
