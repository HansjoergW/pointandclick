"""Base canvas panes implementing the CanvasPane protocol."""

from pacdesigner.canvaspane.panes.editor_pane import EditorPane
from pacdesigner.canvaspane.panes.game_pane import GamePane
from pacdesigner.canvaspane.panes.guide_pane import GuidePane

__all__ = ["EditorPane", "GamePane", "GuidePane"]
