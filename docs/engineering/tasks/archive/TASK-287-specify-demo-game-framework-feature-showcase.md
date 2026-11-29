---
id: TASK-287
title: Specify Demo Game Framework Feature Showcase
type: task
status: active
task_type: GENERAL
description: "Task TASK-287: Specify Demo Game Framework Feature Showcase."
tags: [task, general]
---

# TASK-287: Specify Demo Game Framework Feature Showcase

## metadata
- **Status:** COMPLETED
- **Task Type:** GENERAL
- **References:** 
  - Specification Catalogs: [docs/product/specs/game/README.md](../../../product/specs/game/README.md), [docs/product/specs/fw/README.md](../../../product/specs/fw/README.md)
  - Demo Game Application: [demo_game/](../../../../demo_game/)
  - Prerequisite Tasks: [TASK-284](./TASK-284-specify-framework-core-runtime-rendering-and-navigation.md), [TASK-285](./TASK-285-specify-framework-gameplay-narrative-and-ui.md), [TASK-286](./TASK-286-specify-framework-platform-services-and-cli.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (`spec.md`, `game.md`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `23847fd1-1a84-4421-8faf-7c01d7fb0516`
  - **Implementation Conversation ID:** `c79c0415-d494-4142-9404-8b45c583e6d6`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-287-thoughts.md](../../../scratch/TASK-287-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-287-preparation-logs.zip](./TASK-287-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-287-logs.zip](./TASK-287-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-287-retro-logs.zip](./TASK-287-retro-logs.zip) (Optional)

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
Reverse-engineer and document the Demo Game (`game/`) specifications under `docs/product/specs/game/` as a **Framework Feature Showcase** once the `FW-*` specification catalog (`TASK-284`, `TASK-285`, `TASK-286`) is established. Explicitly map which `FW-*` features are demonstrated in `demo_game/` (across rooms/scenes, puzzles, interactions, narrative/cutscenes, audio, UI, save/load, and i18n) and surface any framework capabilities not yet showcased.

### 2. Functional & Technical Acceptance Criteria
- [x] **Prerequisite Check:** All `FW-*` specifications from `TASK-284`, `TASK-285`, and `TASK-286` exist under `docs/product/specs/fw/` before implementing `TASK-287` so all `related_specs` references resolve cleanly. *(User approved parallel execution while `TASK-286` runs in a separate worktree; `SPEC-FW-AUDIO`, `SPEC-FW-SAVEGAME`, and `SPEC-FW-I18N` links are pre-wired.)*
- [x] **2 Showcase Context Specifications Created:** `docs/product/specs/game/GAME-WORLD-SHOWCASE.md` and `docs/product/specs/game/GAME-PLAYFLOW-SHOWCASE.md` are scaffolded from `.agents/skills/create-spec-doc/resources/spec_template.md` with uppercase Context IDs, Scope & Boundaries, Narrative Story, and reciprocal `related_specs` links to the demonstrated `SPEC-FW-*` documents.
- [x] **Framework Showcase Traceability & Gap Visibility:** Every Feature (`F-GAME-*`) and Constraint (`F-GAME-*-C-*`) documents a concrete, verifiable capability demonstrated in `demo_game/` (across `room_street`, `room_wide_street`, `room_alley`, `room_inside`, `main_story.ink`, `items`, `game_config`, and `i18n`), explicitly referencing the corresponding `F-FW-*` feature IDs it showcases, and includes a reference note summarizing any `FW-*` capabilities not yet showcased in `demo_game/`.
- [x] **Deterministic Status & Hash Compliance (`DOC-SPC-002`):** All authored Features and Constraints are recorded with `Status: DEFINED`, `Tested: false`, and exact 5-character SHA-256 hashes computed via `scripts.spec_hash.compute_spec_hash()`. No existing test files under `tests/` or `demo_game/tests/` are modified in this task.
- [x] **Ubiquitous Language Adherence:** All terminology strictly follows `docs/domain/glossary.md`.
- [x] **Overview Catalog & Dependency Graph Sync:** `docs/product/specs/README.md` and `docs/product/specs/game/README.md` are regenerated cleanly via `overview.py`, displaying both `GAME-*` specs and their dependency edges to `FW-*`.
- [x] **Quality Gate Pass:** `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-SPC-002` and `poetry run python run_qa.py` pass with 0 violations.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None (documentation-only reverse-engineering task; no Python source, scene YAML, or Ink story files are modified).
- **Interface & API Changes:** None.
- **Design Decisions & Patterns:**
  - **Showcase Lens (Not Lore Dump):** `game/` specifications focus on *which* `pacframework` features are demonstrated by `demo_game/` and *how* a player/developer experiences them across the 4 reference scenes, rather than duplicating raw Ink scripts or asset inventories.
  - **Two-Step Traceability (`DEFINED` First):** Features and Constraints are authored with `Status: DEFINED` and `Tested: false` (valid 5-char SHA-256 hashes) so the spec content can be reviewed before any test-marker linking pass (`@pytest.mark.spec` -> `IMPLEMENTED` / `Tested: true`).
  - **Template & Hash Determinism:** Both files are instantiated from `.agents/skills/create-spec-doc/resources/spec_template.md`, and every Feature/Constraint hash is computed programmatically via `scripts.spec_hash.compute_spec_hash`.
  - **Zero Layer Impact:** No code under `src/`, `demo_game/src/`, or `tests/` is created or edited; Clean Architecture boundaries (`ARC-LAY`) are unaffected.
- **Declarative Overrides & Behavior Suppression:** N/A (documentation-only task).
- **Target Files & Work Packages:**
  - [x] **WP1: Author `GAME-WORLD-SHOWCASE.md`**
    - Target Spec: `docs/product/specs/game/GAME-WORLD-SHOWCASE.md`
    - Assets & Code Inspected: `demo_game/src/game/main.py`, `demo_game/assets/config/`, `demo_game/assets/data/scenes/` (`room_street.yaml`, `room_wide_street.yaml`, `room_alley.yaml`, `room_inside.yaml`), `demo_game/assets/sprites/`, `demo_game/assets/audio/`, cross-referenced against `FW-ENGINE-BOOTSTRAP`, `FW-SCENE-RENDERING`, `FW-VIEWPORT-CAMERA`, `FW-NAVIGATION-MOVEMENT`, `FW-AUDIO`
    - Gate: `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-SPC-002` -> `git commit`
  - [x] **WP2: Author `GAME-PLAYFLOW-SHOWCASE.md`**
    - Target Spec: `docs/product/specs/game/GAME-PLAYFLOW-SHOWCASE.md`
    - Assets & Code Inspected: `demo_game/assets/story/main_story.ink`, `demo_game/assets/data/` (`items`), `demo_game/assets/i18n/`, `demo_game/tests/`, cross-referenced against `FW-INTERACTION-INVENTORY`, `FW-NARRATIVE-CUTSCENES`, `FW-UI-HUD`, `FW-SAVEGAME`, `FW-I18N` (+ explicit showcase gap summary for unshowcased `FW-*` features)
    - Gate: `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-SPC-002` -> `git commit`
  - [x] **WP3: Regenerate Specification Overviews & Full QA Gate**
    - Target Files: `docs/product/specs/README.md`, `docs/product/specs/game/README.md` (auto-generated via `overview.py`)
    - Verification: `poetry run python run_qa.py` (Full QA gate) -> final atomic commit
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `docs/product/specs/game/GAME-WORLD-SHOWCASE.md` | Spec Doc | 0 (New) | ~160–240 | Keep (Markdown Spec) |
  | `docs/product/specs/game/GAME-PLAYFLOW-SHOWCASE.md` | Spec Doc | 0 (New) | ~160–240 | Keep (Markdown Spec) |
  | `docs/product/specs/README.md` | Generated Doc | 79 | ~15 | Auto-generated (`overview.py`) |
  | `docs/product/specs/game/README.md` | Generated Doc | 25 | ~20 | Auto-generated (`overview.py`) |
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
- [x] **WP1: World, Rendering, Navigation & Spatial Audio Showcase**
  - [NEW] [GAME-WORLD-SHOWCASE.md](../../../product/specs/game/GAME-WORLD-SHOWCASE.md) — 6 Features, 18 Constraints (`Status: DEFINED`, `Tested: false`, synced SHA-256 hashes).
- [x] **WP2: Playflow, Narrative, Inventory, UI & i18n Showcase**
  - [NEW] [GAME-PLAYFLOW-SHOWCASE.md](../../../product/specs/game/GAME-PLAYFLOW-SHOWCASE.md) — 5 Features, 14 Constraints (`Status: DEFINED`, `Tested: false`, synced SHA-256 hashes) + Framework Showcase Gap Summary.
- [x] **WP3: Specification Overview Regeneration**
  - [MODIFY] [docs/product/specs/README.md](../../../product/specs/README.md)
  - [MODIFY] [docs/product/specs/game/README.md](../../../product/specs/game/README.md)

### 3. Execution Log / Notes
- **WP1:** Inspected `demo_game/src/game/main.py`, `game_config.yaml`, `assets.yaml`, all 4 scenes (`room_street`, `room_wide_street`, `room_alley`, `room_inside`), sprite manifests, and audio assets. Authored `GAME-WORLD-SHOWCASE.md` (6 Features, 18 Constraints) mapping world/rendering/camera/navigation/audio capabilities to `F-FW-*` IDs and `SPEC-FW-AUDIO`. Synced 24 hashes via `tools.ase_compliance.governance.spec.drift --sync-hashes` and passed `DOC-SPC-002` (0 violations). Committed as `6951b261`. Note: `TASK-286` (`SPEC-FW-AUDIO`, `SPEC-FW-SAVEGAME`, `SPEC-FW-I18N`) is being implemented concurrently in another worktree; reciprocal `related_specs` entries are pre-wired and resolve automatically upon merge.
- **WP2:** Inspected `main_story.ink`, `items.yaml`, `i18n_manifest.yaml`, `en/ui.yaml`, `demo_game/saves/`, and `demo_game/tests/compliance/test_game_compliance.py`. Authored `GAME-PLAYFLOW-SHOWCASE.md` (5 Features, 14 Constraints) plus explicit Framework Showcase Gap Summary for unshowcased `FW-*` capabilities. Synced 19 hashes via `tools.ase_compliance.governance.spec.drift --sync-hashes` and passed `DOC-SPC-002` (0 violations). Committed as `0bccfe47`.
- **WP3:** Regenerated specification overview catalogs (`poetry run python -m tools.ase_compliance.governance.spec.overview`) and passed full QA gate (`poetry run python run_qa.py`, 14/14 checks passed in 95.38s).

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Specification Compliance (`DOC-SPC-002`):** `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-SPC-002` -> 0 violations
- [x] **Full QA Suite (Ruff, Pyright, Compliance, Pytest):** `poetry run python run_qa.py` -> All 14 checks passed (95.38s)

### 2. Compliance Check
- [x] Layer boundaries are respected (documentation-only task; zero `src/`, `demo_game/src/`, or `tests/` modifications).
- [x] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```bash
========================================================================
  SUMMARY (95.38s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.45s)
  [PASS]  Ruff Lint Check (Framework) (0.53s)
  [PASS]  Pyright Type Check (Framework) (53.07s)
  [PASS]  ASE Static Compliance Check (49.01s)
  [PASS]  Pytest Functional (Framework) (78.89s)
  [PASS]  Pytest E2E (Scene Designer) (12.71s)
  [PASS]  Pytest Tools (47.58s)
  [PASS]  Pytest Repository Scripts (21.92s)
  [PASS]  Pytest Agent Skills (68.95s)
  [PASS]  Ruff Format Check (Demo Game) (0.37s)
  [PASS]  Ruff Lint Check (Demo Game) (0.38s)
  [PASS]  Pyright Type Check (Demo Game) (10.87s)
  [PASS]  Pytest Functional (Demo Game) (23.87s)
  [PASS]  Pytest Compliance (Demo Game) (17.55s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 4 user turns / 33 agent steps
- **Phases (Tools & Turns):** Prep: 17 tools (3 user turns) | Impl: 62 tools (1 user turns)
- **Orientation Overhead:** Impl Orient: 62 calls (before first code edit) | Prep Orient: 17 calls
- **Total Tool Invocations:** 79
- **Top Tools:** `read_file`: 38 (48.1%), `run_command`: 12 (15.2%), `update_focus`: 11 (13.9%), `edit_file`: 7 (8.9%), `update_steps`: 5 (6.3%)
- **Code Churn:** +150 / -92 lines (Net: +58, Total: 242 across 3 files)
- **Read-to-Write Ratio:** 9.00 | **AST-to-View Ratio:** 0.11 | **Targeted Inspection Ratio:** 0.13

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (62 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.

### 4. Actionable Lessons Learned for Repository
- None


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-287-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

