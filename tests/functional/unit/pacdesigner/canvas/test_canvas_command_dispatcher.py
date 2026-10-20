"""Unit tests for CanvasCommandDispatcher."""

import pytest
from PySide6.QtCore import QPointF

from pacdesigner.canvas.canvas_command_dispatcher import CanvasCommandDispatcher
from pacdesigner.canvas.items.walkbox_item import VertexHandleItem
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.geometry import Point, Polygon


class MockConverter:
    """Mock coordinate converter with simple Y inversion."""

    def __init__(self, height: float = 1000.0) -> None:
        self.height = height

    def to_game_coords(self, *, x: float, y: float) -> tuple[float, float]:
        return x, self.height - y


def test_dispatcher_single_walkbox_vertex_commit(qapp: object) -> None:
    """Verify single walkbox vertex displacement creates MoveWalkboxVertexCommand."""
    ctx = DocumentContext()
    ctx.scene.player.walkbox = Polygon(vertices=[Point(x=100, y=100), Point(x=200, y=100), Point(x=200, y=200)])
    dispatcher = CanvasCommandDispatcher(context=ctx, converter=MockConverter())

    dispatcher.commit_walkbox_vertex(
        index=0,
        old_qt=(100.0, 900.0),
        new_qt=(110.0, 900.0),
        selected_handles=[],
    )
    assert ctx.undo_stack.count() == 1
    assert ctx.scene.player.walkbox.vertices[0].x == 110.0

    ctx.undo_stack.undo()
    assert ctx.scene.player.walkbox.vertices[0].x == 100.0


def test_dispatcher_single_hotspot_vertex_commit(qapp: object) -> None:
    """Verify single hotspot vertex displacement creates MoveHotspotVertexCommand."""
    ctx = DocumentContext()
    ctx.scene.hotspots.append(
        HotspotModel(
            id="hs_bench",
            name="Bench",
            walk_to=Point(x=0, y=0),
            polygon=Polygon(vertices=[Point(x=0, y=0), Point(x=50, y=0), Point(x=50, y=50)]),
            actions={},
        )
    )
    dispatcher = CanvasCommandDispatcher(context=ctx, converter=MockConverter())

    dispatcher.commit_hotspot_vertex(
        hotspot_id="hs_bench",
        index=1,
        old_qt=(50.0, 1000.0),
        new_qt=(60.0, 1000.0),
        selected_handles=[],
    )
    assert ctx.undo_stack.count() == 1
    assert ctx.scene.hotspots[0].polygon is not None
    assert ctx.scene.hotspots[0].polygon.vertices[1].x == 60.0

    ctx.undo_stack.undo()
    assert ctx.scene.hotspots[0].polygon is not None
    assert ctx.scene.hotspots[0].polygon.vertices[1].x == 50.0


def test_dispatcher_hotspot_polygon_commit(qapp: object) -> None:
    """Verify whole hotspot polygon translation creates MovePolygonCommand."""
    ctx = DocumentContext()
    ctx.scene.hotspots.append(
        HotspotModel(
            id="hs_bench",
            name="Bench",
            walk_to=Point(x=0, y=0),
            polygon=Polygon(vertices=[Point(x=0, y=0), Point(x=50, y=0)]),
            actions={},
        )
    )
    dispatcher = CanvasCommandDispatcher(context=ctx, converter=MockConverter())

    dispatcher.commit_hotspot_polygon(
        hotspot_id="hs_bench",
        old_qt=[(0.0, 1000.0), (50.0, 1000.0)],
        new_qt=[(10.0, 1000.0), (60.0, 1000.0)],
    )
    assert ctx.undo_stack.count() == 1
    assert ctx.scene.hotspots[0].polygon is not None
    assert ctx.scene.hotspots[0].polygon.vertices[0].x == 10.0
    assert ctx.scene.hotspots[0].polygon.vertices[1].x == 60.0

    ctx.undo_stack.undo()
    assert ctx.scene.hotspots[0].polygon is not None
    assert ctx.scene.hotspots[0].polygon.vertices[0].x == 0.0
    assert ctx.scene.hotspots[0].polygon.vertices[1].x == 50.0


