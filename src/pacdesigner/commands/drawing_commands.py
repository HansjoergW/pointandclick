"""Reversible commands for scene drawing manipulations."""

from typing import TYPE_CHECKING, override

from pacdesigner.commands.base_command import BaseCommand

if TYPE_CHECKING:
    from pacdesigner.state.document_context import DocumentContext


class MoveDrawingCommand(BaseCommand):
    """Reversible command translating a drawing's drawbox coordinates."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        drawing_id: str,
        delta_x: float,
        delta_y: float,
        text: str = "Move Drawing",
    ) -> None:
        """Initialize MoveDrawingCommand.

        Args:
            context: Reference to DocumentContext.
            drawing_id: Identifier of the target drawing.
            delta_x: Horizontal shift in game units.
            delta_y: Vertical shift in game units.
            text: Human-readable command description.
        """
        super().__init__(context=context, text=text)
        self._drawing_id: str = drawing_id
        self._delta_x: float = float(delta_x)
        self._delta_y: float = float(delta_y)

    @override
    def redo(self) -> None:
        """Apply the translation delta to the target drawing."""
        self._context.move_drawing(
            drawing_id=self._drawing_id,
            delta_x=self._delta_x,
            delta_y=self._delta_y,
        )

    @override
    def undo(self) -> None:
        """Revert the translation delta on the target drawing."""
        self._context.move_drawing(
            drawing_id=self._drawing_id,
            delta_x=-self._delta_x,
            delta_y=-self._delta_y,
        )
