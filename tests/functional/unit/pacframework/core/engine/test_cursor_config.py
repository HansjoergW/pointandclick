"""Unit tests for core.engine.cursor_config CursorConfig and CursorAssetConfig."""

import pytest
from pydantic import ValidationError

from pacframework.core.engine.cursor_config import CursorAssetConfig, CursorConfig


@pytest.mark.feature("F-FW-ENGINE-BOOTSTRAP-001", hash="f4f20")
@pytest.mark.constraint("F-FW-ENGINE-BOOTSTRAP-001-C-006", hash="00234")
def test_cursor_config_defaults() -> None:
    """Verify CursorConfig defaults when no fields are specified."""
    cfg = CursorConfig()
    assert cfg.enabled is True
    assert cfg.show_hover_tooltip is True
    assert cfg.show_verb_hints is True
    assert cfg.assets == {}


@pytest.mark.feature("F-FW-ENGINE-BOOTSTRAP-001", hash="f4f20")
@pytest.mark.constraint("F-FW-ENGINE-BOOTSTRAP-001-C-006", hash="00234")
def test_cursor_asset_config_and_validation() -> None:
    """Verify CursorAssetConfig pivot_offset defaults, custom assets, and key validation."""
    asset = CursorAssetConfig(image="shared/ui/cursor_look.png", pivot_offset=(8, 12))
    assert asset.image == "shared/ui/cursor_look.png"
    assert asset.pivot_offset == (8, 12)

    default_pivot = CursorAssetConfig(image="shared/ui/cursor_default.png")
    assert default_pivot.pivot_offset == (0, 0)

    cfg = CursorConfig(
        enabled=True,
        show_hover_tooltip=False,
        show_verb_hints=False,
        assets={
            "default": default_pivot,
            "look": asset,
            "exit": CursorAssetConfig(image="shared/ui/cursor_exit.png", pivot_offset=(16, 16)),
        },
    )
    assert set(cfg.assets.keys()) == {"default", "look", "exit"}
    assert cfg.show_hover_tooltip is False
    assert cfg.show_verb_hints is False

    with pytest.raises(ValidationError):
        CursorAssetConfig(image="")

    with pytest.raises(ValidationError):
        CursorAssetConfig.model_validate({"image": "shared/ui/c.png", "pivot_offset": (1.5, 2)})

    with pytest.raises(ValidationError):
        CursorConfig.model_validate({"assets": {"unknown_verb": {"image": "shared/ui/c.png"}}})
