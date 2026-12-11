---
id: TASK-302
title: Remediate Framework Runtime and Platform E2E Coverage (All 11 FW Specs) and Lock Strict Compliance
type: task
status: planned
task_type: GENERAL
description: "Task TASK-302: Remediate Framework Runtime and Platform E2E Coverage (All 11 FW Specs) and Lock Strict Compliance."
tags: [task, general]
---

# TASK-302: Remediate Framework Runtime and Platform E2E Coverage (All 11 FW Specs) and Lock Strict Compliance

## metadata
- **Status:** PLANNED
- **Task Type:** GENERAL
- **References:** 
  - Prerequisite Tasks: [TASK-299](./TASK-299-enforce-e2e-fidelity-compliance-harden-shared-drivers-and-remediate-dsn-command-undo-and-dsn-shell.md), [TASK-300](./TASK-300-remediate-designer-core-authoring-e2e-coverage-dsn-hierarchy-dsn-inspector-dsn-canvas.md), [TASK-301](./TASK-301-remediate-designer-workspace-and-tooling-e2e-coverage-dsn-project-io-dsn-preview-runner-dsn-lpc-sprite-creator.md)
  - Target Specifications: `docs/product/specs/fw/` (all 11 active `FW-*` specs, excluding unimplemented `FW-LPC-CLI`)
  - Coverage SSOT: [fw/e2e_coverage.yaml](../../../product/usecases/fw/e2e_coverage.yaml)
  - Active Guidelines: [tests.md](../../guidelines/tests.md) (`CDE-FW-E2E-001`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `080bd158-bef1-40b9-9542-89e8b7b4a868`
  - **Implementation Conversation ID:** `None`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-302-thoughts.md](../../../scratch/TASK-302-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-302-preparation-logs.zip](./TASK-302-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-302-logs.zip](./TASK-302-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-302-retro-logs.zip](./TASK-302-retro-logs.zip) (Optional)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST MCP -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or call `call_mcp_tool(ServerName="ast-inspector", ToolName="ast_get_map", Arguments={})` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation (MCP Primary):** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites directly via `call_mcp_tool(ServerName="ast-inspector", ...)` (`ast_get_map`, `ast_get_modules`, `ast_find_symbol`, `ast_get_outline`, `ast_get_imports`, `ast_get_signature`, `ast_get_body`, `ast_get_callers`, `ast_get_subclasses`, `ast_get_impact`, `ast_find_tests`, `ast_get_test_func`). Fall back to `inspect_ast.py` CLI only if the MCP server is unavailable.
  3. **Targeted View Only:** Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited. `view_file` is reserved exclusively for pinpointing exact line ranges immediately before applying edits with `replace_file_content`.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)
<!--
To be filled out during the task planning phase and frozen after review. 
No modifications allowed during implementation without moving the task back to UNDER_REVIEW.
-->

### 1. Goal
Close the E2E fidelity gap across all 11 active Framework specifications (currently ~41/99 claimed constraints genuinely verified), eliminate false `implicit` claims in `docs/product/usecases/fw/e2e_coverage.yaml`, register missing `FW-NARRATIVE-CUTSCENES-005-C-005/006` constraints, and remove the temporary `TASK-299` E2E fidelity compliance allowlist so strict AST enforcement holds repository-wide.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Gameplay, Narrative & UI (`FW-NARRATIVE-CUTSCENES`, `FW-INTERACTION-INVENTORY`, `FW-UI-HUD`):** Real dialog choice clicks drive `NarrativeCoordinator` (no driver-reimplemented Ink loop); real `InventoryLayout` slot clicks exercise matching `use_*` item-on-hotspot patterns; `SaveLoadModalUI` and `PauseModalUI` buttons are exercised; click-consumption and modal simulation-freeze are asserted; `005-C-005`/`005-C-006` are tracked and false `004-C-003` implicit claim is fixed.
- [ ] **Rendering, Camera & Navigation (`FW-SCENE-RENDERING`, `FW-VIEWPORT-CAMERA`, `FW-NAVIGATION-MOVEMENT`):** Headless `on_draw()` / draw-pipeline execution verifies depth sorting, parallax, and `visible_if`; zoomed clicks unproject accurately; camera clamping asserts void-free bounds (`[213.33, 426.67]`); timed zoom interpolation, 4-way `Direction`, real obstacle detour/clamping, and mid-walk path interruption are verified.
- [ ] **Platform Services & CLI (`FW-AUDIO`, `FW-SAVEGAME`, `FW-I18N`, `FW-ENGINE-BOOTSTRAP`, `FW-CLI`):** Automatic dialogue ducking restoration and directional pan assertions pass; `SaveMetadataModel` fields, mutated-inventory reload, and real missing-slot event dispatch are verified; UI/narrative localization updates and nested YAML catalogs are exercised; real non-default config overrides, event priority ordering, and Pydantic `ValidationError` are tested; `pac preview` flag/precedence branches and valid `pac sprite build` are verified.
- [ ] Temporary E2E fidelity compliance allowlist from `TASK-299` is completely removed and `poetry run python run_qa.py` passes at 100% strictness.

