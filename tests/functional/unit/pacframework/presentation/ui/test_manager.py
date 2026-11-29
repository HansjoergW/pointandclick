"""Unit tests for PriorityUIManager and UIElementProtocol in pacframework.presentation.ui."""

import arcade
import pytest

from pacframework.presentation.ui.manager import PriorityUIManager
from pacframework.presentation.ui.protocols import UIElementProtocol


class MockUIElement(UIElementProtocol):
    """Mock implementation of UIElementProtocol for unit testing."""

    def __init__(
        self,
        *,
        priority: int = 100,
        is_modal: bool = False,
        is_visible: bool = True,
        pauses_gameplay: bool = False,
    ) -> None:
        self._priority = priority
        self._is_modal = is_modal
        self._is_visible = is_visible
        self._pauses_gameplay = pauses_gameplay
        self.draw_count = 0
        self.update_count = 0
        self.mouse_presses: list[tuple[float, float, int, int]] = []
        self.mouse_releases: list[tuple[float, float, int, int]] = []
        self.mouse_motions: list[tuple[float, float, float, float]] = []
        self.key_presses: list[tuple[int, int]] = []
        self.consumes_mouse_press = False
        self.consumes_key_press = False

    @property
    def priority(self) -> int:
        return self._priority

    @priority.setter
    def priority(self, value: int) -> None:
        self._priority = value

    @property
    def is_visible(self) -> bool:
        return self._is_visible

    @is_visible.setter
    def is_visible(self, value: bool) -> None:
        self._is_visible = value

    @property
    def is_modal(self) -> bool:
        return self._is_modal

    @is_modal.setter
    def is_modal(self, value: bool) -> None:
        self._is_modal = value

    @property
    def pauses_gameplay(self) -> bool:
        return self._pauses_gameplay

    @pauses_gameplay.setter
    def pauses_gameplay(self, value: bool) -> None:
        self._pauses_gameplay = value

    def update(self, *, delta_time: float) -> None:
        self.update_count += 1

    def on_draw(self) -> None:
        self.draw_count += 1

    def on_mouse_press(self, *, x: float, y: float, button: int, modifiers: int) -> bool:
        self.mouse_presses.append((x, y, button, modifiers))
        return self.consumes_mouse_press

    def on_mouse_release(self, *, x: float, y: float, button: int, modifiers: int) -> bool:
        self.mouse_releases.append((x, y, button, modifiers))
        return self.consumes_mouse_press

    def on_mouse_motion(self, *, x: float, y: float, dx: float, dy: float) -> bool:
        self.mouse_motions.append((x, y, dx, dy))
        return self.consumes_mouse_press

    def on_key_press(self, *, symbol: int, modifiers: int) -> bool:
        self.key_presses.append((symbol, modifiers))
        return self.consumes_key_press


