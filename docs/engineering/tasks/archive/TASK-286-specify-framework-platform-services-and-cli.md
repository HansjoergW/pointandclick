---
id: TASK-286
title: Specify Framework Platform Services and CLI
type: task
status: active
task_type: GENERAL
description: "Task TASK-286: Specify Framework Platform Services and CLI."
tags: [task, general]
---

# TASK-286: Specify Framework Platform Services and CLI

## metadata
- **Status:** COMPLETED
- **Task Type:** GENERAL
- **References:** 
  - Specification Catalog: [docs/product/specs/fw/README.md](../../../product/specs/fw/README.md), [FW-LPC-CLI.md](../../../product/specs/fw/FW-LPC-CLI.md)
  - Subsystem Architecture: [audio.md](../../../product/architecture/subsystems/audio.md), [save_and_load.md](../../../product/architecture/subsystems/save_and_load.md), [cli.md](../../../product/architecture/subsystems/cli.md)
  - Related Planned Tasks: [TASK-284](./TASK-284-specify-framework-core-runtime-rendering-and-navigation.md), [TASK-285](./TASK-285-specify-framework-gameplay-narrative-and-ui.md), [TASK-287](./TASK-287-specify-demo-game-framework-feature-showcase.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (`spec.md`, `architecture.md`, `code.md`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `23847fd1-1a84-4421-8faf-7c01d7fb0516`
  - **Implementation Conversation ID:** `48c44076-3f83-4a4b-a808-0eabce5079ba`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-286-thoughts.md](../../../scratch/TASK-286-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-286-preparation-logs.zip](./TASK-286-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-286-logs.zip](./TASK-286-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-286-retro-logs.zip](./TASK-286-retro-logs.zip) (Optional)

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
Reverse-engineer and document the third batch of user-facing Framework (`fw/`) context specifications under `docs/product/specs/fw/` from `src/pacframework/` and `src/paccli/`:
- **`FW-AUDIO`**: Multi-bus audio playback (music, ambient, SFX), scene music/ambient transitions & crossfades, distance-based spatial attenuation for scene emitters, and volume/mute controls.
- **`FW-SAVEGAME`**: Save slots, metadata (timestamps/labels), and full runtime state serialization & restoration (active scene, player position, inventory, Ink story state).
- **`FW-I18N`**: Localization manifests & language catalogs, runtime language switching, translation key resolution/fallbacks, and translation completeness validation (`pacframework.testing`).
- **`FW-CLI`**: General `pac` developer CLI commands (`info`, `preview`, `schema`, `sprite`), cleanly linked/aligned with existing [FW-LPC-CLI.md](../../../product/specs/fw/FW-LPC-CLI.md).

### 2. Functional & Technical Acceptance Criteria
- [x] **4 Context Specifications Created:** `docs/product/specs/fw/FW-AUDIO.md`, `FW-SAVEGAME.md`, `FW-I18N.md`, and `FW-CLI.md` are scaffolded from `.agents/skills/create-spec-doc/resources/spec_template.md` with uppercase Context IDs, `status: COMPLETED` (or `DRAFT` if unreviewed), Scope & Boundaries, Narrative Story, and `related_specs` cross-links (including links to Batch 1/2 `FW-*` specs).
- [x] **Alignment with `FW-LPC-CLI.md`:** Existing `docs/product/specs/fw/FW-LPC-CLI.md` is cross-linked from `FW-CLI.md` (and updated with a reciprocal `related_specs: SPEC-FW-CLI` entry if needed, without altering its existing feature hashes).
- [x] **User-Facing Reverse-Engineering Accuracy:** Every Feature (`F-FW-<CONTEXT>-XXX`) and Constraint (`F-FW-<CONTEXT>-XXX-C-YYY`) describes observable capabilities from a **Game Developer** or **Player** perspective, verified against `src/pacframework/`, `src/paccli/`, and subsystem docs (no hallucinated or unimplemented capabilities presented as existing).
- [x] **Deterministic Status & Hash Compliance (`DOC-SPC-002`):** All newly authored Features and Constraints are recorded with `Status: DEFINED`, `Tested: false`, and exact 5-character SHA-256 hashes computed via `scripts.spec_hash.compute_spec_hash()`. No existing test files under `tests/` are modified in this task.
- [x] **Ubiquitous Language Adherence:** All terminology strictly follows `docs/domain/glossary.md`.
- [x] **Overview Catalog & Dependency Graph Sync:** `docs/product/specs/README.md` and `docs/product/specs/fw/README.md` are regenerated cleanly via `overview.py`, displaying all `FW-*` specs and their inter-spec dependencies.
- [x] **Quality Gate Pass:** `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-SPC-002` and `poetry run python run_qa.py` pass with 0 violations.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None (documentation-only reverse-engineering task; no Python source or JSON/YAML schema files are modified).
- **Interface & API Changes:** None.
- **Design Decisions & Patterns:**
  - **User-Facing Specification Lens:** Features and Constraints capture observable runtime service and CLI contracts (audio buses/attenuation/crossfades, save slot serialization/restoration, localization catalogs/language switching/validation, and `pac` CLI commands) rather than internal private class mechanics.
  - **Two-Step Traceability (`DEFINED` First):** Features and Constraints are authored with `Status: DEFINED` and `Tested: false` (valid 5-char SHA-256 hashes) so the spec content can be reviewed by the user before a dedicated test-marker linking pass (`@pytest.mark.spec` -> `IMPLEMENTED` / `Tested: true`).
  - **Template & Hash Determinism:** All 4 new files are instantiated from `.agents/skills/create-spec-doc/resources/spec_template.md`, and every Feature/Constraint hash is computed programmatically via `scripts.spec_hash.compute_spec_hash`.
  - **Zero Layer Impact:** No code under `src/` or `tests/` is created or edited; Clean Architecture boundaries (`ARC-LAY`) are unaffected.
- **Declarative Overrides & Behavior Suppression:** N/A (documentation-only task).
- **Target Files & Work Packages:**
  - [x] **WP1: Author `FW-AUDIO.md`**
    - Target Spec: `docs/product/specs/fw/FW-AUDIO.md`
    - Codebase & Docs Inspected (via `ast-inspector` MCP): `src/pacframework/core/audio/`, `src/pacframework/presentation/coordinators/` (`GameplayAudioCoordinator`), `docs/product/architecture/subsystems/audio.md`
    - Gate: `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-SPC-002` -> `git commit`
  - [x] **WP2: Author `FW-SAVEGAME.md`**
    - Target Spec: `docs/product/specs/fw/FW-SAVEGAME.md`
    - Codebase & Docs Inspected (via `ast-inspector` MCP): `src/pacframework/core/savegame/`, `src/pacframework/presentation/coordinators/`, `docs/product/architecture/subsystems/save_and_load.md`
    - Gate: `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-SPC-002` -> `git commit`
  - [x] **WP3: Author `FW-I18N.md`**
    - Target Spec: `docs/product/specs/fw/FW-I18N.md`
    - Codebase & Docs Inspected (via `ast-inspector` MCP): `src/pacframework/core/i18n/`, `src/pacframework/testing/` (i18n validation helpers)
    - Gate: `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-SPC-002` -> `git commit`
  - [x] **WP4: Author `FW-CLI.md` & Cross-Link `FW-LPC-CLI.md`**
    - Target Specs: `docs/product/specs/fw/FW-CLI.md` (new), `docs/product/specs/fw/FW-LPC-CLI.md` (optional `related_specs` link only)
    - Codebase & Docs Inspected (via `ast-inspector` MCP): `src/paccli/` (`main.py`, `info.py`, `preview.py`, `schema.py`, `sprite.py`, `lpc_creator.py`), `docs/product/architecture/subsystems/cli.md`
    - Gate: `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-SPC-002` -> `git commit`
  - [x] **WP5: Regenerate Specification Overviews & Full QA Gate**
    - Target Files: `docs/product/specs/README.md`, `docs/product/specs/fw/README.md` (auto-generated via `overview.py`)
    - Verification: `poetry run python run_qa.py` (Full QA gate) -> final atomic commit
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `docs/product/specs/fw/FW-AUDIO.md` | Spec Doc | 0 (New) | ~160–220 | Keep (Markdown Spec) |
  | `docs/product/specs/fw/FW-SAVEGAME.md` | Spec Doc | 0 (New) | ~140–200 | Keep (Markdown Spec) |
  | `docs/product/specs/fw/FW-I18N.md` | Spec Doc | 0 (New) | ~120–180 | Keep (Markdown Spec) |
  | `docs/product/specs/fw/FW-CLI.md` | Spec Doc | 0 (New) | ~140–200 | Keep (Markdown Spec) |
  | `docs/product/specs/fw/FW-LPC-CLI.md` | Spec Doc | 63 | ~2 | Keep (`related_specs` link only) |
  | `docs/product/specs/README.md` | Generated Doc | 79 | ~25 | Auto-generated (`overview.py`) |
  | `docs/product/specs/fw/README.md` | Generated Doc | 28 | ~25 | Auto-generated (`overview.py`) |
- **ADR Reference:** None required (no architectural changes).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](../../guidelines/).
*(Documentation-only reverse-engineering task; no `src/` or `tests/` files modified. All hashes synced deterministically via `tools.ase_compliance.governance.spec.drift`.)*

