# TASK-080: Introduce Point and Dimension Value Objects for Coordinates and Sizes

## metadata
- **Status:** READY_TO_IMPLEMENT
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `1829120d-92bd-448b-a3f0-f6cf06e09f5e`
  - **Design & Thought Log:** [TASK-080-thoughts.md](../../../scratch/TASK-080-thoughts.md)
  - **Execution Logs Archive:** [TASK-080-logs.zip](./TASK-080-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Introduce structured 2D geometric Value Objects (`Point` and `Dimension`) with built-in mathematical helper operations in `pacframework.core.navigation.geometry`. Refactor engine function signatures, data models, and helper methods across the framework to use explicit coordinate and dimension objects instead of loose primitive floats/integers or ambiguous tuples.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Preparation / Guideline First**:
  - Define Guideline Rule `CDE-PYT-008: Geometric and Positional Parameter Encapsulation` in `docs/engineering/guidelines/code/python_coding_guideline.md`.
  - Implement automated compliance test for `CDE-PYT-008` in `tests/compliance/`.
  - Update `docs/domain/glossary.md` with definitions for `Point` and `Dimension`.
  - Update subsystem documentation in `docs/product/architecture/`.
- [ ] `Point` represents 2D coordinates `(x: float, y: float)`:
  - Vector operations: `distance_to(other: Point) -> float`, `lerp(target: Point, t: float) -> Point`, `__add__`, `__sub__`, scalar multiplication.
  - Serialization / Casting: `to_tuple() -> tuple[float, float]`, `to_int_tuple() -> tuple[int, int]`, supports tuple/list unpacking or validation via Pydantic.
- [ ] `Dimension` represents 2D bounds `(width: float, height: float)`:
  - Validation: `width >= 0.0`, `height >= 0.0`.
  - Helpers: `area -> float`, `aspect_ratio -> float`, `to_tuple() -> tuple[float, float]`, `to_int_tuple() -> tuple[int, int]`.
- [ ] `BoundingBox` and `Polygon` in `geometry.py` leverage `Point` and `Dimension` cleanly (e.g. `BoundingBox.width`, `BoundingBox.height`, `BoundingBox.dimension`, `BoundingBox.contains(point: Point)`).
- [ ] Engine, Viewport, Camera, Navigation, and UI components passing position coordinates or dimensions are updated to use `Point` and `Dimension` types.
- [ ] All JSON/Pydantic schemas remain backward compatible (supporting both structured dicts and list/tuple shorthand where applicable in scene and config data).
- [ ] Strict type checking with Pyright and complete test coverage (>90%) are maintained.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:**
  - Define/update `Point` in `pacframework.core.navigation.geometry`:
    - Fields: `x: float = Field(default=0.0, description="X coordinate")`, `y: float = Field(default=0.0, description="Y coordinate")`
    - Methods: `distance_to(other: Point) -> float`, `lerp(target: Point, t: float) -> Point`, `__add__(other: Point) -> Point`, `__sub__(other: Point) -> Point`, `to_tuple() -> tuple[float, float]`, `to_int_tuple() -> tuple[int, int]`
  - Define `Dimension` in `pacframework.core.navigation.geometry`:
    - Fields: `width: float = Field(default=0.0, ge=0.0, description="Width dimension")`, `height: float = Field(default=0.0, ge=0.0, description="Height dimension")`
    - Methods / Properties: `area: float`, `aspect_ratio: float`, `to_tuple() -> tuple[float, float]`, `to_int_tuple() -> tuple[int, int]`
  - Update `BoundingBox`:
    - `bottom_left: Point`, `top_right: Point`
    - Properties: `width: float`, `height: float`, `dimension: Dimension`, `center: Point`
    - Method: `contains(point: Point) -> bool`
- **Interface & API Changes:**
  - Update method parameters across `pacframework.core`, `pacframework.rendering`, `pacframework.presentation` that pass position coordinates (`x: float, y: float`) or sizes (`width: float, height: float`) to use `position: Point` and/or `size: Dimension`.
- **Design Decisions & Patterns:**
  - Value Object pattern (immutable, validated via Pydantic BaseModel).
  - Framework-agnostic mathematical operations in `core.navigation.geometry` (no tight coupling to `arcade.types` in `core/`).
  - Conversion helpers for presentation layers where Arcade `Vec2` or `(x, y)` tuples are required.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Documentation & Guideline Preparation
- [ ] **Guidelines & Compliance Tests**
  - [MODIFY] `docs/engineering/guidelines/code/python_coding_guideline.md` (Add `CDE-PYT-008`)
  - [NEW] `tests/compliance/test_guideline_cde_pyt_008.py`
  - [MODIFY] `docs/domain/glossary.md`
  - [MODIFY] `docs/product/architecture/subsystems/` (Update geometry/navigation specifications)

#### Source Code Changes
- [ ] **Component: Geometry & Core Navigation**
  - [MODIFY] `src/pacframework/core/navigation/geometry.py`
- [ ] **Component: Engine & UI**
  - [MODIFY] Impacted engine/presentation modules

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [MODIFY] `tests/functional/core/navigation/test_geometry.py`

### 3. Execution Log / Notes
*(To be populated during execution)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets the framework's threshold requirements (>90%).

### 3. Test & Verification Output
```bash
# Output will be recorded here
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-080-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Move the completed task markdown file and the zipped logs archive to archive.