@pytest.mark.feature("F-DSN-COMMAND-UNDO-001", hash="2f4aa")
@pytest.mark.constraint("F-DSN-COMMAND-UNDO-001-C-001", hash="e6219")
def test_dispatcher_multi_walkbox_vertices_commit(qapp: object) -> None:
    """Verify multiple moved walkbox handles create MoveMultipleVerticesCommand."""
    ctx = DocumentContext()
    ctx.scene.player.walkbox = Polygon(vertices=[Point(x=100, y=100), Point(x=200, y=100), Point(x=200, y=200)])
    dispatcher = CanvasCommandDispatcher(context=ctx, converter=MockConverter())

    h0 = VertexHandleItem(index=0, pos=QPointF(115.0, 900.0), on_moved=lambda *_: None)
    h1 = VertexHandleItem(index=1, pos=QPointF(205.0, 900.0), on_moved=lambda *_: None)
    h0._drag_start_pos = QPointF(110.0, 900.0)
    h1._drag_start_pos = QPointF(200.0, 900.0)

    dispatcher.commit_walkbox_vertex(
        index=0,
        old_qt=(110.0, 900.0),
        new_qt=(115.0, 900.0),
        selected_handles=[h0, h1],
    )

    assert ctx.undo_stack.count() == 1
    assert ctx.scene.player.walkbox.vertices[0].x == 115.0
    assert ctx.scene.player.walkbox.vertices[1].x == 205.0

    # Test atomic undo
    ctx.undo_stack.undo()
    assert ctx.scene.player.walkbox.vertices[0].x == 110.0
    assert ctx.scene.player.walkbox.vertices[1].x == 200.0


def test_dispatcher_multi_hotspot_vertices_commit(qapp: object) -> None:
    """Verify multiple moved hotspot handles create MoveMultipleVerticesCommand."""
    ctx = DocumentContext()
    ctx.scene.hotspots.append(
        HotspotModel(
            id="hs_bench",
            name="Bench",
            walk_to=Point(x=0, y=0),
            polygon=Polygon(vertices=[Point(x=10, y=10), Point(x=50, y=10), Point(x=50, y=50)]),
            actions={},
        )
    )
    dispatcher = CanvasCommandDispatcher(context=ctx, converter=MockConverter())

    h0 = VertexHandleItem(index=0, pos=QPointF(15.0, 990.0), on_moved=lambda *_: None)
    h1 = VertexHandleItem(index=1, pos=QPointF(55.0, 990.0), on_moved=lambda *_: None)
    h0.set_drag_start_pos(pos=QPointF(10.0, 990.0))
    h1.set_drag_start_pos(pos=QPointF(50.0, 990.0))

    dispatcher.commit_hotspot_vertex(
        hotspot_id="hs_bench",
        index=0,
        old_qt=(10.0, 990.0),
        new_qt=(15.0, 990.0),
        selected_handles=[h0, h1],
    )

    assert ctx.undo_stack.count() == 1
    assert ctx.scene.hotspots[0].polygon is not None
    assert ctx.scene.hotspots[0].polygon.vertices[0].x == 15.0
    assert ctx.scene.hotspots[0].polygon.vertices[1].x == 55.0

    # Test atomic undo
    ctx.undo_stack.undo()
    assert ctx.scene.hotspots[0].polygon is not None
    assert ctx.scene.hotspots[0].polygon.vertices[0].x == 10.0
    assert ctx.scene.hotspots[0].polygon.vertices[1].x == 50.0

    # Test redo
    ctx.undo_stack.redo()
    assert ctx.scene.hotspots[0].polygon is not None
    assert ctx.scene.hotspots[0].polygon.vertices[0].x == 15.0
    assert ctx.scene.hotspots[0].polygon.vertices[1].x == 55.0