### 2. Implementation Checklist & Files Changed

#### Specification & Documentation Changes
- [x] **WP1: Audio Specification**
  - [NEW] [FW-AUDIO.md](../../../product/specs/fw/FW-AUDIO.md) — 4 Features, 14 Constraints (`DEFINED` / `Tested: false`, 18 hashes synced)
- [x] **WP2: Savegame Specification**
  - [NEW] [FW-SAVEGAME.md](../../../product/specs/fw/FW-SAVEGAME.md) — 4 Features, 13 Constraints (`DEFINED` / `Tested: false`, 17 hashes synced)
- [x] **WP3: I18N Specification**
  - [NEW] [FW-I18N.md](../../../product/specs/fw/FW-I18N.md) — 4 Features, 12 Constraints (`DEFINED` / `Tested: false`, 16 hashes synced)
- [x] **WP4: CLI Specification & Cross-Link**
  - [NEW] [FW-CLI.md](../../../product/specs/fw/FW-CLI.md) — 4 Features, 12 Constraints (`DEFINED` / `Tested: false`, 16 hashes synced)
  - [MODIFY] [FW-LPC-CLI.md](../../../product/specs/fw/FW-LPC-CLI.md) — Added reciprocal `SPEC-FW-CLI` cross-link only (existing feature hashes untouched)
