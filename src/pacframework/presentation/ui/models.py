"""Declarative models and data structures for presentation UI."""

from collections.abc import Callable
from dataclasses import dataclass


@dataclass
class MenuAction:
    """Represents a configurable action item in a menu UI overlay."""

    id: str
    label: str
    callback: Callable[[], None]
    enabled_if: Callable[[], bool] | None = None
