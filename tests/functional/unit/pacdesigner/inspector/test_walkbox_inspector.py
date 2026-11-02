"""Unit tests for WalkboxInspector."""

from pacdesigner.inspector.walkbox_inspector import WalkboxInspector
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.geometry import Point, Polygon


def test_walkbox_inspector_initialization_and_refresh(qapp: object) -> None:
    """Verify WalkboxInspector initializes, displays vertex count, and refreshes."""
    ctx = DocumentContext()
    ctx.scene.player.walkbox = Polygon(
        vertices=[
            Point(x=0.0, y=0.0),
            Point(x=50.0, y=0.0),
            Point(x=50.0, y=50.0),
            Point(x=0.0, y=50.0),
        ]
    )
    inspector = WalkboxInspector(context=ctx)

    assert "Total Vertices: 4" in inspector._info_label.text()
    assert len(inspector.coordinate_list._row_widgets) == 4
    assert len(inspector._spinners) == 4

    # Empty walkbox
    ctx.scene.player.walkbox = None
    inspector.refresh()
    assert "Total Vertices: 0" in inspector._info_label.text()

