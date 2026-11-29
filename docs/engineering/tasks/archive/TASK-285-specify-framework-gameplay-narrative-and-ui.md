---
id: TASK-285
title: Specify Framework Gameplay Narrative and UI
type: task
status: planned
task_type: GENERAL
description: "Task TASK-285: Specify Framework Gameplay Narrative and UI."
tags: [task, general]
---

# TASK-285: Specify Framework Gameplay Narrative and UI

## metadata
- **Status:** COMPLETED
- **Task Type:** GENERAL
- **References:** 
  - Specification Catalog: [docs/product/specs/fw/README.md](../../../product/specs/fw/README.md)
  - Subsystem Architecture: [interactions_and_hotspots.md](../../../product/architecture/subsystems/interactions_and_hotspots.md), [narrative_and_cutscenes.md](../../../product/architecture/subsystems/narrative_and_cutscenes.md), [ui_and_inventory.md](../../../product/architecture/subsystems/ui_and_inventory.md), [gui.md](../../../product/architecture/subsystems/gui.md)
  - Related Planned Tasks: [TASK-284](./TASK-284-specify-framework-core-runtime-rendering-and-navigation.md), [TASK-286](./TASK-286-specify-framework-platform-services-and-cli.md), [TASK-287](./TASK-287-specify-demo-game-framework-feature-showcase.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (`spec.md`, `architecture.md`, `code.md`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `23847fd1-1a84-4421-8faf-7c01d7fb0516`
  - **Implementation Conversation ID:** `02584b83-0931-4de4-a252-51e92b31bf5e`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-285-thoughts.md](../../../scratch/TASK-285-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-285-preparation-logs.zip](./TASK-285-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-285-logs.zip](./TASK-285-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-285-retro-logs.zip](./TASK-285-retro-logs.zip) (Optional)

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
Reverse-engineer and document the second batch of user-facing Framework (`fw/`) context specifications under `docs/product/specs/fw/` from the existing `src/pacframework/` codebase and test suite:
- **`FW-INTERACTION-INVENTORY`**: Interactive hotspots, hover feedback, walk-to-interact, Verb Coin / action selection, Inventory Items (pickup, inspect, combine, use-on-hotspot), and presentation command dispatch.
- **`FW-NARRATIVE-CUTSCENES`**: Ink narrative execution (`bink`), branching dialogue & choices, story flags/state bindings, and non-interactive Cutscene ActionLists (input lock, sequenced camera/audio/animation/dialogue steps).
- **`FW-UI-HUD`**: Built-in UI sections (Title/Main Menu, Pause/Settings Menu, Inventory Bar, Dialog/Subtitle overlay, Verb Coin UI, tooltips), UI input routing, and custom UI extension hooks.

### 2. Functional & Technical Acceptance Criteria
- [x] **3 Context Specifications Created:** `docs/product/specs/fw/FW-INTERACTION-INVENTORY.md`, `FW-NARRATIVE-CUTSCENES.md`, and `FW-UI-HUD.md` are scaffolded from `.agents/skills/create-spec-doc/resources/spec_template.md` with uppercase Context IDs, `status: COMPLETED` (or `DRAFT` if unreviewed), Scope & Boundaries, Narrative Story, and `related_specs` cross-links (including links to Batch 1 `FW-*` specs).
- [x] **User-Facing Reverse-Engineering Accuracy:** Every Feature (`F-FW-<CONTEXT>-XXX`) and Constraint (`F-FW-<CONTEXT>-XXX-C-YYY`) describes observable capabilities from a **Game Developer** or **Player** perspective, verified against the actual `src/pacframework/` implementation and subsystem docs (no hallucinated or unimplemented capabilities presented as existing).
- [x] **Deterministic Status & Hash Compliance (`DOC-SPC-002`):** All authored Features and Constraints are recorded with `Status: DEFINED`, `Tested: false`, and exact 5-character SHA-256 hashes computed via `scripts.spec_hash.compute_spec_hash()`. No existing test files under `tests/` are modified in this task.
- [x] **Ubiquitous Language Adherence:** All terminology strictly follows `docs/domain/glossary.md` (e.g., `Hotspot`, `Verb Coin`, `Inventory Item`, `Inventory State`, `ActionList / Cutscene Queue`, `Scene`).
- [x] **Overview Catalog & Dependency Graph Sync:** `docs/product/specs/README.md` and `docs/product/specs/fw/README.md` are regenerated cleanly via `overview.py`, displaying all 3 new `FW-*` specs and their inter-spec dependencies.
- [x] **Quality Gate Pass:** `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-SPC-002` and `poetry run python run_qa.py` pass with 0 violations.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None (documentation-only reverse-engineering task; no Python source or JSON/YAML schema files are modified).
- **Interface & API Changes:** None.
- **Design Decisions & Patterns:**
  - **User-Facing Specification Lens:** Features and Constraints capture observable gameplay and authoring contracts (hotspot interactions, Verb Coin actions, inventory manipulation, Ink dialogue/story state, cutscene sequencing, built-in HUD/menu sections, and custom UI hooks) rather than internal private class mechanics.
  - **Two-Step Traceability (`DEFINED` First):** Features and Constraints are authored with `Status: DEFINED` and `Tested: false` (valid 5-char SHA-256 hashes) so the spec content can be reviewed by the user before a dedicated test-marker linking pass (`@pytest.mark.spec` -> `IMPLEMENTED` / `Tested: true`).
  - **Template & Hash Determinism:** All 3 files are instantiated from `.agents/skills/create-spec-doc/resources/spec_template.md`, and every Feature/Constraint hash is computed programmatically via `scripts.spec_hash.compute_spec_hash`.
  - **Zero Layer Impact:** No code under `src/` or `tests/` is created or edited; Clean Architecture boundaries (`ARC-LAY`) are unaffected.
- **Declarative Overrides & Behavior Suppression:** N/A (documentation-only task).
- **Target Files & Work Packages:**
  - [x] **WP1: Author `FW-INTERACTION-INVENTORY.md`**
    - Target Spec: `docs/product/specs/fw/FW-INTERACTION-INVENTORY.md`
    - Codebase & Docs Inspected (via `ast-inspector` MCP): `src/pacframework/core/inventory/`, `src/pacframework/presentation/coordinators/` (`InteractionCoordinator`), `src/pacframework/presentation/commands/`, `docs/product/architecture/subsystems/interactions_and_hotspots.md`, `docs/product/architecture/subsystems/ui_and_inventory.md`
    - Gate: `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-SPC-002` -> `git commit`
  - [x] **WP2: Author `FW-NARRATIVE-CUTSCENES.md`**
    - Target Spec: `docs/product/specs/fw/FW-NARRATIVE-CUTSCENES.md`
    - Codebase & Docs Inspected (via `ast-inspector` MCP): `src/pacframework/core/narrative/` (`InkRunner`, `CutsceneRunner`, `CutsceneContext`), `src/pacframework/presentation/coordinators/` (`NarrativeCoordinator`), `docs/product/architecture/subsystems/narrative_and_cutscenes.md`
    - Gate: `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-SPC-002` -> `git commit`
  - [x] **WP3: Author `FW-UI-HUD.md`**
    - Target Spec: `docs/product/specs/fw/FW-UI-HUD.md`
    - Codebase & Docs Inspected (via `ast-inspector` MCP): `src/pacframework/presentation/ui/`, `src/pacframework/presentation/views/gameplay_view.py`, `docs/product/architecture/subsystems/gui.md`, `docs/product/architecture/subsystems/ui_and_inventory.md`
    - Gate: `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-SPC-002` -> `git commit`
  - [x] **WP4: Regenerate Specification Overviews & Full QA Gate**
    - Target Files: `docs/product/specs/README.md`, `docs/product/specs/fw/README.md` (auto-generated via `overview.py`)
    - Verification: `poetry run python run_qa.py` (Full QA gate) -> final atomic commit
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `docs/product/specs/fw/FW-INTERACTION-INVENTORY.md` | Spec Doc | 0 (New) | ~180–250 | Keep (Markdown Spec) |
  | `docs/product/specs/fw/FW-NARRATIVE-CUTSCENES.md` | Spec Doc | 0 (New) | ~180–250 | Keep (Markdown Spec) |
  | `docs/product/specs/fw/FW-UI-HUD.md` | Spec Doc | 0 (New) | ~180–260 | Keep (Markdown Spec) |
  | `docs/product/specs/README.md` | Generated Doc | 79 | ~20 | Auto-generated (`overview.py`) |
  | `docs/product/specs/fw/README.md` | Generated Doc | 28 | ~20 | Auto-generated (`overview.py`) |
- **ADR Reference:** None required (no architectural changes).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](../../guidelines/).

