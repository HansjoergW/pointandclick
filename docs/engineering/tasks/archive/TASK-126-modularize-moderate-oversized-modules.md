---
id: TASK-126
title: Modularize Moderate Oversized Modules and Eliminate Whitelist Entries
type: task
status: in_progress
task_type: REFACTORING
description: Deconstruct moderate oversized modules (input.py, inventory_ui.py, geometry.py, scene_section.py, save_load_dialog.py) into balanced, cohesive domain components and reduce them strictly below 400 lines.
tags: [task, refactoring, module-size, code-quality, architecture, decoupling]
conversation_id: "ffa419d9-f1d5-41cf-a764-7bf392de7abd"
references:
  requirement: null
  bug_report: null
  adr: null
  guidelines: docs/engineering/guidelines/code/python_coding_guideline.md
---

# TASK-126: Modularize Moderate Oversized Modules and Eliminate Whitelist Entries

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:**
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): null
  - Active Guidelines: [docs/engineering/guidelines/code/python_coding_guideline.md](../../../engineering/guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `ffa419d9-f1d5-41cf-a764-7bf392de7abd`
  - **Design & Thought Log:** null
  - **Execution Logs Archive:** [TASK-126-logs.zip](./TASK-126-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Refactor five moderately oversized modules (`input.py`, `inventory_ui.py`, `geometry.py`, `scene_section.py`, and `save_load_dialog.py`) into balanced, granular components adhering to single-responsibility principles. Remove all 5 modules from the whitelist in `tests/compliance/code/test_module_size.py`.

### 2. Functional & Technical Acceptance Criteria
- [x] Each target module and its newly extracted components strictly contain <= 400 lines of code.
- [x] Granularity and abstraction levels are balanced: Responsibilities are extracted into dedicated, coherent domain/UI components rather than arbitrary helper cuts.
  - `src/pacframework/core/navigation/geometry.py`: Separate domain `Direction` enum and vector/angle math (`direction.py`) from general polygon & point geometry (`geometry.py`).
  - `src/pacframework/core/registries/input.py`: Separate low-level keyboard mapping and keybinding parsing (`key_mapping.py`) from high-level action dispatching and registration (`InputActionRegistry`).
  - `src/pacframework/presentation/ui/scene_section.py`: Separate debug visualization concern (`scene_debug_renderer.py`) from scene presentation section and event routing (`SceneSection`).
  - `src/pacframework/presentation/ui/inventory_ui.py`: Separate slot geometry and hit-testing layout engine (`inventory_layout.py`) from section state and event coordinator (`InventoryBarSection`).
  - `src/pacframework/presentation/ui/save_load_dialog.py`: Separate save slot entry presentation widget (`save_slot_card.py`) from dialog lifecycle and modal confirmation controller (`SaveLoadDialogSection`).
- [x] Public API imports remain stable via package re-exports (`__all__`) where applicable to prevent breaking external consumer code.
- [x] Whitelist entries for all 5 modules are removed from `KNOWN_OVERSIZED_LEGACY_MODULES` in `tests/compliance/code/test_module_size.py`.
- [x] All functional tests, compliance tests, and full QA checks pass (`poetry run python run_qa.py`).

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Work Packages (WP) Breakdown

- **WP1: Domain Navigation & Direction Decoupling (`geometry.py` -> `direction.py`)**
  - **Motivation:** `geometry.py` mixes general planar geometry (`Point`, `Dimension`, `Polygon`, intersection/projection math) with adventure movement orientations (`Direction` enum, string parsing, angle-to-direction matching).
  - **Component Structure:**
    - `src/pacframework/core/navigation/direction.py`: Contains `Direction` enum, `angle_to_direction`, `direction_to_vector`, and string parser.
    - `src/pacframework/core/navigation/geometry.py`: Contains pure geometric primitives (`Point`, `Dimension`, `Polygon`) and geometric algorithms. Re-exports `Direction` for backward compatibility.
  - **Verification:** Unit tests in `tests/functional/core/navigation/` pass.

- **WP2: Input Registry & Key Mapping Decoupling (`input.py` -> `key_mapping.py`)**
  - **Motivation:** `input.py` mixes low-level keycode lookup tables (`_KEY_NAME_MAP`, modifier masks `MOD_SHIFT`, `MOD_CTRL`, `MOD_ALT`) and string chord parsing with high-level `InputActionRegistry` dispatch logic.
  - **Component Structure:**
    - `src/pacframework/core/registries/key_mapping.py`: Contains keyboard tables, modifier bitmasks, and chord parser (`KeyBindingParser` / `parse_key_chord`).
    - `src/pacframework/core/registries/input.py`: Focuses purely on `InputActionRegistry`, action triggering, and state querying. Re-exports key mapping symbols in `__all__`.
  - **Verification:** Unit tests in `tests/functional/core/registries/test_input.py` pass.

- **WP3: Scene Section & Debug Renderer Decoupling (`scene_section.py` -> `scene_debug_renderer.py`)**
  - **Motivation:** `scene_section.py` is an `arcade.Section` that coordinates scene updates, input routing, and rendering. Over 100 lines are dedicated exclusively to development debug overlays (drawing walkbox polygons, hotspot shapes, navigation nodes).
  - **Component Structure:**
    - `src/pacframework/presentation/ui/scene_debug_renderer.py`: Dedicated class `SceneDebugRenderer` providing methods to render walkboxes, hotspots, pathfinding paths, and geometry nodes.
    - `src/pacframework/presentation/ui/scene_section.py`: Keeps game presentation and delegates debug drawing when `debug_mode` is enabled.
  - **Verification:** Scene rendering and presentation unit tests pass.

- **WP4: Inventory UI & Layout Engine Decoupling (`inventory_ui.py` -> `inventory_layout.py`)**
  - **Motivation:** `inventory_ui.py` handles both math/geometry (slot bounds, pagination offset, hover slot hit-testing) and interaction/drawing state (item dragging, click events, tooltip formatting).
  - **Component Structure:**
    - `src/pacframework/presentation/ui/inventory_layout.py`: Dedicated `InventorySlotLayout` calculating slot rectangles, scroll button bounds, and point-in-slot queries.
    - `src/pacframework/presentation/ui/inventory_ui.py`: Manages the section lifecycle, user input events, and drawing passes using the layout engine.
  - **Verification:** Inventory UI tests pass.

- **WP5: Save/Load Dialog & Slot Card Decoupling (`save_load_dialog.py` -> `save_slot_card.py`)**
  - **Motivation:** `save_load_dialog.py` handles modal states, confirmation popups, and filesystem save/load orchestration, alongside low-level card drawing for slot items (thumbnails, timestamps, empty slot buttons).
  - **Component Structure:**
    - `src/pacframework/presentation/ui/save_slot_card.py`: Dedicated `SaveSlotCardRenderer` (or widget) responsible for drawing individual slot cards, preview images, and metadata texts.
    - `src/pacframework/presentation/ui/save_load_dialog.py`: Focuses on dialog flow, active selection, confirmation dialogs, and savegame manager interactions.
  - **Verification:** Save/Load UI tests pass.

- **WP6: Compliance & Whitelist Elimination**
  - Remove all 5 modules from `KNOWN_OVERSIZED_LEGACY_MODULES` in `tests/compliance/code/test_module_size.py`.
  - Update codebase indices (`scripts/update_code_index.py`, `scripts/update_test_index.py`).
  - Run full QA suite (`poetry run python run_qa.py`).

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **WP1: Navigation & Direction**
  - [NEW] `src/pacframework/core/navigation/direction.py` (103 lines)
  - [MODIFY] `src/pacframework/core/navigation/geometry.py` (338 lines)
- [x] **WP2: Input & Key Mapping**
  - [NEW] `src/pacframework/core/registries/key_mapping.py` (116 lines)
  - [MODIFY] `src/pacframework/core/registries/input.py` (325 lines)
- [x] **WP3: Scene Debug Overlay**
  - [NEW] `src/pacframework/presentation/ui/scene_debug_renderer.py` (124 lines)
  - [MODIFY] `src/pacframework/presentation/ui/scene_section.py` (390 lines)
- [x] **WP4: Inventory Layout**
  - [NEW] `src/pacframework/presentation/ui/inventory_layout.py` (158 lines)
  - [MODIFY] `src/pacframework/presentation/ui/inventory_ui.py` (395 lines)
- [x] **WP5: Save Slot Card Widget**
  - [NEW] `src/pacframework/presentation/ui/save_slot_card.py` (166 lines)
  - [MODIFY] `src/pacframework/presentation/ui/save_load_dialog.py` (391 lines)

#### Test Code Changes
- [x] **WP1 Tests:** [NEW] `tests/functional/unit/pacframework/core/navigation/test_direction.py`
- [x] **WP2 Tests:** [NEW] `tests/functional/unit/pacframework/core/registries/test_key_mapping.py`
- [x] **WP3 Tests:** [NEW] `tests/functional/unit/pacframework/presentation/ui/test_scene_debug_renderer.py`
- [x] **WP4 Tests:** [NEW] `tests/functional/unit/pacframework/presentation/ui/test_inventory_layout.py`
- [x] **WP5 Tests:** [NEW] `tests/functional/unit/pacframework/presentation/ui/test_save_slot_card.py`
- [x] **WP6: Compliance & Index**
  - [MODIFY] `tests/compliance/code/test_module_size.py`
  - [MODIFY] `docs/product/architecture/code_index.json`
  - [MODIFY] `docs/product/architecture/test_index.json`
  - [MODIFY] `docs/product/architecture/module_dependencies.md`
  - [MODIFY] `pyproject.toml`

### 3. Execution Log / Notes
- Extracted domain enumeration `Direction` and mathematical vector/degree transformations into `direction.py`.
- Extracted input mapping primitives into `key_mapping.py`.
- Decoupled debug drawing logic from `SceneSection` into `SceneDebugRenderer`.
- Decoupled inventory slot calculation and chrome layout from `DefaultInventoryUI` into `InventorySlotLayout`.
- Decoupled save slot card widget drawing from `SaveLoadDialogSection` into `SaveSlotCardRenderer`.
- Maintained exact <= 400 lines limit across all refactored modules.
- Created unit test suites matching all new modules.
- Updated `module_dependencies.md` and codebase indices.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/` -> 379 passed
- [x] **Compliance Checks:** `poetry run pytest tests/compliance/` -> 65 passed
- [x] **Agent Skills:** `poetry run pytest tests/skills/` -> 16 passed
- [x] **Demo Game Tests:** 7 passed
- [x] **Full QA Suite:** `poetry run python run_qa.py` -> All 11 checks PASSED

### 2. Compliance Check
- [x] All target modules <= 400 lines.
- [x] Whitelist entries removed from `KNOWN_OVERSIZED_LEGACY_MODULES`.
- [x] Test coverage maintained >= 90% (achieved 93%).

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure — QA Check SUMMARY
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
  [PASS]  Pytest Agent Skills
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
  [PASS]  Pytest Functional (Demo Game)
  [PASS]  Pytest Compliance (Demo Game)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-126-logs.zip`.
- [ ] Update metadata.
- [ ] Commit and archive task file.
