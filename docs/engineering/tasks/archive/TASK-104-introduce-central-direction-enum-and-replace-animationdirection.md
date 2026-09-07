---
id: TASK-104
title: Introduce Central Direction Enum and Replace AnimationDirection
type: task
status: COMPLETED
task_type: REFACTORING
description: Introduce a central Direction enum in pacframework.core.navigation.geometry with from_angle/from_radians methods, replacing AnimationDirection and legacy string branches across the engine.
tags: [task, direction, geometry, refactoring, enum, math, rendering]
conversation_id: "b0983ee6-e2c0-417b-ab44-fbd7eb38773f"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-104: Introduce Central Direction Enum and Replace AnimationDirection

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:**
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `b0983ee6-e2c0-417b-ab44-fbd7eb38773f`
  - **Design & Thought Log:** [TASK-104-thoughts.md](../../../scratch/TASK-104-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-104-logs.zip](./TASK-104-logs.zip)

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
### 3. Functional & Technical Acceptance Criteria
- [x] **Core `Direction` Enum Implementation:**
  - Define `Direction(StrEnum)` in `pacframework.core.navigation.geometry`.
  - Implement `@classmethod def from_angle(*, angle_deg: float) -> Direction` with proper modulo normalization (`angle_deg % 360.0`).
  - Implement `@classmethod def from_radians(*, angle_rad: float) -> Direction`.
  - Implement `@classmethod def from_str(cls, *, value: str | Direction) -> Direction` supporting `"north"`, `"south"`, `"west"`, `"east"` as well as `"up"`, `"down"`, `"left"`, `"right"`.
  - Implement `def to_angle(self) -> float` and `def to_radians(self) -> float`.
- [x] **Replace `AnimationDirection`:**
  - Replace all usages of `AnimationDirection` across `pacframework.rendering.animation` (`provider.py`, `manifest.py`, `lpc.py`), `pacframework.rendering.entity_sprite_renderer`, and tests with `Direction`.
  - Remove `AnimationDirection` definition entirely.
- [x] **Consolidate Entity Direction Logic:**
  - Update `SceneEntity.current_direction` in `pacframework.core.scene.entities` to return `Direction` and accept `Direction | str`.
  - Update `EntitySpriteRenderer.get_current_direction(*, entity: MovingEntity) -> Direction` to delegate directly to `Direction.from_radians(angle_rad=entity.facing_angle)`.
- [x] **Unit Tests & QA Gate:**
  - Comprehensive unit tests in `tests/functional/unit/pacframework/core/navigation/test_geometry.py` testing all angle ranges, boundary values, and string conversions.
  - Update rendering, entity, and cutscene unit tests to use `Direction`.
  - Full QA validation passes with 100% clean check: `poetry run python run_qa.py`.

---

## II. HOW (Implementation Log)

### 1. Core Direction Enum Implementation
- Introduced `Direction(StrEnum)` in `src/pacframework/core/navigation/geometry.py` with `NORTH = "north"`, `WEST = "west"`, `SOUTH = "south"`, `EAST = "east"`.
- Added methods:
  - `@classmethod from_str(*, value: str | Direction) -> Direction` supporting cardinal strings and aliases (`"up"`, `"left"`, `"down"`, `"right"`).
  - `@classmethod from_angle(*, angle_deg: float) -> Direction` with standard Cartesian sector partitioning: `[45, 135) -> NORTH`, `[135, 225) -> WEST`, `[225, 315) -> SOUTH`, else `EAST`.
  - `@classmethod from_radians(*, angle_rad: float) -> Direction`.
  - `def to_angle(self) -> float` returning canonical angles (`90.0`, `180.0`, `270.0`, `0.0`).
  - `def to_radians(self) -> float` returning canonical angles (`pi/2`, `pi`, `-pi/2`, `0.0`).
- Re-exported `Direction` in `src/pacframework/core/navigation/__init__.py`.

### 2. Elimination of AnimationDirection & Centralization
- Replaced `AnimationDirection` in `src/pacframework/rendering/animation/provider.py`, `src/pacframework/rendering/animation/__init__.py`, `src/pacframework/rendering/animation/manifest.py`, and `src/pacframework/rendering/animation/lpc.py` with `Direction`.
- Updated `EntitySpriteRenderer.get_current_direction` in `src/pacframework/rendering/entity_sprite_renderer.py` to delegate to `Direction.from_radians(angle_rad=entity.facing_angle)`.
- Updated `SceneEntity.current_direction` in `src/pacframework/core/scene/entities.py` to return `Direction` and map incoming strings via `Direction.from_str`.
- Updated architecture compliance checks in `tests/compliance/architecture/test_layers.py`.
- Updated architecture specification documentation in `docs/product/architecture/renderer_hierarchy.md`.

### 3. Test Suite Alignment & Fixes
- Added comprehensive unit tests in `tests/functional/unit/pacframework/core/navigation/test_geometry.py` covering sector boundary angles (0, 44.9, 45, 134.9, 135, 224.9, 225, 314.9, 315, 359.9, negative angles, wrapping > 360), radian conversions, and string parsing.
- Updated animation and entity tests in `tests/functional/unit/pacframework/rendering/animation/test_manifest.py`, `tests/functional/unit/pacframework/rendering/animation/test_lpc.py`, `tests/functional/unit/pacframework/rendering/test_entity_sprite_renderer.py`, and `tests/functional/unit/pacframework/core/scene/test_entities.py`.
- Fixed multi-waypoint movement simulation loop in `tests/functional/unit/pacframework/core/narrative/test_cutscene_runner.py`.

---

## III. QA (Validation & Quality Gate)
- [x] Ruff Format Check (Framework): PASSED
- [x] Ruff Lint Check (Framework): PASSED
- [x] Pyright Type Check (Framework): PASSED (0 errors, 0 warnings)
- [x] Pytest Functional (Framework): PASSED (253 passed)
- [x] Pytest Compliance (Framework): PASSED (48 passed)
- [x] Ruff Format Check (Demo Game): PASSED
- [x] Ruff Lint Check (Demo Game): PASSED
- [x] Pytest Functional (Demo Game): PASSED (3 passed)
- [x] Pytest Compliance (Demo Game): PASSED (4 passed)

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation logs to `TASK-104-logs.zip`.
- [ ] Update `Execution Logs Archive` link in metadata.
- [ ] User manual review and commit.