class TestPriorityUIManager:
    """Tests for PriorityUIManager registration, Z-ordering, modal stack, and dispatching."""

    @pytest.mark.feature("F-FW-UI-HUD-001", hash="c4c4e")
    @pytest.mark.constraint("F-FW-UI-HUD-001-C-001", hash="f577d")
    def test_registration_and_priority_sorting(self) -> None:
        """Verify elements are kept sorted by priority."""
        mgr = PriorityUIManager()
        el_low = MockUIElement(priority=50)
        el_high = MockUIElement(priority=500)
        el_mid = MockUIElement(priority=200)

        mgr.register_element(element=el_high)
        mgr.register_element(element=el_low)
        mgr.register_element(element=el_mid)

        assert mgr.elements == [el_low, el_mid, el_high]

        # Duplicate registration is ignored
        mgr.register_element(element=el_mid)
        assert len(mgr.elements) == 3

        # Unregister element
        mgr.unregister_element(element=el_mid)
        assert mgr.elements == [el_low, el_high]

    @pytest.mark.constraint("F-FW-UI-HUD-001-C-002", hash="f4344")
    def test_draw_draws_visible_elements_in_ascending_priority(self) -> None:
        """Verify draw orders from bottom (lowest priority) to top (highest priority)."""
        mgr = PriorityUIManager()
        el_low = MockUIElement(priority=10)
        el_hidden = MockUIElement(priority=50, is_visible=False)
        el_high = MockUIElement(priority=100)

        mgr.register_element(element=el_high)
        mgr.register_element(element=el_hidden)
        mgr.register_element(element=el_low)

        mgr.draw()

        assert el_low.draw_count == 1
        assert el_high.draw_count == 1
        assert el_hidden.draw_count == 0

    def test_update_calls_visible_elements(self) -> None:
        """Verify update ticks visible elements only."""
        mgr = PriorityUIManager()
        el_vis = MockUIElement(priority=10, is_visible=True)
        el_invis = MockUIElement(priority=20, is_visible=False)

        mgr.register_element(element=el_vis)
        mgr.register_element(element=el_invis)

        mgr.update(delta_time=0.016)

        assert el_vis.update_count == 1
        assert el_invis.update_count == 0

    @pytest.mark.constraint("F-FW-UI-HUD-001-C-003", hash="64370")
    def test_mouse_press_dispatch_descending_priority(self) -> None:
        """Verify mouse press is dispatched from highest to lowest priority, stopping on consumed."""
        mgr = PriorityUIManager()
        el_low = MockUIElement(priority=100)
        el_high = MockUIElement(priority=200)
        el_high.consumes_mouse_press = True

        mgr.register_element(element=el_low)
        mgr.register_element(element=el_high)

        handled = mgr.dispatch_mouse_press(x=10.0, y=20.0, button=arcade.MOUSE_BUTTON_LEFT, modifiers=0)

        assert handled is True
        assert len(el_high.mouse_presses) == 1
        assert len(el_low.mouse_presses) == 0  # Low priority was never reached because high consumed it

    def test_mouse_press_falls_through_when_unconsumed(self) -> None:
        """Verify mouse press falls through when higher priority elements return False."""
        mgr = PriorityUIManager()
        el_low = MockUIElement(priority=100)
        el_high = MockUIElement(priority=200)
        el_high.consumes_mouse_press = False
        el_low.consumes_mouse_press = True

        mgr.register_element(element=el_low)
        mgr.register_element(element=el_high)

        handled = mgr.dispatch_mouse_press(x=10.0, y=20.0, button=arcade.MOUSE_BUTTON_LEFT, modifiers=0)

        assert handled is True
        assert len(el_high.mouse_presses) == 1
        assert len(el_low.mouse_presses) == 1

    @pytest.mark.feature("F-FW-UI-HUD-002", hash="b13bc")
    @pytest.mark.constraint("F-FW-UI-HUD-002-C-001", hash="14580")
    def test_modal_focus_stack_captures_all_events(self) -> None:
        """Verify active modal captures mouse and keyboard events and blocks underlying elements."""
        mgr = PriorityUIManager()
        el_bg = MockUIElement(priority=100)
        modal_dialog = MockUIElement(priority=1000, is_modal=True, is_visible=True)

        mgr.register_element(element=el_bg)
        assert mgr.has_active_modal() is False

        mgr.push_modal(modal=modal_dialog)
        assert mgr.has_active_modal() is True
        assert mgr.get_top_modal() is modal_dialog

        # Mouse press should go exclusively to modal
        handled = mgr.dispatch_mouse_press(x=50.0, y=50.0, button=arcade.MOUSE_BUTTON_LEFT, modifiers=0)
        assert handled is True
        assert len(modal_dialog.mouse_presses) == 1
        assert len(el_bg.mouse_presses) == 0

        # Mouse motion should go exclusively to modal
        mgr.dispatch_mouse_motion(x=55.0, y=55.0, dx=5.0, dy=5.0)
        assert len(modal_dialog.mouse_motions) == 1
        assert len(el_bg.mouse_motions) == 0

        # Key press should go exclusively to modal
        modal_dialog.consumes_key_press = True
        key_handled = mgr.dispatch_key_press(symbol=arcade.key.ESCAPE, modifiers=0)
        assert key_handled is True
        assert len(modal_dialog.key_presses) == 1
        assert len(el_bg.key_presses) == 0

        # Popping modal restores normal dispatch
        popped = mgr.pop_modal()
        assert popped is modal_dialog
        modal_dialog.is_visible = False
        assert mgr.has_active_modal() is False

    def test_has_gameplay_pausing_modal(self) -> None:
        """Verify has_gameplay_pausing_modal distinguishes narrative vs system modals."""
        mgr = PriorityUIManager()
        narrative_modal = MockUIElement(priority=500, is_modal=True, is_visible=True, pauses_gameplay=False)
        system_modal = MockUIElement(priority=1000, is_modal=True, is_visible=True, pauses_gameplay=True)

        mgr.register_element(element=narrative_modal)
        assert mgr.has_active_modal() is True
        assert mgr.has_gameplay_pausing_modal() is False

        mgr.push_modal(modal=system_modal)
        assert mgr.has_active_modal() is True
        assert mgr.has_gameplay_pausing_modal() is True

        mgr.pop_modal()
        system_modal.is_visible = False
        assert mgr.has_active_modal() is True
        assert mgr.has_gameplay_pausing_modal() is False

        narrative_modal.is_visible = False
        assert mgr.has_active_modal() is False
        assert mgr.has_gameplay_pausing_modal() is False
