---
id: TASK-246
title: Implement LPC Sprite Creator UI in PacDesigner and CLI Launch
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-246: Implement the 4-column PySide6 LPC Sprite Creator dialog in pacdesigner and its standalone CLI launch command."
tags: [task, feature_implementation, pacdesigner, cli, lpc, sprite-creator]
---

# TASK-246: Implement LPC Sprite Creator UI in PacDesigner and CLI Launch

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Specification (UI): [DSN-LPC-SPRITE-CREATOR.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-LPC-SPRITE-CREATOR.md)
  - Specification (CLI): [FW-LPC-CLI.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/fw/FW-LPC-CLI.md)
  - UI Mockup: [LPC_Sprite_Creator_UI.svg](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/assets/LPC_Sprite_Creator_UI.svg)
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `d4a829fb-a5f4-42b0-88d7-b605e5ce7566`
  - **Implementation Conversation ID:** `d4a829fb-a5f4-42b0-88d7-b605e5ce7566`
  - **Retrospective Conversation ID:** `d4a829fb-a5f4-42b0-88d7-b605e5ce7566`
  - **Design & Thought Log:** [TASK-246-thoughts.md](../../../scratch/TASK-246-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-246-preparation-logs.zip](./TASK-246-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-246-logs.zip](./TASK-246-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-246-retro-logs.zip](./TASK-246-retro-logs.zip) (Optional)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or execute `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py map [package]` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation:** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites strictly via `inspect_ast.py` (`modules`, `symbol`, `find`, `tests`, `signature`, `body`, `imports`, `impact`, `subclasses`, `callers`) or indices (`code_index.json`, `test_index.json`).
  3. **Targeted View Only:** Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited. `view_file` is reserved exclusively for pinpointing exact line ranges immediately before applying edits with `replace_file_content`.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Implement the 4-column PySide6 **LPC Sprite Creator** dialog inside `src/pacdesigner/` and wire up its standalone launch command in `src/pacframework/cli/`. Users can browse, filter, and assemble LPC character layers with a live animation preview (`loop` default), load/save `<id>_definition.yaml`, and export `<id>_sheet.png` + `<id>.yaml` to a chosen directory.

### 2. Functional & Technical Acceptance Criteria
- [ ] **4-Column UI (`pacdesigner`):** Column 1 lists all 23 top-level LPC categories in canonical bottom-to-top Z-order with active sub-layer counts; Column 2 lists sub-layers for the selected main layer; Column 3 lists filtered assets starting with `<Not Selected>`; Column 4 renders a live animation preview (`loop` default at 2.0 FPS, animation dropdown, Play/Pause, Zoom).
- [ ] **Filtering:** Toolbar provides `Character ID`, `Anim Mode` (`Standard Only` 21-row vs. `Extended`), and `Body` (`male`, `female`, `teen`, `muscular`, `pregnant`, `child`). Body-mesh layers filter strictly by body type; head-mounted layers (`hair`, `hat`, `eyes`, `facial`, `beards`) include shared `adult`/unisex styles.
- [ ] **Configurable Assets Path:** LPC spritesheet resources directory is configurable via `--assets-dir <path>` (CLI) and persisted in PacDesigner's saved configuration (defaulting to `localtools/lpc-spritesheets/`).
- [ ] **Load & Export Dialogs:** `Load Definition...` and `Export Sprite` open directory/file dialogs (supporting directory creation) defaulting to the current working directory in CLI mode (unless `--output` is given) or `<project>/assets/sprites/` in PacDesigner.
- [ ] **Export Artifacts:** Exporting generates `<id>_sheet.png`, `<id>_definition.yaml`, and `<id>.yaml` (with `idle_*`, `walk_*`, `wait_*`, and `loop`).
- [ ] **CLI Launch:** `pac editor sprite` (or `pac lpc creator`) launches the `pacdesigner` LPC Sprite Creator dialog standalone, supporting `--assets-dir`, `--definition`, and `--output`, and failing gracefully if the assets directory is missing.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:**
  - `LpcLayerSpec` / `LpcCharacterDefinition` dataclasses in `pacdesigner` representing ordered Z-index layers, sub-layers, and `<id>_definition.yaml` serialization.
- **Interface & API Changes:**
  - `LpcSpriteCreatorDialog(QDialog)` in `src/pacdesigner/sprite_creator/dialog.py` (a dedicated `sprite_creator` package alongside `hierarchy/`, `inspector/`, `preview/`).
  - CLI subcommand in `src/pacframework/cli/` invoking `LpcSpriteCreatorDialog` with `--assets-dir`, `--definition`, and `--output`.
- **Design Decisions & Patterns:**
  - Decompose into focused submodules under `src/pacdesigner/sprite_creator/`: `asset_catalog.py` (scanning & filtering), `layer_model.py` (Z-order & sub-layers), `exporter.py` (`lpcg-build` + `<id>.yaml` & `<id>_definition.yaml` reader/writer), `preview_widget.py` (in-memory `QPainter` layer compositing + `QTimer` frame slicing for instant feedback; `lpcg-build` is invoked only on Export), and `dialog.py` (UI layout & decomposed private helper methods per `CDE-PYT-021`).
  - When `Extended` mode is active, `exporter.py` exports all available animations (standard + extended) into `<id>.yaml`.
  - In standalone CLI mode without `--assets-dir`, fall back directly to `localtools/lpc-spritesheets/` and fail with an actionable error message if missing.
  - Use `QFileDialog` with `QFileDialog.Option.DontUseNativeDialog` or standard Qt dialog helpers in headless tests (`LL-IMP-003`).