- [x] **WP5: Specification Overviews**
  - [MODIFY] [docs/product/specs/README.md](../../../product/specs/README.md) — Auto-regenerated via `tools.ase_compliance.governance.spec.overview`
  - [MODIFY] [docs/product/specs/fw/README.md](../../../product/specs/fw/README.md) — Auto-regenerated via `tools.ase_compliance.governance.spec.overview`

#### Test Code Changes (New & Modified Tests)
- None (documentation-only specification task; test marker linking deferred to dedicated pass).

### 3. Execution Log / Notes
- Created feature branch `feat/task-286-fw-platform-specs` and moved `TASK-286` to `docs/engineering/tasks/active/`.
- WP1 (`04de07ef`): Authored `FW-AUDIO.md` from `src/pacframework/core/audio/`, `GameplayAudioCoordinator`, `AudioConfig`, and `docs/product/architecture/subsystems/audio.md`. Synced 18 hashes; `DOC-SPC-002` passed (0 violations).
- WP2 (`273e5d29`): Authored `FW-SAVEGAME.md` from `src/pacframework/core/savegame/`, `SaveLoadCoordinator`, and `docs/product/architecture/subsystems/save_and_load.md`. Synced 17 hashes; `DOC-SPC-002` passed (0 violations).
- WP3 (`0f44585c`): Authored `FW-I18N.md` from `src/pacframework/core/i18n/` and `src/pacframework/testing/validators_i18n.py`. Synced 16 hashes; `DOC-SPC-002` passed (0 violations).
- WP4 (`d209f236`): Authored `FW-CLI.md` from `src/paccli/` (`main.py`, `info.py`, `schema.py`, `preview.py`, `sprite.py`) and `docs/product/architecture/subsystems/cli.md`, and added reciprocal `SPEC-FW-CLI` cross-link in `FW-LPC-CLI.md`. Synced 16 hashes; `DOC-SPC-002` passed (0 violations).
- WP5: Regenerated `docs/product/specs/README.md` and `docs/product/specs/fw/README.md` via `tools.ase_compliance.governance.spec.overview`; executing full QA gate (`run_qa.py`).

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Compliance Check (`DOC-SPC-002`):** `python -m tools.ase_compliance check --stage qa --rule DOC-SPC-002` -> `[PASS] 0 violations found`
- [x] **Static Code Analysis & Full QA Suite:** `poetry run python run_qa.py` (Framework & Demo Game) -> All 14/14 checks passed (`87.92s`).

### 2. Compliance Check
- [x] Layer boundaries are respected (documentation-only task; 0 violations in ASE Static Compliance Check).
- [x] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```text
[PASS]  Ruff Format Check (Framework) (0.41s)
[PASS]  Ruff Lint Check (Framework) (0.39s)
[PASS]  Pyright Type Check (Framework) --venvpath C:\ieu\projects\pointAndClick: 0 errors, 0 warnings, 0 informations
[PASS]  ASE Static Compliance Check (30.99s)
[PASS]  Pytest Functional (Framework) (86.54s)
[PASS]  Pytest E2E (Scene Designer) (10.09s)
[PASS]  Pytest Tools (57.28s)
[PASS]  Pytest Repository Scripts (25.03s)
[PASS]  Pytest Agent Skills (58.23s)
[PASS]  Ruff Format Check (Demo Game) (0.38s)
[PASS]  Ruff Lint Check (Demo Game) (0.43s)
[PASS]  Pyright Type Check (Demo Game) --venvpath C:\ieu\projects\pointAndClick: 0 errors, 0 warnings, 0 informations
[PASS]  Pytest Functional (Demo Game) (28.98s)
[PASS]  Pytest Compliance (Demo Game) (18.76s)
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
- In Windows git worktrees with long paths, `poetry install` fails on `pyside6-essentials` due to Windows MAX_PATH; linking the main repository `.venv` via a directory junction (`mklink /J .venv C:\ieu\projects\pointAndClick\.venv`) keeps git clean and allows `run_qa.py` and Pyright to pass natively.
- Deterministic specification hash synchronization is built into `tools.ase_compliance.governance.spec.drift._sync_single_spec_file` (avoiding manual PowerShell backtick escaping pitfalls).
- In fresh git worktrees, `TableManager` opens an empty untracked SQLite efficiency DB (`DEFAULT_DB_PATH`) and triggers a full historical `sync_all()` git backfill (~10+ min); copying the DB from the main worktree unblocks finalization, and `TableManager`/`EfficiencyDatabase` should be updated to resolve the shared DB via `git rev-parse --git-common-dir`.

---

## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-286-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

