"""Layer visibility filters for scene editor elements and canvas rendering."""

from dataclasses import dataclass


@dataclass(slots=True, kw_only=True)
class LayerVisibility:
    """Encapsulates visibility flags for different scene layers in the editor."""

    show_background: bool = True
    show_foreground: bool = True
    show_walkbox: bool = True
    show_hotspots: bool = True
    show_grid: bool = True

    def toggle_background(self) -> bool:
        """Toggle background layer visibility.

        Returns:
            The new boolean visibility state.
        """
        self.show_background = not self.show_background
        return self.show_background

    def toggle_foreground(self) -> bool:
        """Toggle foreground layer visibility.

        Returns:
            The new boolean visibility state.
        """
        self.show_foreground = not self.show_foreground
        return self.show_foreground

    def toggle_walkbox(self) -> bool:
        """Toggle walkbox layer visibility.

        Returns:
            The new boolean visibility state.
        """
        self.show_walkbox = not self.show_walkbox
        return self.show_walkbox

    def toggle_hotspots(self) -> bool:
        """Toggle hotspots layer visibility.

        Returns:
            The new boolean visibility state.
        """
        self.show_hotspots = not self.show_hotspots
        return self.show_hotspots

    def toggle_grid(self) -> bool:
        """Toggle grid overlay visibility.

        Returns:
            The new boolean visibility state.
        """
        self.show_grid = not self.show_grid
        return self.show_grid

    def summary_string(self) -> str:
        """Return a compact status indicator string for the status bar.

        Returns:
            Formatted indicator string representing layer states.
        """
        bg = "B:ON" if self.show_background else "B:off"
        fg = "F:ON" if self.show_foreground else "F:off"
        wb = "W:ON" if self.show_walkbox else "W:off"
        hs = "H:ON" if self.show_hotspots else "H:off"
        gr = "G:ON" if self.show_grid else "G:off"
        return f"[{bg} {fg} {wb} {hs} {gr}]"
