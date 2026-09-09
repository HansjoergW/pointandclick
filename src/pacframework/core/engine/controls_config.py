"""Input controls and keybindings configuration model."""

from pydantic import BaseModel, Field


class ControlsConfig(BaseModel):
    """Declarative keybinding configuration mapping logical action IDs to key strings."""

    keybindings: dict[str, str] = Field(
        default_factory=lambda: {
            "quick_save": "F5",
            "quick_load": "F9",
            "toggle_debug": "F3",
            "toggle_fullscreen": "F11",
            "toggle_pause": "P",
        },
        description="Map of logical action IDs to key names or combinations (e.g., 'F5', 'CTRL+S').",
    )
