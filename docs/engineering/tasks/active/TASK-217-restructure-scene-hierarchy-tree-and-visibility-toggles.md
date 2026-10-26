---
id: TASK-217
title: Restructure Scene Hierarchy Tree to 3-Pillar Taxonomy with Dual-Column Visibility Toggles
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: "Restructure SceneTreeModel and SceneTreeView in pacdesigner to follow the 3-pillar taxonomy (Environment, Player & Navigation, Drawings with composite component nodes) and implement dual-column GamePane/GuidePane visibility toggles."
tags: [task, feature, designer, hierarchy, tree_view, visibility, components, drawings]
---

# TASK-217: Restructure Scene Hierarchy Tree to 3-Pillar Taxonomy with Dual-Column Visibility Toggles

## metadata
- **Status:** READY_TO_IMPLEMENT
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [DSN-HIERARCHY.md](../../../product/specs/dsn/DSN-HIERARCHY.md) (`F-DSN-HIERARCHY-001`, `F-DSN-HIERARCHY-002`, `F-DSN-HIERARCHY-003`)
  - SpecSession: [SPEC-SESSION-008-designer-tree-and-inspector-architecture.md](../../specs/active/SPEC-SESSION-008-designer-tree-and-inspector-architecture.md)
  - Active Guidelines: [doc/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `8438dc37-7711-4412-845c-fb296a5d0253`
  - **Implementation Conversation ID:** `None`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-217-preparation-logs.zip](./TASK-217-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-217-logs.zip](./TASK-217-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-217-retro-logs.zip](./TASK-217-retro-logs.zip) (Optional)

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
Restructure `SceneTreeModel` and `SceneTreeView` in `pacdesigner/hierarchy/` to align with the canonical 3-pillar taxonomy (`Environment`, `Player & Navigation`, `Drawings`) specified in `DSN-HIERARCHY.md`. Individual drawings must be represented as composite parent nodes with component sub-nodes (`Visual`, `Movement`, `Hotspot`, `Obstacle`, `Perspective Scaling`, `Audio`). The tree view must provide a dual-column layout for `[🎮 Game]` and `[🧭 Guide]` visibility toggles with master controls on parent drawings and leaf controls on component nodes.

### 2. Functional & Technical Acceptance Criteria
- [ ] **3-Pillar Top-Level Organization:** `SceneTreeModel` displays loaded scenes under exactly three root category groups:
  1. `Environment` (Background, Foreground, Audio, Scenery Hotspots with polygons)
  2. `Player & Navigation` (Player, Entrances, Walkbox, Static Obstacles)
  3. `Drawings` (All scenery drawings)
- [ ] **Composite Drawing Nodes:** Each drawing item under `Drawings` renders as a composite parent entity node containing component child nodes:
  - `Visual` (always present)
  - `Movement` (always present)
  - `Hotspot` (present if embedded on the drawing or bound via `target_entity_id`; entity-bound hotspots are displayed strictly under their parent Drawing and excluded from `Environment / Scenery Hotspots`)
  - `Obstacle` (present if `blocks_movement: true`)
  - `Perspective Scaling` (present if entity has custom `perspective_scaling`)
  - `Audio` (present if positional audio emitter is assigned)
- [ ] **Dual-Column Visibility Controls:** `SceneTreeView` renders two distinct toggle columns beside node names:
  - Column 1: `GamePane` visibility (`[🎮 Game]`)
  - Column 2: `GuidePane` visibility (`[🧭 Guide]`)
  - Parent drawing nodes have master toggles for both columns; the parent `[🧭 Guide]` toggle uses standard Qt partially checked tristate if some child guides are visible while others are hidden.
  - Component sub-nodes show a toggle only in their relevant column (`Visual` $\rightarrow$ GamePane; `Movement`, `Hotspot`, `Obstacle`, `Audio`, `Perspective` $\rightarrow$ GuidePane).
  - Environment background/foreground show only `[🎮 Game]`.
  - Navigation wireframe items show only `[🧭 Guide]`.
