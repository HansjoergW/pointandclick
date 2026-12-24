"""Reusable numeric spinboxes for Scene Designer inspectors.

Provides ``InspectorSpinBox`` and ``InspectorDoubleSpinBox`` with:
- ``keyboardTracking`` disabled by default so manual keyboard input commits on
  Enter, Tab, or focus-out without mid-typing canvas refreshes or cursor jumps,
  while spinner arrows and wheel remain immediate.
- Permissive intermediate validation allowing ``Backspace``/``Delete`` clearing,
  leading minus signs, trailing decimal separators, and temporarily exceeding
  configured decimal places while editing.
- Dual decimal separator support (both ``.`` and ``,``) with canonical ``.``
  display formatting via ``QLocale.c()``.
"""

from __future__ import annotations

import math

from PySide6.QtCore import QLocale
from PySide6.QtGui import QValidator
from PySide6.QtWidgets import QAbstractSpinBox, QDoubleSpinBox, QSpinBox, QWidget


def _build_canonical_locale() -> QLocale:
    """Return C locale without thousands group separators."""
    locale = QLocale.c()
    locale.setNumberOptions(QLocale.NumberOption.OmitGroupSeparator)
    return locale


def _strip_affixes(*, text: str, prefix: str, suffix: str) -> str:
    """Strip optional spinbox prefix, suffix, and surrounding whitespace."""
    cleaned = text.strip()
    if prefix and cleaned.startswith(prefix):
        cleaned = cleaned[len(prefix) :]
    if suffix and cleaned.endswith(suffix):
        cleaned = cleaned[: -len(suffix)]
    return cleaned.strip()


def _normalize_decimal_text(*, text: str) -> str:
    """Normalize decimal input by stripping whitespace and mapping ',' to '.'."""
    return text.strip().replace(",", ".")


def _classify_double_syntax(*, core: str, allow_negative: bool) -> tuple[QValidator.State | None, str]:
    """Check sign and intermediate decimal tokens, returning unsigned text if further parsing is needed."""
    if core in ("", "."):
        return QValidator.State.Intermediate, ""
    if core in ("-", "-."):
        return (QValidator.State.Intermediate if allow_negative else QValidator.State.Invalid), ""
    if core.startswith("-"):
        if not allow_negative:
            return QValidator.State.Invalid, ""
        return None, core[1:]
    return None, core


def _classify_double_value(
    *,
    core: str,
    unsigned: str,
    minimum: float,
    maximum: float,
    decimals: int,
) -> QValidator.State:
    """Validate decimal parts, finiteness, fractional precision, and numeric bounds."""
    parts = unsigned.split(".")
    if len(parts) > 2:
        return QValidator.State.Invalid
    int_part = parts[0]
    frac_part = parts[1] if len(parts) == 2 else ""
    if (int_part and not int_part.isdigit()) or (frac_part and not frac_part.isdigit()):
        return QValidator.State.Invalid
    if not int_part and not frac_part:
        return QValidator.State.Intermediate

    try:
        parsed = float(core)
    except ValueError:
        return QValidator.State.Invalid
    if not math.isfinite(parsed):
        return QValidator.State.Invalid
    if (len(parts) == 2 and not frac_part) or len(frac_part) > decimals:
        return QValidator.State.Intermediate
    if minimum <= parsed <= maximum:
        return QValidator.State.Acceptable
    return QValidator.State.Intermediate


