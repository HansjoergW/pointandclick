"""Unit tests for InventorySlotLayout."""

from pacframework.core.navigation.geometry import Point
from pacframework.presentation.ui.inventory_layout import InventorySlotLayout


class TestInventorySlotLayout:
    """Test suite for inventory slot layout calculations."""

    def test_get_slot_x(self):
        layout = InventorySlotLayout(bar_height=45, slot_width=110, start_x=90, slot_gap=8)
        assert layout.get_slot_x(index=0) == 90
        assert layout.get_slot_x(index=1) == 90 + 118
        assert layout.get_slot_x(index=2) == 90 + 236

    def test_get_slot_rect(self):
        layout = InventorySlotLayout(bar_height=50, slot_width=100, start_x=50, slot_gap=10)
        rect = layout.get_slot_rect(index=0)
        assert rect.left == 50
        assert rect.bottom == 5
        assert rect.width == 100
        assert rect.height == 40

    def test_hit_test(self):
        layout = InventorySlotLayout(bar_height=45, slot_width=100, start_x=50, slot_gap=10)
        items = ["item_a", "item_b", "item_c"]

        # Inside slot 0 [50..150]
        assert layout.hit_test(position=Point(x=60.0, y=20.0), items=items) == "item_a"
        # Inside slot 1 [160..260]
        assert layout.hit_test(position=Point(x=200.0, y=20.0), items=items) == "item_b"
        # Gap between slots [151..159]
        assert layout.hit_test(position=Point(x=155.0, y=20.0), items=items) is None
        # Outside bar vertically (y > 45 or y < 0)
        assert layout.hit_test(position=Point(x=60.0, y=50.0), items=items) is None
        assert layout.hit_test(position=Point(x=60.0, y=-5.0), items=items) is None