### 2. Implementation Checklist & Files Changed

#### Specification & Documentation Changes
- [x] **WP1: Interactions, Hotspots, Inventory & Command Dispatch**
  - [NEW] [FW-INTERACTION-INVENTORY.md](../../../product/specs/fw/FW-INTERACTION-INVENTORY.md) — 6 Features, 18 Constraints (`Status: DEFINED`, `Tested: false`, synced SHA-256 hashes).
- [x] **WP2: Narrative Execution, Ink Events & Cutscene ActionLists**
  - [NEW] [FW-NARRATIVE-CUTSCENES.md](../../../product/specs/fw/FW-NARRATIVE-CUTSCENES.md) — 5 Features, 15 Constraints (`Status: DEFINED`, `Tested: false`, synced SHA-256 hashes).
- [x] **WP3: UI Layering, Built-In HUD, Modal Dialogs & Custom UI Hooks**
  - [NEW] [FW-UI-HUD.md](../../../product/specs/fw/FW-UI-HUD.md) — 5 Features, 13 Constraints (`Status: DEFINED`, `Tested: false`, synced SHA-256 hashes).
- [x] **WP4: Specification Overview Regeneration**
  - [MODIFY] [docs/product/specs/README.md](../../../product/specs/README.md)
  - [MODIFY] [docs/product/specs/fw/README.md](../../../product/specs/fw/README.md)

