---
id: TASK-207
title: centralize-entity-sprite-and-shadow-layout-calculation
type: task
status: planned
task_type: REFACTORING
description: "Task TASK-207: Centralize entity sprite and shadow layout calculations in pacframework and refactor pacdesigner to reuse canonical geometry."
tags: [task, refactoring, pacframework, pacdesigner, layout, rendering, shadows, parity]
---

# TASK-207: Centralize Entity Sprite and Shadow Layout Calculations in pacframework

## metadata
- **Status:** PLANNED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: [Link to docs/product/requirements/...] (None - pure refactoring and architectural parity)
  - Bug Report: Discrepancies between Scene Designer GamePane and runtime engine (bat altitude scaling and character/NPC shadow vertical alignment)
  - ADR: None
  - Active Guidelines: [designer_architecture_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/architecture/designer_architecture_guideline.md), [python_coding_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `4cd82709-c1d0-4ed8-b867-8f11d62b1677`
  - **Implementation Conversation ID:** `None`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-207-thoughts.md](../../../scratch/TASK-207-thoughts.md)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-207-preparation-logs.zip](./TASK-207-preparation-logs.zip)
    - Implementation Logs: [TASK-207-logs.zip](./TASK-207-logs.zip)
    - Retrospective Logs: [TASK-207-retro-logs.zip](./TASK-207-retro-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` first to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation:** Map symbol signatures, bodies, inheritance, and test suites strictly via `inspect_ast.py` (`symbol`, `find`, `signature`, `tests`) or indices (`code_index.json`, `test_index.json`).
  3. **Targeted View Only:** Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited. `view_file` is reserved exclusively for pinpointing exact line ranges immediately before applying edits with `replace_file_content`.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Sprite placement geometry (bounding rectangle, `ground_offset`, unscaled `render_y_offset`) and shadow geometry (`radius * 2.2 * scale` width, `radius * 0.7 * scale` height centered at pivot) are currently computed directly in Arcade-specific `EntitySpriteRenderer`, while `pacdesigner` canvas elements (`DrawableElement`, `PlayerCharacterElement`) re-implemented ad-hoc approximations. This caused visual divergence: bat altitude was scaled incorrectly in Qt canvas, and character feet floated above rather than sitting naturally at the bottom edge of their drop shadow.
The goal is to centralize the canonical mathematical layout functions in `pacframework.rendering.layout`, refactor both `EntitySpriteRenderer` and `pacdesigner` canvas elements to consume this shared calculation, and document the architectural invariant across subsystem specifications and guidelines.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Canonical Layout Functions:** `pacframework.rendering.layout` exports `calculate_entity_sprite_rect` and `calculate_entity_shadow_rect` as pure mathematical functions returning `(draw_x, draw_y, draw_w, draw_h)` in standard bottom-left scene coordinates.
- [ ] **Framework Refactoring:** `EntitySpriteRenderer` in `src/pacframework/rendering/entity_sprite_renderer.py` delegates all bounding box and shadow rectangle calculations to `pacframework.rendering.layout`.
- [ ] **Designer Parity:** `DrawableElement` and `PlayerCharacterElement` in `src/pacdesigner/canvaspane/elements/` consume `calculate_entity_sprite_rect` and `calculate_entity_shadow_rect`, mapping the bottom-left game rectangle deterministically into Qt canvas space (`y_qt = scene_height - (draw_y + draw_h)`).
- [ ] **Zero Math Duplication:** Neither `EntitySpriteRenderer` nor `DrawableElement` nor `PlayerCharacterElement` contains ad-hoc rectangle or shadow formulas.
- [ ] **Architecture Doc Update:** `docs/product/architecture/subsystems/scene_designer_canvas.md` and `docs/product/architecture/subsystems/drawables_and_rendering.md` document the shared layout geometry contract and the zero-divergence rule between runtime and editor canvas.
- [ ] **Guideline Update:** `docs/engineering/guidelines/architecture/designer_architecture_guideline.md` introduces rule `DES-ARC-004: Framework Layout Calculation Reuse (Single Source of Truth)`.
- [ ] **Full Quality Gate:** Passes 100% of unit tests and `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### 3.1 Data Model Changes & Canonical Interface
In `src/pacframework/rendering/layout.py`:
```python
def calculate_entity_sprite_rect(
    *,
    x: float,
    y: float,
    frame_width: float,
    frame_height: float,
    scale: float,
    ground_offset: float = 0.0,
    render_y_offset: float = 0.0,
) -> tuple[float, float, float, float]:
    """Computes the bottom-left bounding rectangle for an entity sprite in game coordinates.

    Args:
        x: Entity pivot X coordinate.
        y: Entity ground pivot Y coordinate.
        frame_width: Base unscaled frame width in pixels.
        frame_height: Base unscaled frame height in pixels.
        scale: Effective scale factor (base scale * perspective scale).
        ground_offset: Ground attachment offset in world pixels (e.g. -10 for LPC character feet).
        render_y_offset: Altitude offset in unscaled world pixels (e.g. flying bat offset).

    Returns:
        tuple (min_x, min_y, width, height) in bottom-left coordinate space.
    """
    draw_width = frame_width * scale
    draw_height = frame_height * scale
    draw_x = x - (draw_width / 2.0)
    draw_y = y + ground_offset + render_y_offset
    return draw_x, draw_y, draw_width, draw_height


def calculate_entity_shadow_rect(
    *,
    x: float,
    y: float,
    radius: float,
    scale_factor: float = 1.0,
) -> tuple[float, float, float, float]:
    """Computes the bottom-left bounding rectangle for an entity drop shadow ellipse.

    Args:
        x: Entity pivot X coordinate.
        y: Entity ground pivot Y coordinate.
        radius: Base collision/shadow radius.
        scale_factor: Perspective scale ratio (current_scale / base_scale).

    Returns:
        tuple (min_x, min_y, width, height) in bottom-left coordinate space.
    """
    shadow_width = radius * 2.2 * scale_factor
    shadow_height = radius * 0.7 * scale_factor
    shadow_x = x - (shadow_width / 2.0)
    shadow_y = y - (shadow_height / 2.0)
    return shadow_x, shadow_y, shadow_width, shadow_height
```

#### 3.2 Qt Inverted-Y Canvas Projection Rule
To project `(min_x, min_y, width, height)` from bottom-left game space to top-left Qt canvas space:
$$\text{qt\_x} = \text{min\_x}$$
$$\text{qt\_y} = \text{scene\_height} - (\text{min\_y} + \text{height})$$
$$\text{qt\_w} = \text{width}$$
$$\text{qt\_h} = \text{height}$$
This transforms the bottom-left origin ($y=0$ at bottom) into top-left origin ($y=0$ at top) while preserving 100% exact sub-pixel positioning for both shadows and sprites.

#### 3.3 Guideline Rule `DES-ARC-004`
Add rule to `docs/engineering/guidelines/architecture/designer_architecture_guideline.md`:
```markdown
## DES-ARC-004 Framework Layout Calculation Reuse (Single Source of Truth)
**Description:** Visual positioning math (sprite bounding rectangles, shadow dimensions, ground offsets, and altitude offsets) must NEVER be independently re-implemented or estimated in `pacdesigner`. The editor canvas elements must consume the canonical layout functions from `pacframework.rendering.layout` and project the resulting game-space bounding box into canvas coordinates.

### Checklist
- [ ] No ad-hoc sprite or shadow bounding calculations exist in `pacdesigner`.
- [ ] All entity sprite and shadow placement delegates to `pacframework.rendering.layout`.
```

#### 3.4 Target Files & Work Packages
- **WP1: Canonical Layout Module & Framework Refactoring**
  - Source: `src/pacframework/rendering/layout.py` (NEW), `src/pacframework/rendering/entity_sprite_renderer.py` (MODIFY)
  - Tests: `tests/functional/unit/pacframework/rendering/test_layout.py` (NEW), `tests/functional/unit/pacframework/rendering/test_entity_sprite_renderer.py` (MODIFY/VERIFY)
  - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
- **WP2: pacdesigner Canvas Elements Refactoring & Parity**
  - Source: `src/pacdesigner/canvaspane/elements/drawable_element.py` (MODIFY), `src/pacdesigner/canvaspane/elements/player_element.py` (MODIFY)
  - Tests: `tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_element.py` (MODIFY), `tests/functional/unit/pacdesigner/canvaspane/elements/test_player_element.py` (MODIFY)
  - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
- **WP3: Architecture Documentation & Engineering Guideline Synchronization**
  - Docs: `docs/product/architecture/subsystems/scene_designer_canvas.md` (MODIFY), `docs/product/architecture/subsystems/drawables_and_rendering.md` (MODIFY), `docs/engineering/guidelines/architecture/designer_architecture_guideline.md` (MODIFY)
  - Gate: Markdown formatting + QA verification -> `git commit`
- **WP4: Full Quality Gate & Final Verification**
  - Verification: `poetry run python run_qa.py` (All 14 checks passing) -> Final atomic commit

#### 3.5 Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011)
| Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
| :--- | :--- | :--- | :--- | :--- |
| `src/pacframework/rendering/layout.py` | Source | 0 | +65 | NEW module (well below 400 LOC ceiling) |
| `src/pacframework/rendering/entity_sprite_renderer.py` | Source | 136 | -10 net | Keep (simplified via layout delegation) |
| `src/pacdesigner/canvaspane/elements/drawable_element.py` | Source | 243 | -15 net | Keep (228 LOC, replaces ad-hoc math with layout delegation) |
| `src/pacdesigner/canvaspane/elements/player_element.py` | Source | 172 | -10 net | Keep (162 LOC, replaces ad-hoc math with layout delegation) |
| `tests/functional/unit/pacframework/rendering/test_layout.py` | Test | 0 | +80 | NEW test file (well below 400 LOC ceiling) |
| `tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_element.py` | Test | 129 | +40 | Keep (~169 LOC, well below 400 LOC ceiling) |
| `tests/functional/unit/pacdesigner/canvaspane/elements/test_player_element.py` | Test | 72 | +30 | Keep (~102 LOC, well below 400 LOC ceiling) |
| `docs/product/architecture/subsystems/scene_designer_canvas.md` | Doc | 490 | +25 | Keep (architecture doc, markdown) |
| `docs/product/architecture/subsystems/drawables_and_rendering.md` | Doc | 90 | +20 | Keep (architecture doc, markdown) |
| `docs/engineering/guidelines/architecture/designer_architecture_guideline.md` | Guideline | 32 | +15 | Keep (guideline doc, markdown) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///path/to/guidelines).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Rendering Layout (pacframework)**
  - [NEW] [layout.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/layout.py)
  - [MODIFY] [entity_sprite_renderer.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/entity_sprite_renderer.py)
- [ ] **Component: Canvas Elements (pacdesigner)**
  - [MODIFY] [drawable_element.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/elements/drawable_element.py)
  - [MODIFY] [player_element.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/elements/player_element.py)

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [NEW] [test_layout.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/rendering/test_layout.py)
  - [MODIFY] [test_drawable_element.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_element.py)
  - [MODIFY] [test_player_element.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvaspane/elements/test_player_element.py)

#### Documentation Changes
- [ ] [scene_designer_canvas.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/subsystems/scene_designer_canvas.md)
- [ ] [drawables_and_rendering.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/subsystems/drawables_and_rendering.md)
- [ ] [designer_architecture_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/architecture/designer_architecture_guideline.md)

### 3. Execution Log / Notes
*(To be populated during task execution)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/unit/pacframework/rendering/ tests/functional/unit/pacdesigner/canvaspane/elements/`
- [ ] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected (`pacframework` never imports `pacdesigner`).
- [ ] Test coverage meets framework threshold requirements (90%+).

### 3. Test & Verification Output
*(To be populated during QA execution)*

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **Turns & Steps:** [Turns / Tool Calls]
- **Tool Distribution:** [Tool Percentages]
- **Code Churn:** [Lines added/deleted/net]

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:** None
- **Inspection Loops:** None

### 3. Detected Recurrences & Lessons Evaluated
- None

### 4. Actionable Lessons Learned for Repository
- None

---

## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-207-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section.
- [ ] Commit the completed task markdown file and zipped logs archive to version control.
