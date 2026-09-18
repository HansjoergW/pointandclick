"""Interaction and hotspot event definitions."""

from dataclasses import dataclass


@dataclass(frozen=True, kw_only=True)
class HotspotInteractedEvent:
    """Emitted when player triggers an interaction on a scene hotspot."""

    hotspot_id: str
    action_name: str
