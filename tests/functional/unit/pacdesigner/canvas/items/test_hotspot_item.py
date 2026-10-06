"""Unit tests for HotspotGraphicsItem."""

from PySide6.QtCore import QPointF

from pacdesigner.canvas.items.hotspot_item import HotspotGraphicsItem


def test_hotspot_graphics_item_interaction(qapp: object) -> None:
    """Verify HotspotGraphicsItem properties and selection/movement callbacks."""
    selected_ids: list[str] = []
    changed_coords: list[tuple[str, list[tuple[float, float]]]] = []

    item = HotspotGraphicsItem(
        hotspot_id="door_exit",
        name="Exit Door",
        polygon=[(10.0, 10.0), (50.0, 10.0), (50.0, 80.0), (10.0, 80.0)],
        on_selected=lambda h_id: selected_ids.append(h_id),
        on_polygon_changed=lambda h_id, coords: changed_coords.append((h_id, coords)),
    )

    assert item.hotspot_id == "door_exit"

    # Selection
    item.setSelected(True)
    assert "door_exit" in selected_ids

    # Pos change
    item.setPos(QPointF(5.0, 5.0))
    # Coordinates in changed_coords should reflect offset
    assert len(changed_coords) > 0
    assert changed_coords[-1][0] == "door_exit"
    assert changed_coords[-1][1][0] == (15.0, 15.0)
