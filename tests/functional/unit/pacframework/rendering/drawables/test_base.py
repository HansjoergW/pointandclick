from pacframework.core.navigation.geometry import Drawable
from pacframework.rendering.drawables.base import BaseDrawable


class CustomDrawable(BaseDrawable):
    def draw(self) -> None:
        pass

    def get_ground_pivot(self) -> int:
        return 10


def test_base_drawable():
    drawable = CustomDrawable()
    assert isinstance(drawable, Drawable)
    assert isinstance(drawable, BaseDrawable)
    drawable.update(delta_time=0.1)
    drawable.ensure_entity()
    assert drawable.position is None
    assert drawable.get_ground_pivot() == 10
