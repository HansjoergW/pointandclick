"""Unit tests for SpriteSheetAnimator protocol."""

from typing import Any

from pacframework.core.scene.entities_animator import SpriteSheetAnimator


def test_sprite_sheet_animator_protocol_conformance() -> None:
    class MockAnimator:
        frame_width: int = 64
        frame_height: int = 64

        def get_animation_textures(self, *, action: Any, direction: Any = None) -> list[Any]:
            return ["tex1", "tex2"]

        def get_idle_texture(self, *, direction: Any = None) -> Any:
            return "idle_tex"

    animator = MockAnimator()
    assert isinstance(animator, SpriteSheetAnimator)
    assert animator.frame_width == 64
    assert animator.get_animation_textures(action="walk") == ["tex1", "tex2"]
    assert animator.get_idle_texture() == "idle_tex"
