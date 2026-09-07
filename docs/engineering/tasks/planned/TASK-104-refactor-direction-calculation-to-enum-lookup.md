---
id: TASK-104
title: Introduce Central Direction Enum and Replace AnimationDirection
type: task
status: ready_to_implement
task_type: REFACTORING
description: Introduce a central Direction enum in pacframework.core.navigation.geometry with from_angle/from_radians methods, replacing AnimationDirection and legacy string branches across the engine.
tags: [task, direction, geometry, refactoring, enum, math, rendering]
conversation_id: "94e50578-3be3-4a4b-90a4-0ad6f64d07d3"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-104: Introduce Central Direction Enum and Replace AnimationDirection

## metadata
- **Status:** READY_TO_IMPLEMENT
- **Task Type:** REFACTORING
- **References:**
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `94e50578-3be3-4a4b-90a4-0ad6f64d07d3`
  - **Design & Thought Log:** [TASK-104-thoughts.md](../../../scratch/TASK-104-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-104-logs.zip](./TASK-104-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete `AnimationDirection` and legacy string branches; do not keep deprecated shims or unused fallback code.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) or explicit AST refactoring for renaming symbols across packages.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md`.
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Introduce a centralized, domain-agnostic `Direction` enum in `pacframework.core.navigation.geometry` (or `pacframework.core.navigation`) to represent cardinal directions across geometry, navigation, scene entities, cutscenes, and rendering. Completely replace and eliminate `AnimationDirection`, consolidating fragmented angle-to-direction `if-elif` checks and string literals (`"up"`, `"left"`, `"down"`, `"right"`) into clean enum methods.

### 2. Design Specification
```python
class Direction(str, Enum):
    """Cardinal directions supported across navigation, scene entities, and rendering."""

    NORTH = "north"
    WEST = "west"
    SOUTH = "south"
    EAST = "east"

    # Convenient aliases / string conversions if needed (e.g. from "up", "left", "down", "right")
    @classmethod
    def from_str(cls, value: str) -> "Direction":
        """Convert string name or alias ('up', 'left', 'down', 'right', 'north', etc.) to Direction."""
        ...

    @classmethod
    def from_angle(cls, *, angle_deg: float) -> "Direction":
        """Determine cardinal direction from angle in degrees [0, 360).
        
        Sectors (standard Cartesian angles where 0 deg is EAST):
        - [45.0, 135.0)  -> NORTH
        - [135.0, 225.0) -> WEST
        - [225.0, 315.0) -> SOUTH
        - Otherwise      -> EAST
        """
        ...

    @classmethod
    def from_radians(cls, *, angle_rad: float) -> "Direction":
        """Determine cardinal direction from angle in radians."""
        ...

    def to_angle(self) -> float:
        """Get canonical angle in degrees (NORTH=90, WEST=180, SOUTH=270, EAST=0)."""
        ...

    def to_radians(self) -> float:
        """Get canonical angle in radians."""
        ...
```

### 3. Functional & Technical Acceptance Criteria
- [ ] **Core `Direction` Enum Implementation:**
  - Define `Direction(str, Enum)` in `pacframework.core.navigation.geometry` (or `pacframework.core.navigation`).
  - Implement `@classmethod def from_angle(*, angle_deg: float) -> Direction` with proper modulo normalization (`angle_deg % 360.0`).
  - Implement `@classmethod def from_radians(*, angle_rad: float) -> Direction`.
  - Implement `@classmethod def from_str(cls, value: str) -> Direction` supporting `"north"`, `"south"`, `"west"`, `"east"` as well as `"up"`, `"down"`, `"left"`, `"right"`.
  - Implement `def to_angle(self) -> float` and `def to_radians(self) -> float`.
- [ ] **Replace `AnimationDirection`:**
  - Replace all usages of `AnimationDirection` across `pacframework.rendering.animation` (`provider.py`, `manifest.py`, `lpc.py`), `pacframework.rendering.entity_sprite_renderer`, and tests with `Direction`.
  - Remove `AnimationDirection` definition entirely.
- [ ] **Consolidate Entity Direction Logic:**
  - Update `SceneEntity.current_direction` in `pacframework.core.scene.entities` to use `Direction` (or return `Direction` / accept `Direction | str`).
  - Update `EntitySpriteRenderer.get_current_direction(*, entity: MovingEntity) -> Direction` to delegate directly to `Direction.from_radians(angle_rad=entity.facing_angle)`.
- [ ] **Unit Tests & QA Gate:**
  - Comprehensive unit tests in `tests/functional/unit/pacframework/core/navigation/test_geometry.py` testing all angle ranges, boundary values (0°, 44.9°, 45.0°, 90°, 134.9°, 135.0°, 225.0°, 315.0°, 359.9°, 360°, 720°, -45°, -90°), and string conversions.
  - Update rendering, entity, and cutscene unit tests to use `Direction`.
  - Full QA validation passes with 100% clean check: `poetry run python run_qa.py`.

---

## II. HOW (Implementation Log)
- *(To be populated during execution)*

---

## III. QA (Validation & Quality Gate)
- [ ] `poetry run python run_qa.py`

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation logs to `TASK-104-logs.zip`.
- [ ] Update `Execution Logs Archive` link in metadata.
- [ ] User manual review and commit.