class InspectorSpinBox(QSpinBox):
    """Integer spinbox tuned for predictable manual keyboard editing."""

    def __init__(self, *, parent: QWidget | None = None) -> None:
        """Initialize InspectorSpinBox with keyboardTracking disabled.

        Args:
            parent: Optional parent Qt widget.
        """
        super().__init__(parent)
        self.setLocale(_build_canonical_locale())
        self.setKeyboardTracking(False)
        self.setCorrectionMode(QAbstractSpinBox.CorrectionMode.CorrectToNearestValue)

    def validate(self, input: str, pos: int) -> tuple[QValidator.State, str, int]:
        """Allow empty, leading '-', and in-progress integer edits cleanly."""
        core = _strip_affixes(text=input, prefix=self.prefix(), suffix=self.suffix())
        if core == "":
            return (QValidator.State.Intermediate, input, pos)
        if core == "-":
            state = QValidator.State.Intermediate if self.minimum() < 0 else QValidator.State.Invalid
            return (state, input, pos)
        if core.startswith("-"):
            if self.minimum() >= 0 or not core[1:].isdigit():
                return (QValidator.State.Invalid, input, pos)
        elif not core.isdigit():
            return (QValidator.State.Invalid, input, pos)

        parsed = int(core)
        state = (
            QValidator.State.Acceptable if self.minimum() <= parsed <= self.maximum() else QValidator.State.Intermediate
        )
        return (state, input, pos)

    def valueFromText(self, text: str) -> int:
        """Parse integer value from text, falling back to current value when incomplete."""
        core = _strip_affixes(text=text, prefix=self.prefix(), suffix=self.suffix())
        try:
            parsed = int(core)
        except ValueError:
            return self.value()
        return max(self.minimum(), min(self.maximum(), parsed))

    def fixup(self, input: str) -> str:
        """Clamp out-of-range input or restore current value when empty."""
        core = _strip_affixes(text=input, prefix=self.prefix(), suffix=self.suffix())
        try:
            parsed = int(core)
        except ValueError:
            return self.textFromValue(self.value())
        clamped = max(self.minimum(), min(self.maximum(), parsed))
        return self.textFromValue(clamped)


class InspectorDoubleSpinBox(QDoubleSpinBox):
    """Floating-point spinbox accepting both '.' and ',' with permissive editing."""

    def __init__(self, *, parent: QWidget | None = None) -> None:
        """Initialize InspectorDoubleSpinBox with C locale and keyboardTracking disabled.

        Args:
            parent: Optional parent Qt widget.
        """
        super().__init__(parent)
        self.setLocale(_build_canonical_locale())
        self.setKeyboardTracking(False)
        self.setCorrectionMode(QAbstractSpinBox.CorrectionMode.CorrectToNearestValue)

    def validate(self, input: str, pos: int) -> tuple[QValidator.State, str, int]:
        """Allow '.' or ',' decimals, clearing, and temporary extra decimal digits."""
        core = _normalize_decimal_text(
            text=_strip_affixes(text=input, prefix=self.prefix(), suffix=self.suffix()),
        )
        early_state, unsigned = _classify_double_syntax(core=core, allow_negative=self.minimum() < 0)
        if early_state is not None:
            return (early_state, input, pos)
        state = _classify_double_value(
            core=core,
            unsigned=unsigned,
            minimum=self.minimum(),
            maximum=self.maximum(),
            decimals=self.decimals(),
        )
        return (state, input, pos)

    def valueFromText(self, text: str) -> float:
        """Parse float value accepting both '.' and ',', clamped to range."""
        core = _normalize_decimal_text(
            text=_strip_affixes(text=text, prefix=self.prefix(), suffix=self.suffix()),
        )
        try:
            parsed = float(core)
        except ValueError:
            return self.value()
        if not math.isfinite(parsed):
            return self.value()
        rounded = round(parsed, self.decimals())
        return max(self.minimum(), min(self.maximum(), rounded))

    def fixup(self, input: str) -> str:
        """Normalize separator, round to configured decimals, and clamp to range."""
        core = _normalize_decimal_text(
            text=_strip_affixes(text=input, prefix=self.prefix(), suffix=self.suffix()),
        )
        try:
            parsed = float(core)
        except ValueError:
            return self.textFromValue(self.value())
        if not math.isfinite(parsed):
            return self.textFromValue(self.value())
        clamped = max(self.minimum(), min(self.maximum(), round(parsed, self.decimals())))
        return self.textFromValue(clamped)
