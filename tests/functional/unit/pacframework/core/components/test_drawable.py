from pydantic import BaseModel

from pacframework.core.components.drawable import drawable_registry, register_drawable
from pacframework.core.navigation.geometry import Drawable


class DummyConfig(BaseModel):
    name: str = "dummy"


class DummyDrawable(Drawable):
    def draw(self) -> None:
        pass

    def get_ground_pivot(self) -> float:
        return 0.0


def test_register_drawable():
    @register_drawable(type_name="test_dummy", config_model=DummyConfig)
    class DummyItem(DummyDrawable):
        pass

    assert drawable_registry.has(type_name="test_dummy")
    assert drawable_registry.get_config_model(type_name="test_dummy") == DummyConfig
