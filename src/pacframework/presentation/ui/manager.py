"""Priority UI Manager — Manages presentation layer UI elements, Z-ordering, and modal focus."""

import logging
from typing import TypeVar

from pacframework.exceptions import UIComponentNotFoundError
from pacframework.presentation.ui.protocols import UIElementProtocol

logger = logging.getLogger(__name__)

T = TypeVar("T")


class PriorityUIManager:
    """Manages UI elements, Z-order layering, modal focus stack, and input dispatching."""

    def __init__(self) -> None:
        """Initialize an empty PriorityUIManager."""
        self._elements: list[UIElementProtocol] = []
        self._modal_stack: list[UIElementProtocol] = []

    @property
    def elements(self) -> list[UIElementProtocol]:
        """Return list of all registered UI elements."""
        return list(self._elements)

    @property
    def modal_stack(self) -> list[UIElementProtocol]:
        """Return active modal focus stack."""
        return list(self._modal_stack)

    def register_element(self, *, element: UIElementProtocol) -> None:
        """Register a UI element into the manager.

        Args:
            element: UIElementProtocol instance to register.
        """
        if element not in self._elements:
            self._elements.append(element)
            self._elements.sort(key=lambda el: el.priority)
            logger.debug("Registered UI element %s with priority %d", type(element).__name__, element.priority)

    def get_element_by_type(self, *, element_type: type[T]) -> T | None:
        """Find the first registered UI element matching the given type.

        Args:
            element_type: Target class or protocol type.

        Returns:
            Matching element or None.
        """
        for element in self._elements:
            if isinstance(element, element_type):
                return element
        return None

    def require_element_by_type(self, *, element_type: type[T]) -> T:
        """Find the registered UI element matching the given type or raise an error.

        Args:
            element_type: Target class or protocol type.

        Returns:
            The registered matching element.

        Raises:
            UIComponentNotFoundError: If no matching element is registered.
        """
        element = self.get_element_by_type(element_type=element_type)
        if element is None:
            raise UIComponentNotFoundError(element_type_name=element_type.__name__)
        return element

    def unregister_element(self, *, element: UIElementProtocol) -> None:
        """Unregister a UI element from the manager.

        Args:
            element: UIElementProtocol instance to remove.
        """
        if element in self._elements:
            self._elements.remove(element)
        if element in self._modal_stack:
            self._modal_stack.remove(element)
            logger.debug("Unregistered UI element %s", type(element).__name__)

    def push_modal(self, *, modal: UIElementProtocol) -> None:
        """Push a modal dialog onto the focus stack.

        Args:
            modal: Modal UI element capturing focus.
        """
        if modal not in self._elements:
            self.register_element(element=modal)
        if modal not in self._modal_stack:
            self._modal_stack.append(modal)
            logger.debug("Pushed modal %s onto focus stack (depth=%d)", type(modal).__name__, len(self._modal_stack))

    def pop_modal(self) -> UIElementProtocol | None:
        """Pop the top modal dialog from the focus stack.

        Returns:
            The popped UI element or None if stack was empty.
        """
        if not self._modal_stack:
            return None
        popped = self._modal_stack.pop()
        logger.debug("Popped modal %s from focus stack (remaining=%d)", type(popped).__name__, len(self._modal_stack))
        return popped

    def has_active_modal(self) -> bool:
        """Return True if any modal dialog is currently active/visible.

        Returns:
            True if modal stack has visible modals or registered visible modal elements exist.
        """
        # 1. Active modal on stack
        if any(modal.is_visible for modal in reversed(self._modal_stack)):
            return True
        # 2. Check registered elements flagged as modal and visible
        return any(element.is_modal and element.is_visible for element in self._elements)

    def has_gameplay_pausing_modal(self) -> bool:
        """Return True if any currently active/visible modal element pauses gameplay updates.

        Returns:
            True if any visible modal element on stack or in registry has pauses_gameplay set to True.
        """
        # 1. Active modal on stack flagged as gameplay-pausing
        if any(modal.pauses_gameplay and modal.is_visible for modal in reversed(self._modal_stack)):
            return True
        # 2. Check registered visible modal elements flagged as gameplay-pausing
        return any(element.pauses_gameplay and element.is_modal and element.is_visible for element in self._elements)

    def get_top_modal(self) -> UIElementProtocol | None:
        """Retrieve top active/visible modal element if present.

        Returns:
            The top active modal element or None.
        """
        for modal in reversed(self._modal_stack):
            if modal.is_visible:
                return modal
        for element in reversed(self._elements):
            if element.is_modal and element.is_visible:
                return element
        return None

    def update(self, *, delta_time: float) -> None:
        """Update registered UI elements.

        Args:
            delta_time: Elapsed frame time in seconds.
        """
        # If modal is active, update active modal and other elements
        for element in self._elements:
            if element.is_visible:
                element.update(delta_time=delta_time)

    def draw(self) -> None:
        """Draw all visible UI elements ordered by priority (ascending, bottom to top)."""
        # Sort elements ascending by priority so higher priority is drawn over lower
        sorted_elements = sorted(self._elements, key=lambda el: el.priority)
        for element in sorted_elements:
            if element.is_visible:
                element.on_draw()

    def dispatch_mouse_press(self, *, x: float, y: float, button: int, modifiers: int) -> bool:
        """Dispatch mouse press from top priority to bottom.

        Args:
            x: Virtual GUI X coordinate.
            y: Virtual GUI Y coordinate.
            button: Mouse button identifier.
            modifiers: Active modifier bit flags.

        Returns:
            True if event was consumed/handled by a UI element.
        """
        top_modal = self.get_top_modal()
        if top_modal is not None:
            # Modal captures all clicks; underlying layers are blocked
            top_modal.on_mouse_press(x=x, y=y, button=button, modifiers=modifiers)
            return True

        # Sort descending by priority so highest priority handles input first
        sorted_elements = sorted(self._elements, key=lambda el: el.priority, reverse=True)
        for element in sorted_elements:
            if element.is_visible:
                handled = element.on_mouse_press(x=x, y=y, button=button, modifiers=modifiers)
                if handled:
                    return True
        return False

    def dispatch_mouse_release(self, *, x: float, y: float, button: int, modifiers: int) -> bool:
        """Dispatch mouse release from top priority to bottom.

        Args:
            x: Virtual GUI X coordinate.
            y: Virtual GUI Y coordinate.
            button: Mouse button identifier.
            modifiers: Active modifier bit flags.

        Returns:
            True if event was consumed/handled by a UI element.
        """
        top_modal = self.get_top_modal()
        if top_modal is not None:
            top_modal.on_mouse_release(x=x, y=y, button=button, modifiers=modifiers)
            return True

        sorted_elements = sorted(self._elements, key=lambda el: el.priority, reverse=True)
        for element in sorted_elements:
            if element.is_visible:
                handled = element.on_mouse_release(x=x, y=y, button=button, modifiers=modifiers)
                if handled:
                    return True
        return False

    def dispatch_mouse_motion(self, *, x: float, y: float, dx: float, dy: float) -> bool:
        """Dispatch mouse motion from top priority to bottom.

        Args:
            x: Virtual GUI X coordinate.
            y: Virtual GUI Y coordinate.
            dx: Movement delta along horizontal axis.
            dy: Movement delta along vertical axis.

        Returns:
            True if event was consumed/handled by a UI element.
        """
        top_modal = self.get_top_modal()
        if top_modal is not None:
            top_modal.on_mouse_motion(x=x, y=y, dx=dx, dy=dy)
            return True

        handled_any = False
        sorted_elements = sorted(self._elements, key=lambda el: el.priority, reverse=True)
        for element in sorted_elements:
            if element.is_visible:
                handled = element.on_mouse_motion(x=x, y=y, dx=dx, dy=dy)
                if handled:
                    handled_any = True
        return handled_any

    def dispatch_key_press(self, *, symbol: int, modifiers: int) -> bool:
        """Dispatch key press to active modal or top priority UI elements.

        Args:
            symbol: Pressed keycode.
            modifiers: Active modifier bit flags.

        Returns:
            True if event was consumed/handled by a UI element.
        """
        top_modal = self.get_top_modal()
        if top_modal is not None:
            # Active modal gets key press; blocks background
            return top_modal.on_key_press(symbol=symbol, modifiers=modifiers)

        sorted_elements = sorted(self._elements, key=lambda el: el.priority, reverse=True)
        for element in sorted_elements:
            if element.is_visible:
                handled = element.on_key_press(symbol=symbol, modifiers=modifiers)
                if handled:
                    return True
        return False
