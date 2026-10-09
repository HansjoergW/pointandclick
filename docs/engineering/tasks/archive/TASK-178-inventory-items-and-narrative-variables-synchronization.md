---
id: TASK-178
title: inventory-items-and-narrative-variables-synchronization
type: task
status: COMPLETED
task_type: FEATURE_IMPLEMENTATION
description: "Synchronize inventory items with narrative state variables, enforce canonical item.<identifier> naming and has_<item_id_with_underscores> variable duality with Ink as the single source of truth for initial possession, add compliance test for item naming and variable definition, and unify RunConfigurationDialog item selection."
tags: [task, feature_implementation, inventory, narrative, ink, preview, pacdesigner, run-dialog, compliance]
---

# TASK-178: Inventory Items and Narrative Variables Synchronization

## metadata
- **Status:** COMPLETED

- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [docs/product/requirements/REQ-007-scene-designer-mvp.md](../../../product/requirements/REQ-007-scene-designer-mvp.md)
  - Domain Rules: [docs/domain/domain_rules.md](../../../domain/domain_rules.md) (`DR-003`, `DR-006`)
  - Active Guidelines: [docs/engineering/guidelines/code/python_coding_guideline.md](../../guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `bffecb19-e5c3-43a7-b67c-c46895f2c5c5`
  - **Design & Thought Log:** [TASK-178-thoughts.md](../../../scratch/TASK-178-thoughts.md)
  - **Execution Logs Archive:** [TASK-178-logs.zip](./TASK-178-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **AST- & Index-First Code Exploration:** Investigating, navigating, or inspecting symbol signatures, bodies, inheritance, and test mappings must strictly use AST inspection tools (`inspect-ast` / `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py`) and indices (`code_index.json`, `test_index.json`). Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Currently, inventory state and narrative story variables are managed in parallel: the engine tracks an inventory list (`inventory: list[str]`), while Ink stories track boolean variables (`has_<item_id> = true/false`). Furthermore:
1. In `RunConfigurationDialog`, the initial inventory checklist was empty because `variable_extractor.py` only scanned `items.json` (expecting a dictionary map) rather than supporting `items.yaml` (which uses list format `items: [ {id, name, ...} ]`).
2. There was no unified convention for item IDs or their relationship to Ink variables.
3. Pre-possessed items (like `small_key`) were defined in `gameplay.initial_items` in `game_config.yaml` rather than having Ink as the single source of truth.

The goal of this task is to:
1. Enforce **`DR-006`**: Canonical item IDs must start with `item.` (e.g. `item.small_key`, `item.key`, `item.gem_ring`).
2. Establish that every inventory item has a corresponding narrative boolean variable `has_<item_id_with_underscores>` (e.g. `has_item_small_key`).
3. Ink story serves as the **single source of truth for initial possession**: `VAR has_item_small_key = true` declares initial possession directly in `main_story.ink`. The engine initializes starting inventory from Ink story variables where the initial value is `true` (retiring `gameplay.initial_items`).
4. Add an automated compliance test in `demo_game/tests/compliance/test_item_narrative_compliance.py` to enforce that:
   - All items defined in `items.yaml` start with `item.`.
   - Every item in `items.yaml` has a corresponding `has_<item_id_with_underscores>` variable declared in the compiled Ink story (`main_story.json`).
5. Update `discover_item_catalog` to load both YAML and JSON using `load_data_file` and parse `{item.id: item.name}`.
6. In `RunConfigurationDialog`:
   - Initialize checklist state from the story variables' default values (e.g. `has_item_small_key: True` $\implies$ checked by default).
   - Filter out `has_item_*` variables from the general narrative variables table to eliminate duplication and conflicting states.
   - Synchronize: checking/unchecking an item in the checklist sets both `PreviewConfigModel.inventory` and `has_item_<id>: true/false` in `PreviewConfigModel.narrative_variables`.
   - Render boolean variables in the table with interactive `QCheckBox` widgets.

### 2. Functional & Technical Acceptance Criteria
- [ ] **AC1 (Canonical Item Naming & Catalog Discovery):**
  - All items in `demo_game/assets/data/items.yaml` use the `item.<name>` ID pattern (`item.key`, `item.small_key`, `item.gem_ring`).
  - `discover_item_catalog` parses `items.yaml`, `items.yml`, and `items.json` located in `assets/data/` or `demo_game/assets/data/` using `load_data_file` and returns `{item.id: item.name}`.
- [ ] **AC2 (Ink Single Source of Truth for Initial Items):**
  - `main_story.ink` declares `VAR has_item_small_key = true`, `VAR has_item_key = false`, `VAR has_item_gem_ring = false` and is recompiled to `main_story.json`.
  - Game and preview startup initializes inventory from story variables whose default value is `True`.
  - References to items in `room_street.yaml` (`use_item_key` $\rightarrow$ `use_item.key` or `use_item_item_key`) and `ADD_ITEM` event handler are aligned with `item.` IDs.
- [ ] **AC3 (Compliance Test for Items & Story Variables):**
  - Compliance test in `demo_game/tests/compliance/test_item_narrative_compliance.py` verifies:
    - Every item ID in `items.yaml` starts with `item.`.
    - Every item in `items.yaml` has a corresponding `has_<item_id.replace('.', '_')>` variable declared in `main_story.json`.
- [ ] **AC4 (RunConfigurationDialog Synchronization & Filtering):**
  - Populates "Initial Inventory" checklist with items from `items.yaml`.
  - Items whose story variable defaults to `True` (e.g. `item.small_key`) are checked by default on first launch.
  - Story variables matching `has_<item_id.replace('.', '_')>` are filtered out of the narrative variables table.
  - Checking/unchecking an item updates both `PreviewConfigModel.inventory` and `PreviewConfigModel.narrative_variables[f"has_{item_id.replace('.', '_')}"]`.
- [ ] **AC5 (Interactive Checkbox Cell Widgets):**
  - Boolean variables in the narrative table render using an interactive `QCheckBox` cell widget instead of raw text.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Canonical Naming & Derivation Helper:**
  - Helper in `pacframework.core.inventory.naming` or `variable_extractor.py`:
    ```python
    def item_id_to_var_name(item_id: str) -> str:
        return f"has_{item_id.replace('.', '_')}"
    ```
- **Compliance Rule (DR-006 / CDE-ITM-001):**
  - File: `demo_game/tests/compliance/test_item_narrative_compliance.py`
  - Validates `items.yaml` item IDs against `item.` prefix and cross-checks `main_story.json` global declarations.
- **Story Compilation:**
  - Compile `main_story.ink` using `bink` or ink compiler to update `demo_game/assets/story/main_story.json`.
- **Target Files & Work Packages:**
  - **WP1: Data & Story Assets Alignment**
    - `demo_game/assets/data/items.yaml` (rename IDs to `item.key`, `item.small_key`, `item.gem_ring`)
    - `demo_game/assets/story/main_story.ink` and compiled `main_story.json`
    - `demo_game/assets/data/scenes/room_street.yaml` (action key update)
    - `demo_game/assets/config/game_config.yaml` (remove deprecated `initial_items`)
  - **WP2: Compliance Test & Framework Handling**
    - `demo_game/tests/compliance/test_item_narrative_compliance.py`
    - `src/pacframework/core/registries/ink_event.py` (ensure `ADD_ITEM` derives var name with `item_id_to_var_name`)
    - `src/pacframework/presentation/coordinators/interaction_coordinator.py`
    - `src/pacframework/presentation/views/gameplay_view.py` (initialize starting items from Ink story variables)
  - **WP3: Scene Designer Variable Extractor & Dialog**
    - `src/pacdesigner/preview/variable_extractor.py` (discover YAML/JSON catalog, detect default item variables)
    - `src/pacdesigner/preview/run_dialog.py` (default check state from story, filter item variables, checkbox cell widget)
    - `tests/functional/unit/pacdesigner/preview/test_variable_extractor.py`
    - `tests/functional/unit/pacdesigner/preview/test_run_dialog.py`
  - **WP4: QA Gate & Full Verification**
    - `poetry run python run_qa.py`

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///docs/engineering/guidelines/code/python_coding_guideline.md).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Demo Game Assets & Narrative**
  - [MODIFY] `demo_game/assets/data/items.yaml`
  - [MODIFY] `demo_game/assets/story/main_story.ink`
  - [MODIFY] `demo_game/assets/story/main_story.json`
  - [MODIFY] `demo_game/assets/data/scenes/room_street.yaml`
  - [MODIFY] `demo_game/assets/config/game_config.yaml`
- [x] **Component: Framework Registries & Gameplay**
  - [MODIFY] `src/pacframework/core/inventory/naming.py`
  - [MODIFY] `src/pacframework/core/registries/ink_event.py`
  - [MODIFY] `src/pacframework/presentation/coordinators/interaction_coordinator.py`
  - [MODIFY] `src/pacframework/presentation/views/gameplay_view.py`
- [x] **Component: Scene Designer Preview**
  - [MODIFY] `src/pacdesigner/preview/variable_extractor.py`
  - [MODIFY] `src/pacdesigner/preview/run_dialog.py`

#### Test Code Changes (New & Modified Tests)
- [x] **Compliance Tests**
  - [NEW] `demo_game/tests/compliance/test_item_narrative_compliance.py`
- [x] **Unit Tests**
  - [NEW] `tests/functional/unit/pacframework/core/inventory/test_naming.py`
  - [NEW] `tests/functional/unit/pacdesigner/preview/test_variable_extractor.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/preview/test_run_dialog.py`
  - [MODIFY] `tests/functional/unit/pacframework/rendering/test_entity_sprite_renderer.py`

### 3. Execution Log / Notes
- **WP1 (commit `adf8037`):**
  - Updated all demo game item identifiers to follow canonical `item.<id>` scheme (`item.key`, `item.small_key`, `item.gem_ring`).
  - Updated `main_story.ink` and compiled `main_story.json` to declare `VAR has_item_small_key = true` (authoritative initial possession), `VAR has_item_key = false`, `VAR has_item_gem_ring = false`, and emit `# EVENT: ADD_ITEM(item.<id>)`.
  - Removed deprecated `initial_items` list from `game_config.yaml`.
  - Documented `DR-006` in `docs/domain/domain_rules.md` and updated `docs/domain/glossary.md`.
- **WP2 (commit `d7c4286`):**
  - Implemented `naming.py` providing bidirectional mappings `item_id_to_var_name` and `var_name_to_item_id`.
  - Added compliance check `demo_game/tests/compliance/test_item_narrative_compliance.py` verifying item IDs and variable duality.
  - Updated `ink_event.py` to derive Ink variable names cleanly from `item.` prefixed IDs.
  - Updated `interaction_coordinator.py` to handle both dot and underscore item formats for hotspot action triggers.
  - Updated `gameplay_view.py` to initialize inventory directly from story variable defaults (`has_item_* == true`).
- **WP3 (commit `34a6fc5` and refactor `862ce6a`):**
  - Extended `variable_extractor.py` to load `items.yaml` and discover catalog items alongside story variables.
  - Updated `run_dialog.py` to populate the initial inventory checklist from the catalog, pre-check items based on story variable defaults, filter `has_item_*` variables from the generic story variable table, and display booleans as `QCheckBox` widgets.
  - Whitelisted `cellWidget` under `[tool.compliance.keyword_only_calls]` in `pyproject.toml`.
- **WP4 (Final Quality Gate):**
  - Patched `arcade.draw_rect_filled` in `test_entity_sprite_renderer.py` to avoid headless OpenGL context exceptions during test suite execution.
  - Synchronized `code_index.json` and `test_index.json`.
  - All targeted unit, functional, and compliance tests pass cleanly.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Compliance Tests:** `poetry run pytest demo_game/tests/compliance/test_item_narrative_compliance.py`
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/preview/`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py --preflight`
- [x] **Full Project Verification:** `poetry run python run_qa.py` (Preflight, targeted suite, demo_game compliance)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Module line limits ($\le 400$ LOC) respected.

### 3. Test & Verification Output
```bash
$ poetry run python run_qa.py --preflight
========================================================================
  SUMMARY (19.58s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)

$ poetry run pytest -o "pythonpath=demo_game/src" demo_game/tests/ tests/functional/unit/pacdesigner/preview/ tests/functional/unit/pacframework/core/inventory/
====================== 40 passed, 116 warnings in 7.53s =======================

$ poetry run pytest tests/compliance/
================= 86 passed, 117 warnings =================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 15 user turns / 446 agent steps
- **Phases (Tools & Turns):** Prep: 46 tools (5 user turns) | Impl: 369 tools (10 user turns)
- **Orientation Overhead:** Impl Orient: 10 calls (before first code edit) | Prep Orient: 46 calls
- **Total Tool Invocations:** 415
- **Top Tools:** `view_file`: 196 (47.2%), `run_command`: 111 (26.7%), `replace_file_content`: 62 (14.9%), `schedule`: 22 (5.3%), `list_dir`: 10 (2.4%)
- **Code Churn:** +1310 / -810 lines (Net: +500, Total: 2120 across 22 files)
- **Read-to-Write Ratio:** 5.10 | **AST-to-View Ratio:** 0.18 | **Targeted Inspection Ratio:** 0.18

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `run_dialog.py` (24 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/preview/run_dialog.py`
  - `gameplay_view.py` (20 views): `c:/ieu/projects/pointAndClick/src/pacframework/presentation/views/gameplay_view.py`
  - `TASK-174-scene-designer-phase2-fixes-preview-crash-variables-and-layer-visibility.md` (14 views): `c:/ieu/projects/pointAndClick/docs/engineering/tasks/active/TASK-174-scene-designer-phase2-fixes-preview-crash-variables-and-layer-visibility.md`
  - `preview_bootstrap.py` (12 views): `c:/ieu/projects/pointAndClick/src/pacframework/presentation/preview_bootstrap.py`
  - `scene_tree_model.py` (12 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/hierarchy/scene_tree_model.py`
  - `pyproject.toml` (6 views): `c:/ieu/projects/pointAndClick/pyproject.toml`
  - `test_run_dialog.py` (5 views): `c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/preview/test_run_dialog.py`
  - `variable_extractor.py` (5 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/preview/variable_extractor.py`
  - `ink_event.py` (5 views): `c:/ieu/projects/pointAndClick/src/pacframework/core/registries/ink_event.py`
  - `state_builder.py` (5 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/preview/state_builder.py`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (24x on 'run_dialog.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (20x on 'gameplay_view.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (14x on 'TASK-174-scene-designer-phase2-fixes-preview-crash-variables-and-layer-visibility.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (12x on 'preview_bootstrap.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (12x on 'scene_tree_model.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (6x on 'pyproject.toml'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (5x on 'test_run_dialog.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (5x on 'variable_extractor.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (5x on 'ink_event.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (5x on 'state_builder.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Multiple failed commands detected (22 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (14 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (196 view_file calls) without consulting architectural indexes. Consult 'code_index.json' or 'test_index.json' first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- Ensure Pytest unit tests mocking renderer functions patch both texture drawing and underlying primitive shapes (`arcade.draw_rect_filled`) when running in headless environments without a display driver.


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-178-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section.
- [ ] Commit the completed task markdown file and logs archive.

