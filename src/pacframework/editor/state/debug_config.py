"""Configuration dataclass for debug simulation runs within the visual editor."""

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True, kw_only=True)
class DebugLaunchConfig:
    """Configures the initial state injected into a SceneDebugView simulation run."""

    spawn_point: tuple[float, float] | None = None
    initial_items: list[str] = field(default_factory=list)
    active_item: str | None = None
    story_flags: dict[str, Any] = field(default_factory=dict)
