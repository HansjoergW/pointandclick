---
name: pyside6-guide
description: Quick reference, ground-truth rules, and runtime introspection helper for PySide6 in pacdesigner.
---

# PySide6 Guide & Runtime Introspection Helper

This skill provides ground-truth guidance for writing PySide6 (Qt 6.10+) applications in `pacdesigner`.

## Core Guidelines
1. **Keyword-Only Contracts:** Use keyword arguments where possible; adhere to clean architecture.
2. **Signals & Slots:** Prefer modern Qt signal connection syntax: `sender.signal_name.connect(receiver_slot)`.
3. **GraphicsView Framework:**
   - Backgrounds: Use `QGraphicsPixmapItem`.
   - Polygons/Shapes: Subclass `QGraphicsPolygonItem` or `QGraphicsItem` with custom `paint()` and `boundingRect()`.
   - Interactive vertex handles: Subclass `QGraphicsEllipseItem` with `ItemIsMovable` and `ItemSendsGeometryChanges` flags.
4. **Introspection Script:**
   - Run `poetry run python .agents/skills/pyside6-guide/scripts/inspect_pyside6.py <module>.<class>` to verify methods and signatures.
5. **UI Method Decomposition & Helper Patterns (CDE-PYT-021):**
   - Canvas/Inspector update routines (e.g. `rebuild_scene_items()`) must proactively decompose layer loading, item creation, and coordinate transforms into dedicated private helper methods (e.g. `_load_background_layer()`, `_update_walkbox_item()`, `_update_hotspot_items()`).
   - Monolithic render methods combining multiple visual concerns violate Ruff complexity rules (max 12 branches `PLR0912`, max 50 statements `PLR0915`).