- **Declarative Overrides & Behavior Suppression:** None.
- **Target Files & Work Packages:**
  - **WP1: LPC Asset Catalog & Z-Order Layer Model**
    - Source: `src/pacdesigner/sprite_creator/asset_catalog.py`, `layer_model.py`
    - Tests: `tests/functional/unit/pacdesigner/sprite_creator/test_asset_catalog.py`, `test_layer_model.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP2: Definition Loader & Spritesheet/Manifest Exporter**
    - Source: `src/pacdesigner/sprite_creator/exporter.py`
    - Tests: `tests/functional/unit/pacdesigner/sprite_creator/test_exporter.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP3: Live Animation Preview Widget**
    - Source: `src/pacdesigner/sprite_creator/preview_widget.py`
    - Tests: `tests/functional/unit/pacdesigner/sprite_creator/test_preview_widget.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP4: 4-Column PySide6 Dialog & File Dialogs**
    - Source: `src/pacdesigner/sprite_creator/dialog.py`, `__init__.py`
    - Tests: `tests/functional/unit/pacdesigner/sprite_creator/test_dialog.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP5: CLI Launch Command & Full Quality Gate**
    - Source: `src/pacframework/cli/main.py`
    - Tests: `tests/functional/unit/pacframework/cli/test_lpc_cli.py`
    - Gate: `poetry run python run_qa.py`
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/sprite_creator/asset_catalog.py` | Source | 0 (New) | ~180 | Keep |
  | `src/pacdesigner/sprite_creator/layer_model.py` | Source | 0 (New) | ~150 | Keep |
  | `src/pacdesigner/sprite_creator/exporter.py` | Source | 0 (New) | ~180 | Keep |
  | `src/pacdesigner/sprite_creator/preview_widget.py` | Source | 0 (New) | ~160 | Keep |
  | `src/pacdesigner/sprite_creator/dialog.py` | Source | 0 (New) | ~260 | Keep |
  | `tests/functional/unit/pacdesigner/sprite_creator/test_*.py` | Test | 0 (New) | ~150 each | Keep |
- **ADR Reference:** None.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: LPC Sprite Creator (`pacdesigner`)**
  - [NEW] `src/pacdesigner/dialogs/lpc_sprite_creator/asset_catalog.py`
  - [NEW] `src/pacdesigner/dialogs/lpc_sprite_creator/layer_model.py`
  - [NEW] `src/pacdesigner/dialogs/lpc_sprite_creator/exporter.py`
  - [NEW] `src/pacdesigner/dialogs/lpc_sprite_creator/preview_widget.py`
  - [NEW] `src/pacdesigner/dialogs/lpc_sprite_creator/dialog.py`
- [ ] **Component: CLI Launch (`pacframework.cli`)**
  - [MODIFY] `src/pacframework/cli/main.py`

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [NEW] `tests/functional/unit/pacdesigner/dialogs/lpc_sprite_creator/test_asset_catalog.py`
  - [NEW] `tests/functional/unit/pacdesigner/dialogs/lpc_sprite_creator/test_layer_model.py`
  - [NEW] `tests/functional/unit/pacdesigner/dialogs/lpc_sprite_creator/test_exporter.py`
  - [NEW] `tests/functional/unit/pacdesigner/dialogs/lpc_sprite_creator/test_preview_widget.py`
  - [NEW] `tests/functional/unit/pacdesigner/dialogs/lpc_sprite_creator/test_dialog.py`

### 3. Execution Log / Notes
[Developer/Agent notes on any unexpected behavior, technical hurdles, or insights gained during coding]

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/dialogs/lpc_sprite_creator/`
- [ ] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```bash
# Copy and paste the terminal output of the successful test runs here
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 29 user turns / 119 agent steps
- **Phases (Tools & Turns):** Prep: 46 tools (13 user turns) | Impl: 99 tools (16 user turns)
- **Orientation Overhead:** Impl Orient: 26 calls (before first code edit) | Prep Orient: 46 calls
- **Total Tool Invocations:** 145
- **Top Tools:** `run_command`: 55 (37.9%), `edit_file`: 40 (27.6%), `write_file`: 23 (15.9%), `read_file`: 22 (15.2%), `search_web`: 3 (2.1%)
- **Code Churn:** +1230 / -205 lines (Net: +1025, Total: 1435 across 23 files)
- **Read-to-Write Ratio:** 1.40 | **AST-to-View Ratio:** 0.00 | **Targeted Inspection Ratio:** 0.00

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (26 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json', 'test_index.json', or MCP tools to map symbols and tests rapidly.
- 💡 Frequent file re-editing detected (8 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (22 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- None


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-246-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