### 3. Architecture & Design Specification (The "Design-Freeze")
<!-- 
To be elaborated and frozen during task review (review-task), including exact Module Size Pre-Flight Check LOC counts for all target FW E2E test files.
-->
- **Data Model Changes:** None (tests & `fw/e2e_coverage.yaml` only).
- **Interface & API Changes:** None planned (builds on hardened `GameplayAppDriver` / `UiAppDriver` / `PlatformAppDriver` from `TASK-299`).
- **Design Decisions & Patterns:** Keep all Framework E2E tests headless-safe and `pytest-xdist` isolated (`LL-IMP-025`, `LL-IMP-026`).
- **Declarative Overrides & Behavior Suppression:** N/A.
- **Target Files & Work Packages:**
  - [ ] **WP1: Remediate Gameplay, Narrative & UI E2E Coverage (`FW-NARRATIVE-CUTSCENES`, `FW-INTERACTION-INVENTORY`, `FW-UI-HUD`)**
    - Docs: `docs/product/usecases/fw/e2e_coverage.yaml`
    - Tests: `tests/functional/e2e/pacframework/test_e2e_fw_narrative_and_cutscenes.py`, `tests/functional/e2e/pacframework/test_e2e_fw_interaction_and_inventory.py`, `tests/functional/e2e/pacframework/test_e2e_fw_ui_and_hud.py`
    - Gate: Targeted E2E pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [ ] **WP2: Remediate Rendering, Camera & Navigation E2E Coverage (`FW-SCENE-RENDERING`, `FW-VIEWPORT-CAMERA`, `FW-NAVIGATION-MOVEMENT`)**
    - Tests: `tests/functional/e2e/pacframework/test_e2e_fw_scene_rendering.py`, `tests/functional/e2e/pacframework/test_e2e_fw_viewport_and_camera.py`, `tests/functional/e2e/pacframework/test_e2e_fw_navigation_and_movement.py`
    - Gate: Targeted E2E pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [ ] **WP3: Remediate Platform Services & CLI E2E Coverage (`FW-AUDIO`, `FW-SAVEGAME`, `FW-I18N`, `FW-ENGINE-BOOTSTRAP`, `FW-CLI`)**
    - Tests: `tests/functional/e2e/pacframework/test_e2e_fw_audio.py`, `tests/functional/e2e/pacframework/test_e2e_fw_savegame_and_i18n.py`, `tests/functional/e2e/pacframework/test_e2e_fw_bootstrap_and_registry.py`, `tests/functional/e2e/pacframework/test_e2e_fw_sdk_bootstrap.py`, `tests/functional/e2e/pacframework/test_e2e_fw_cli.py`
    - Gate: Targeted E2E pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [ ] **WP4: Remove Temporary Compliance Allowlist & Run Full Quality Gate**
    - Verification: Remove `TASK-299` allowlist entries + `poetry run python run_qa.py` -> final atomic commit
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  <!--
  Mandatory line count check for all targeted source AND test files.
  Tiered thresholds: <= 500 lines (green zone), 500-800 lines (advisory zone), > 800 lines (hard ceiling).
  Proactive decomposition: If any target file is >= 500 LOC or new additions will push it > 600-700 LOC,
  evaluate cohesion and decompose into dedicated submodules or split test scenario files upfront.
  -->
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/...` | Source | ... | ... | Keep / Split |
  | `tests/...` | Test | ... | ... | Keep / Split |
- **ADR Reference:** [Link to ADR if a complex/wide-reaching architecture change is introduced]

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///path/to/guidelines).
*(If deviations were necessary, document them here explicitly with justification)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: [Component Name]**
  - [NEW/MODIFY/DELETE] [filename.py](file:///absolute/path/to/file.py)

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [NEW/MODIFY/DELETE] [test_filename.py](file:///absolute/path/to/test_filename.py)
- [ ] **Integration & Smoke Tests**
  - [NEW/MODIFY/DELETE] [test_it_filename.py](file:///absolute/path/to/test_it_filename.py)

### 3. Execution Log / Notes
[Developer/Agent notes on any unexpected behavior, technical hurdles, or insights gained during coding]

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [ ] **Unit Tests:** [Description & Command] -> `poetry run pytest tests/`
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
<!--
Automatically populated by finalize-task or filled out during task closing.
Captures quantitative efficiency metrics, detected hotspots/loops, and actionable learnings.
-->

### 1. Quantitative Metrics
<!-- Rendered from TaskEfficiencyReport (Steps, Turns, Tool Breakdown, Ratios) -->
- **Turns & Steps:** [Turns / Tool Calls]
- **Tool Distribution:** [Tool Percentages]
- **Code Churn:** [Lines added/deleted/net]

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:** [Files inspected >= 4 times]
- **Inspection Loops:** [Repeated identical view ranges or redundant AST queries]

### 3. Detected Recurrences & Lessons Evaluated
- [Known operational friction patterns cross-referenced against docs/engineering/lessons_learned.md]

### 4. Actionable Lessons Learned for Repository
<!-- Candidate learnings to be synchronized with docs/engineering/lessons_learned.md -->
- None

---

## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-302-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