- [ ] **Selection & Document Synchronization:**
  - Selecting a parent Drawing node sets active document selection to the whole entity, displaying the entity bounding frame on the canvas and passive guides for all its active components.
  - Selecting a component child node (`Movement`, `Hotspot`, `Obstacle`) focuses the canvas edit handles strictly on that component's interactive gizmo (e.g. waypoint drag handles for Movement).
  - Selecting an unchecked/hidden entity automatically reenables its visibility.
  - Clicking empty tree space deselects.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Target Files & Work Packages:**
  - **WP1: Hierarchy Tree Model Restructuring (`SceneTreeModel`)**
    - Typed Node Architecture: Extend `TreeNode` with explicit typed attributes: `entity_id: str | None`, `component_type: ComponentType | None` (`"visual" | "movement" | "hotspot" | "obstacle" | "perspective" | "audio"`), and `category: TreeCategory | None` (`"environment" | "player_navigation" | "drawings"`).
    - Proactive Decomposition (CDE-PYT-018): Extract tree population logic to dedicated helper `src/pacdesigner/hierarchy/tree_builder.py` (~110 LOC), keeping `SceneTreeModel` slim (~180 LOC).
    - Source: `src/pacdesigner/hierarchy/tree_builder.py` (NEW)
    - Source: `src/pacdesigner/hierarchy/scene_tree_model.py`
    - Source: `src/pacdesigner/hierarchy/tree_node.py`
    - Tests: `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`

  - **WP2: Dual-Column Visibility Toggles & Tree View Layout (`SceneTreeView`)**
    - Source: `src/pacdesigner/hierarchy/scene_tree_view.py`
    - Tests: `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_view.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP3: DocumentContext & Canvas Pane Synchronization**
    - Interface & Data Contract: `DocumentContext` maintains two distinct sets (`hidden_game_items: set[str]` and `hidden_guide_items: set[str]`) and exposes `set_item_visibility(*, entity_id: str, pane: Literal["game", "guide"], visible: bool) -> None` emitting `visibility_changed = Signal(str, str, bool)`.
    - Pane Subscription: `GamePane` updates purely on `"game"` pane changes; `GuidePane` updates purely on `"guide"` pane changes without cross-pane redraw overhead.
    - Source: `src/pacdesigner/state/document_context.py`
    - Tests: `tests/functional/unit/pacdesigner/canvaspane/panes/test_guide_pane.py`
    - Tests: `tests/functional/unit/pacdesigner/canvaspane/panes/test_game_pane.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py`


- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/hierarchy/tree_node.py` | Source | 45 | +30 | Keep (under 100 LOC) |
  | `src/pacdesigner/hierarchy/tree_builder.py` | Source | 0 | +110 | NEW decoupled builder module |
  | `src/pacdesigner/hierarchy/scene_tree_model.py` | Source | 280 | -100 | Delegate building to `tree_builder.py` (shrinks to ~180 LOC) |
  | `src/pacdesigner/hierarchy/scene_tree_view.py` | Source | 98 | +40 | Keep (under 150 LOC) |
  | `src/pacdesigner/state/document_context.py` | Source | 330 | +20 | Keep (under 360 LOC) |
  | `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py` | Test | 178 | +50 | Keep (under 240 LOC) |
  | `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_view.py` | Test | 85 | +45 | Keep (under 140 LOC) |
  | `tests/functional/unit/pacdesigner/canvaspane/panes/test_guide_pane.py` | Test | 47 | +20 | Keep (under 100 LOC) |
  | `tests/functional/unit/pacdesigner/canvaspane/panes/test_game_pane.py` | Test | 140 | +20 | Keep (under 170 LOC) |


---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Hierarchy**
  - [MODIFY] `src/pacdesigner/hierarchy/tree_node.py`
  - [MODIFY] `src/pacdesigner/hierarchy/scene_tree_model.py`
  - [MODIFY] `src/pacdesigner/hierarchy/scene_tree_view.py`

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [MODIFY] `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_view.py`

### 3. Execution Log / Notes
*(To be populated during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/hierarchy/`
- [ ] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] All modules <= 400 LOC.
- [ ] Zero positional arguments enforced.
- [ ] Layer boundaries respected.
- [ ] Test coverage meets threshold (90%+).

### 3. Test & Verification Output
```bash
# Terminal output will be pasted here upon QA completion
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **Turns & Steps:** None
- **Tool Distribution:** None
- **Code Churn:** None

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:** None
- **Inspection Loops:** None

### 3. Detected Recurrences & Lessons Evaluated
- None

### 4. Actionable Lessons Learned for Repository
- None

---

## V. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-217-logs.zip`.
- [ ] Update `Execution Logs Archive` link in metadata.
- [ ] Commit completed task markdown file and zipped logs archive to version control.
