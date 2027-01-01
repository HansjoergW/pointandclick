"""Interaction and hotspot event definitions."""

from dataclasses import dataclass

from pacframework.core.scene.models import HotspotModel


@dataclass(frozen=True, kw_only=True)
class HotspotInteractedEvent:
    """Emitted when player triggers an interaction on a scene hotspot."""

    hotspot_id: str
    action_name: str


@dataclass(frozen=True, kw_only=True)
class HotspotClickedEvent:
    """Emitted when player clicks a hotspot or reaches its interaction waypoint."""

    hotspot: HotspotModel
    selected_item_id: str | None = None
    verb: str | None = None
