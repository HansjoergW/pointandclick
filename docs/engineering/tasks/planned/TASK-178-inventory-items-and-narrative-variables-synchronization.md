---
id: TASK-178
title: inventory-items-and-narrative-variables-synchronization
type: task
status: PLANNED
task_type: FEATURE_IMPLEMENTATION
description: "Synchronize inventory items with narrative state variables, load items from both YAML and JSON, enforce canonical naming convention (has_<item_id>), and unify RunConfigurationDialog item selection with narrative variables."
tags: [task, feature_implementation, inventory, narrative, ink, preview, pacdesigner, run-dialog]
---

# TASK-178: Inventory Items and Narrative Variables Synchronization

## metadata
- **Status:** PLANNED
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
Currently, inventory state and narrative story variables are managed in parallel: the engine tracks an inventory list (`inventory: list[str]`), while Ink stories track boolean variables (`has_<item_id> = true/false`). Furthermore, in `RunConfigurationDialog`, the initial inventory checklist was empty because `variable_extractor.py` only scanned `items.json` (expecting a dictionary map) rather than supporting `items.yaml` (which uses list format `items: [ {id, name, ...} ]`).
The goal of this task is to:
1. Make item discovery in `variable_extractor.py` robust by supporting both `items.yaml` and `items.json` through `load_data_file` and `InventoryDatabaseModel`.
2. Establish a clear architectural rule that every item in the game database canonically corresponds to narrative variable `has_<item_id>`.
3. In `RunConfigurationDialog`, present an intuitive, unified UI: keep the dedicated inventory checklist populated from `items.yaml`/`items.json`, filter out raw `has_<item_id>` variables from the general narrative variables table to avoid clutter and contradictory state, and synchronize the two so that checking an item sets both the initial inventory and the corresponding `has_<item_id>` narrative variable.
4. Render boolean state flags in the narrative table with interactive `QCheckBox` cell widgets instead of raw text `"true"`/`"false"`.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Item Catalog Discovery:** `discover_item_catalog` parses `items.yaml`, `items.yml`, and `items.json` located in `assets/data/` or `demo_game/assets/data/` using `load_data_file` and `InventoryDatabaseModel`.
- [ ] **Dialog Population:** `RunConfigurationDialog` populates the "Initial Inventory" checklist with all items defined in the project's item database (`demo_game/assets/data/items.yaml`).
- [ ] **Variable Table Filtering & Checkboxes:**
  - Variables matching known item IDs (`has_<item_id>`) are automatically excluded from the "Narrative State Flags" table and managed exclusively through the "Initial Inventory" checklist.
  - Boolean variables in the table render with an interactive `QCheckBox`.
- [ ] **State Synchronization:** Checking/unchecking an item in the Initial Inventory checklist automatically sets the corresponding narrative variable `has_<item_id>` in the output `PreviewConfigModel.narrative_variables` and includes the item ID in `PreviewConfigModel.inventory`.
- [ ] **Ink Event Consistency:** Narrative event `ADD_ITEM(item_id)` and any removal handlers maintain the invariant that possessing `item_id` in inventory is reflected in variable `has_<item_id>`.
- [ ] **Automated Tests:** Unit tests verify item discovery for both YAML and JSON formats, filtering of item variables in `RunConfigurationDialog`, typed variable table widgets (checkbox for bool), and correct extraction of synchronized `PreviewConfigModel`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Item Discovery Contract:**
  - `discover_item_catalog` in `src/pacdesigner/preview/variable_extractor.py`:
    - Searches candidate paths: `project_root / "assets" / "data" / items.{yaml,yml,json}` and `project_root / "demo_game" / "assets" / "data" / items.{yaml,yml,json}`.
    - Loads data via `load_data_file` from `pacframework.core.json.loader`.
    - Parses items into a dictionary `{item.id: item.name}`.
- **Narrative Variable Filtering & Synchronization Contract:**
  - When `RunConfigurationDialog._populate_variables()` runs:
    - It queries `catalog = discover_item_catalog(...)`.
    - It builds a set of item variable names: `item_var_names = {f"has_{item_id}" for item_id in catalog}`.
    - Any story variable whose name is in `item_var_names` is omitted from `_vars_table` to prevent duplication and clutter.
    - In `get_preview_config()`:
      - Iterates through `_item_list`: for each item with `checkState() == Qt.CheckState.Checked`, appends `item_id` to `selected_items` and sets `variables[f"has_{item_id}"] = True`. For unchecked items that exist in the catalog, explicitly ensures `variables[f"has_{item_id}"] = False`.
      - Incorporates all other custom variables edited in `_vars_table`.
- **Type-Aware Checkbox Controls:**
  - In `_vars_table`, boolean variables render with a centered `QCheckBox` widget via `setCellWidget`.
- **Target Files & Work Packages:**
  - **WP1: Item Catalog Discovery & Loader Unification**
    - Source: `src/pacdesigner/preview/variable_extractor.py` (current LOC: 148, safe under 400 ceiling)
    - Tests: `tests/functional/unit/pacdesigner/preview/test_variable_extractor.py`
  - **WP2: Run Configuration Dialog Synchronization, Filtering & Checkboxes**
    - Source: `src/pacdesigner/preview/run_dialog.py` (current LOC: 207, safe under 400 ceiling)
    - Tests: `tests/functional/unit/pacdesigner/preview/test_run_dialog.py`
  - **WP3: Full Regression & Quality Gate**
    - Verification: `poetry run python run_qa.py`

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///docs/engineering/guidelines/code/python_coding_guideline.md).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Item Discovery & Variable Extractor**
  - [MODIFY] `src/pacdesigner/preview/variable_extractor.py`
- [ ] **Component: Run Configuration Dialog**
  - [MODIFY] `src/pacdesigner/preview/run_dialog.py`

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [NEW] `tests/functional/unit/pacdesigner/preview/test_variable_extractor.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/preview/test_run_dialog.py`

### 3. Execution Log / Notes
*(To be populated during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/preview/`
- [ ] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py --preflight`
- [ ] **Full Project Verification:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets the framework's threshold requirements (90%+).
- [ ] Module line limits ($\le 400$ LOC) respected.

### 3. Test & Verification Output
```bash
# Terminal output will be pasted here upon completion
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **Turns & Steps:**
- **Tool Distribution:**
- **Code Churn:**

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:**
- **Inspection Loops:**

### 3. Detected Recurrences & Lessons Evaluated
- None

### 4. Actionable Lessons Learned for Repository
- None

---

## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-178-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section.
- [ ] Commit the completed task markdown file and logs archive.
