"""Concrete canvas elements for the scene designer canvas."""

from pacdesigner.canvaspane.elements.background_element import BackgroundElement
from pacdesigner.canvaspane.elements.drawable_element import DrawableElement
from pacdesigner.canvaspane.elements.foreground_element import ForegroundElement
from pacdesigner.canvaspane.elements.hotspot_element import HotspotElement
from pacdesigner.canvaspane.elements.navigation_element import NavigationPointElement
from pacdesigner.canvaspane.elements.perspective_scaling import calculate_perspective_scale
from pacdesigner.canvaspane.elements.player_element import PlayerCharacterElement
from pacdesigner.canvaspane.elements.static_audio_emitter_element import StaticAudioEmitterElement
from pacdesigner.canvaspane.elements.walkbox_element import WalkboxConnectivityElement, WalkboxElement

__all__ = [
    "BackgroundElement",
    "DrawableElement",
    "ForegroundElement",
    "HotspotElement",
    "NavigationPointElement",
    "PlayerCharacterElement",
    "StaticAudioEmitterElement",
    "WalkboxConnectivityElement",
    "WalkboxElement",
    "calculate_perspective_scale",
]
