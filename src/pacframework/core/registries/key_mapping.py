"""Key mapping tables, modifier bitmasks, and chord string parsing for input actions."""

from __future__ import annotations

from dataclasses import dataclass

# Standard modifier masks (engine-agnostic bitmasks matching pyglet/arcade conventions)
MOD_SHIFT: int = 1 << 0
MOD_CTRL: int = 1 << 1
MOD_ALT: int = 1 << 2


# Standard ASCII / Function key mapping dictionary (lowercase names to symbols)
_KEY_NAME_MAP: dict[str, int] = {
    # Function keys
    "f1": 65470,
    "f2": 65471,
    "f3": 65472,
    "f4": 65473,
    "f5": 65474,
    "f6": 65475,
    "f7": 65476,
    "f8": 65477,
    "f9": 65478,
    "f10": 65479,
    "f11": 65480,
    "f12": 65481,
    # Navigation & control keys
    "escape": 65307,
    "esc": 65307,
    "tab": 65289,
    "enter": 65293,
    "return": 65293,
    "space": 32,
    "backspace": 65288,
    "delete": 65535,
    "home": 65360,
    "end": 65367,
    "pageup": 65365,
    "pagedown": 65366,
    # Arrows
    "up": 65362,
    "down": 65364,
    "left": 65361,
    "right": 65363,
}

# Fill standard ASCII letters and numbers (a-z -> ord('a'), 0-9 -> ord('0'))
for _c in "abcdefghijklmnopqrstuvwxyz0123456789":
    _KEY_NAME_MAP[_c] = ord(_c)


@dataclass(frozen=True, kw_only=True)
class KeyBinding:
    """Represents a key combination (symbol + modifier mask)."""

    symbol: int
    modifiers: int = 0

    @classmethod
    def from_str(cls, *, value: str) -> KeyBinding:
        """Parse key binding from string (e.g. 'ctrl+s', 'f5', 'shift+alt+f1').

        Args:
            value: The string representation of the keybinding.

        Returns:
            A new KeyBinding instance.

        Raises:
            ValueError: If the key expression cannot be resolved or contains multiple symbols.
        """
        parts = [p.strip().lower() for p in value.split("+") if p.strip()]
        if not parts:
            raise ValueError(f"Empty key binding string: {value!r}")

        mod_mask = 0
        key_symbol: int | None = None

        for part in parts:
            if part in ("ctrl", "control"):
                mod_mask |= MOD_CTRL
            elif part == "shift":
                mod_mask |= MOD_SHIFT
            elif part == "alt":
                mod_mask |= MOD_ALT
            else:
                if key_symbol is not None:
                    raise ValueError(f"Multiple key symbols specified in binding: {value!r}")
                if len(part) == 1 and part.isprintable():
                    key_symbol = ord(part)
                elif part in _KEY_NAME_MAP:
                    key_symbol = _KEY_NAME_MAP[part]
                else:
                    raise ValueError(f"Unknown key name '{part}' in binding '{value}'")

        if key_symbol is None:
            raise ValueError(f"No key symbol specified in binding: {value!r}")

        return cls(symbol=key_symbol, modifiers=mod_mask)


__all__ = [
    "MOD_ALT",
    "MOD_CTRL",
    "MOD_SHIFT",
    "KeyBinding",
]