### 3. Execution Log / Notes
- **WP1:** Verified actual implementation via `ast-inspector` MCP (`InventoryManager`, `HotspotModel`, `SceneManager.get_hotspot_at`, `SceneInteractionHandler`, `InteractionCoordinator`, `HotspotActionRegistry`, `presentation/commands`). Confirmed direct-click priority resolution (`talk`, `use`, `look`, `walk`) and item-on-hotspot fallback (`action_failed_sound` + `fallback_use_item_payload`) rather than an unimplemented Verb Coin overlay. Synced hashes via `tools.ase_compliance.governance.spec.drift --sync-hashes` and passed `DOC-SPC-002` (0 violations). Committed as `7eb8ca47`.
- **WP2:** Inspected `InkRunner`, `CutsceneRunner`, `InkEventRegistry`, `cutscene_handlers.py`, and `NarrativeCoordinator` via `ast-inspector` MCP. Documented Ink story loading/evaluation, variable/state persistence, 13 built-in Ink events, immediate vs. deferred `CHANGE_SCENE` dispatch, and declarative ActionList steps including `parallel`/`sequential` composition. Passed `DOC-SPC-002` (0 violations). Committed as `8c581c77`.
- **WP3:** Inspected `presentation/ui/` (`PriorityUIManager`, `UIElementProtocol`, `HUDVisibilityController`, `DefaultInventoryUI`, `DefaultMenuUI`, `DefaultDialogUI`, `PauseModalUI`, `SaveLoadModalUI`, `ArcadeGUIElement`). Documented Z-order layering, modal focus stack gameplay pause, edge-hover hysteresis, built-in HUD/modal panels, and dual canvas + `arcade.gui` extensibility. Passed `DOC-SPC-002` (0 violations). Committed as `516dc4b7`.
- **WP4:** Regenerated specification overview catalogs (`poetry run python -m tools.ase_compliance.governance.spec.overview`) and passed full QA gate (`poetry run python run_qa.py`, 14/14 checks passed in 103.02s).

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Specification Compliance (`DOC-SPC-002`):** `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-SPC-002` -> 0 violations
- [x] **Full QA Suite (Ruff, Pyright, Compliance, Pytest):** `poetry run python run_qa.py` -> All 14 checks passed (103.02s)

### 2. Compliance Check
- [x] Layer boundaries are respected (documentation-only task; zero `src/` or `tests/` modifications).
- [x] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```bash
========================================================================
  SUMMARY (103.02s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.55s)
  [PASS]  Ruff Lint Check (Framework) (0.57s)
  [PASS]  Pyright Type Check (Framework) (59.87s)
  [PASS]  ASE Static Compliance Check (55.10s)
  [PASS]  Pytest Functional (Framework) (87.61s)
  [PASS]  Pytest E2E (Scene Designer) (11.99s)
  [PASS]  Pytest Tools (56.13s)
  [PASS]  Pytest Repository Scripts (29.37s)
  [PASS]  Pytest Agent Skills (74.82s)
  [PASS]  Ruff Format Check (Demo Game) (0.44s)
  [PASS]  Ruff Lint Check (Demo Game) (0.43s)
  [PASS]  Pyright Type Check (Demo Game) (10.19s)
  [PASS]  Pytest Functional (Demo Game) (28.46s)
  [PASS]  Pytest Compliance (Demo Game) (22.09s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 4 user turns / 35 agent steps
- **Phases (Tools & Turns):** Prep: 17 tools (3 user turns) | Impl: 68 tools (1 user turns)
- **Orientation Overhead:** Impl Orient: 68 calls (before first code edit) | Prep Orient: 17 calls
- **Total Tool Invocations:** 85
- **Top Tools:** `call_mcp_tool`: 32 (37.6%), `read_file`: 15 (17.6%), `run_command`: 13 (15.3%), `update_focus`: 9 (10.6%), `update_steps`: 6 (7.1%)
- **Code Churn:** +146 / -76 lines (Net: +70, Total: 222 across 4 files)
- **Read-to-Write Ratio:** 3.70 | **AST-to-View Ratio:** 2.13 | **Targeted Inspection Ratio:** 2.20

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (68 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.

### 4. Actionable Lessons Learned for Repository
- Inspecting actual coordinator and registry implementations via `ast-inspector` MCP (`InteractionCoordinator`, `InkEventRegistry`, `CutsceneStepRegistry`, `PriorityUIManager`) prevented reverse-engineering drift from aspirational subsystem docs (e.g., confirming direct-click verb priority and item-on-hotspot fallback rather than an unimplemented Verb Coin overlay).
- Clean execution across all 4 WPs with 0 QA retries and 0 `DOC-SPC-002` compliance violations (`lessons_learned.md` audited for `TASK-285`).


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-285-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

