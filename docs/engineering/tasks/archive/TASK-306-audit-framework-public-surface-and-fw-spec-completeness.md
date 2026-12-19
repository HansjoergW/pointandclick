---
id: TASK-306
title: Audit Framework Public Surface and FW Spec Completeness
type: task
status: active
task_type: GENERAL
description: "Task TASK-306: Audit Framework Public Surface and FW Spec Completeness."
tags: [task, general]
---

# TASK-306: Audit Framework Public Surface and FW Spec Completeness

## metadata
- **Status:** COMPLETED
- **Task Type:** GENERAL
- **References:** 
  - Specifications: [fw/README.md](../../../product/specs/fw/README.md) (all `docs/product/specs/fw/FW-*.md`)
  - Prerequisite: Execute after [TASK-305](../active/TASK-305-add-i18n-and-ink-validation-rules-and-warnings-to-pac-testing-plugin-and-modularize-demo-game.md) completes so new `pacframework.testing` capabilities are included.
  - Follow-Up Tasks: [TASK-307](./TASK-307-remediate-fw-spec-gaps-and-add-spec-surface-anti-drift-compliance-rule.md), [TASK-308](./TASK-308-author-framework-user-documentation-from-complete-fw-spec-catalog.md)
  - Active Guidelines: [docs.md](../../guidelines/docs.md), [architecture.md](../../guidelines/architecture.md)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `3c65ec37-1491-458f-93c9-3e96bf1522cd`
  - **Implementation Conversation ID:** `3c65ec37-1491-458f-93c9-3e96bf1522cd`
  - **Retrospective Conversation ID:** `3c65ec37-1491-458f-93c9-3e96bf1522cd`
  - **Design & Thought Log:** [TASK-306-thoughts.md](../../../scratch/TASK-306-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-306-preparation-logs.zip](./TASK-306-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-306-logs.zip](./TASK-306-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-306-retro-logs.zip](./TASK-306-retro-logs.zip) (Optional)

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
Perform a systematic reverse-traceability audit (Public Surface -> `FW-*` Specs) to determine how completely `docs/product/specs/fw/` documents all user-facing functionality of `pacframework` (`src/pacframework/`) and `paccli` (`src/paccli/`), including non-obvious developer capabilities such as `src/pacframework/testing/` (zero-boilerplate pytest plugin, validators, and advisory warnings), CLI commands, declarative YAML/JSON schema contracts, and extension hooks (`EventBus`, registries, builders, UI hooks).

Deliver a structured gap report (`docs/engineering/reports/fw_spec_completeness_audit.md`) classifying every discovered framework capability as `COVERED`, `MISSING_SPEC_CONTEXT` (e.g. `FW-TESTING`), `MISSING_FEATURE_IN_EXISTING_SPEC`, or `INTERNAL_ONLY` to serve as the authoritative input for `TASK-307` and subsequent user documentation in `TASK-308`.

### 2. Functional & Technical Acceptance Criteria
- [x] **Complete Public Surface Inventory:** All packages under `src/pacframework/` and `src/paccli/`, all CLI entrypoints in `pyproject.toml` (`[project.scripts]`), all pytest plugin hooks (`src/pacframework/testing/pytest_plugin.py`), all user-facing Pydantic data models (and schemas exported via `pac schema export`), and all developer extension surfaces (`EventBus` events, `ComponentRegistry`, `GameContextBuilder`/`GameUIBuilder`/`GameEnvironmentBuilder`, UI hooks, and `pacframework.testing` validators/advisories) are inventoried in `docs/engineering/reports/fw_spec_completeness_audit.md`.
- [x] **Reverse-Traceability Mapping (`Public Surface -> FW-*`):** Every inventoried capability is cross-checked against all 12 `FW-*` specs under `docs/product/specs/fw/` (`FW-AUDIO`, `FW-CLI`, `FW-ENGINE-BOOTSTRAP`, `FW-I18N`, `FW-INTERACTION-INVENTORY`, `FW-LPC-CLI`, `FW-NARRATIVE-CUTSCENES`, `FW-NAVIGATION-MOVEMENT`, `FW-SAVEGAME`, `FW-SCENE-RENDERING`, `FW-UI-HUD`, `FW-VIEWPORT-CAMERA`) with exact `F-FW-*` feature IDs recorded where covered.
- [x] **4-Bucket Gap Classification:** Every capability is explicitly classified as `COVERED`, `MISSING_SPEC_CONTEXT`, `MISSING_FEATURE_IN_EXISTING_SPEC` (naming the target `FW-*.md`), or `INTERNAL_ONLY` (with rationale for excluding from user documentation).
- [x] **Actionable Input for `TASK-307` & `TASK-308`:** The report includes a dedicated **Remediation & Ownership Summary** listing: (a) recommended new `FW-*` spec document(s) and their scope, (b) concrete `F-FW-*` feature additions per existing spec, and (c) the proposed initial `package/entrypoint -> FW-*` (or `internal`) ownership table for `TASK-307`'s anti-drift compliance rule.
- [x] **Read-Only Codebase & Compliance Gate:** Zero modifications to production code (`src/`) or tests (`tests/`); `docs/engineering/reports/fw_spec_completeness_audit.md` follows project frontmatter conventions (`type: general`, LF line endings) and passes `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None (read-only analysis task; produces Markdown report only).
- **Interface & API Changes:** None.
- **Design Decisions & Patterns:**
  - **4-Axis Reverse-Traceability Methodology:**
    1. *Axis 1 — Packages, Public Symbols & Entrypoints:* Enumerate all packages/modules in `src/pacframework/` and `src/paccli/` via `ast-inspector` MCP (`ast_get_map`, `ast_get_modules`), `pyproject.toml` (`[project.scripts]`, `[tool.poetry.packages]`), and `src/pacframework/testing/` plugin hooks.
    2. *Axis 2 — Declarative Authoring Contracts:* Inspect all Pydantic configuration/scene/item/sprite/i18n/savegame/cutscene/movement/audio models (and schemas exported by `pac schema export`) plus Ink tags/events to verify every author-facing field/directive is represented in `FW-*` specs.
    3. *Axis 3 — Developer Extension Points:* Inventory `EventBus` event types (`src/pacframework/core/events/`), `ComponentRegistry` (`src/pacframework/core/registries/`), builders (`src/pacframework/builder/`), presentation commands/coordinators/UI hooks (`src/pacframework/presentation/`), and `pacframework.testing` public exports.
    4. *Axis 4 — Parallel Subsystem Audit & Synthesis:* Delegate read-only `research` subagents across bounded slices (`core/`, `presentation/` + `rendering/`, `builder/` + `paccli/` + `testing/`) to cross-check against `docs/product/specs/fw/*.md`, then consolidate and deduplicate into `docs/engineering/reports/fw_spec_completeness_audit.md`.
  - **Report Structure Convention:** Align with `docs/engineering/reports/e2e_fidelity_audit_report.md` (YAML frontmatter `id: DOC-FW-SPEC-COMPLETENESS-AUDIT`, `type: general`, `status: approved`; Executive Summary Scorecard; Per-Subsystem Coverage Matrix; 4-Bucket Gap Catalog; Proposed `TASK-307` Ownership Map).
- **Declarative Overrides & Behavior Suppression:** Not applicable (no runtime code or behavior modified).
- **Target Files & Work Packages:**
  - [x] **WP1: Public Surface Inventory & Parallel Subsystem Audit**
    - Read-Only Inputs: `src/pacframework/`, `src/paccli/`, `pyproject.toml`, `docs/product/specs/fw/*.md`, `docs/product/architecture/module_map.md`
    - Gate: 100% of packages under `src/pacframework/` and `src/paccli/` accounted for across all 4 axes.
  - [x] **WP2: Author `fw_spec_completeness_audit.md` Report**
    - Documentation (NEW): `docs/engineering/reports/fw_spec_completeness_audit.md`
    - Tests: None (documentation-only report; verified by docs compliance rules).
    - Gate: `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: Compliance, Independent Audit & Full Quality Gate**
    - Verification: Independent read-only subagent spot-check of report accuracy against `src/pacframework/`, `src/paccli/`, and `docs/product/specs/fw/` + `poetry run python run_qa.py` (Full monolithic QA gate) -> final atomic commit
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :---: | :---: | :--- |
  | `docs/engineering/reports/fw_spec_completeness_audit.md` | Documentation (NEW) | 0 | ~300 | New report file (no Python source/test files modified) |
- **ADR Reference:** None required (read-only audit report; governance rule design belongs to `TASK-307`).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/docs.md).
*(Read-only audit task; zero modifications under `src/` or `tests/`.)*

### 2. Implementation Checklist & Files Changed

#### Documentation Changes
- [x] **Audit Report (WP2)**
  - [NEW] [fw_spec_completeness_audit.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/reports/fw_spec_completeness_audit.md)

#### Source & Test Code Changes
- [x] None (read-only codebase guarantee verified).

### 3. Execution Log / Notes
- **WP1 Completed:** Audited 100% of all 27 packages (25 under `src/pacframework/` + 2 under `src/paccli/`) plus `src/pacframework/exceptions.py` and `pyproject.toml` entrypoints via 3 parallel read-only `research` subagents (`core/`, `presentation/` + `rendering/`, `builder/` + `paccli/` + `testing/`).
  - **Key Finding 1 (`MISSING_SPEC_CONTEXT`):** `src/pacframework/testing/` (8 modules, ~1,797 LOC, 28 public exports including `pytest_plugin.py`, 11 hard validators, and 5 `PACContentAdvisoryWarning` advisories) has no owning `FW-*` spec (only `validate_i18n_parity` is covered in `FW-I18N-004`). Recommend creating **`SPEC-FW-TESTING`** (`docs/product/specs/fw/FW-TESTING.md`).
  - **Key Finding 2 (`MISSING_FEATURE_IN_EXISTING_SPEC`):** Identified 13 concrete feature/contract gaps across existing `FW-*` specs (most notably `InputActionRegistry`/`KeyBinding` & default shortcuts `P`/`F3`/`F5`/`F9`/`F11`, `SceneDebugRenderer`, `EngineError` exception hierarchy, `PACGameConfig` discovery/sub-config fields, `EventBus` MRO/error-isolation, `InkRunner.choose_choice`, `SceneModel.initial_cutscene`/`cutscenes` & `CutsceneRunner.skip_cutscene`/`stop_cutscene`, `SceneTransitionCoordinator` transition isolation, `SpriteSheetAnimationProvider`/`AnimationAction`, `evaluate_condition` `not` + `has_<item>` fallback, `ItemModel.combinable_with`, `load_data_file` binary-image guard, and `FW-LPC-CLI` stale path/command drift).
  - **Key Finding 3 (`COVERED`):** 14 of 27 packages are fully covered at the package level (`core/assets`, `core/audio`, `core/i18n`, `core/navigation`, `core/navigation/controllers`, `core/savegame`, `presentation`, `presentation/commands`, `presentation/views`, `rendering`, `rendering/drawables`, `builder`, `pacframework/__init__`, `paccli`). (`src/paccli/commands` is classified as `MISSING_FEATURE_IN_EXISTING_SPEC` due to `FW-LPC-CLI` draft drift.)
- **WP2 Completed:** Authored `docs/engineering/reports/fw_spec_completeness_audit.md` (Executive Summary Scorecard, 27-package + entrypoint reverse-traceability matrix, 4-bucket gap catalog, `SPEC-FW-TESTING` breakdown, 13 existing-spec additions/drift fixes, initial YAML `surface_ownership.yaml` proposal for `TASK-307`, and persona-based user doc map for `TASK-308`). Verified via `poetry run python run_qa.py --preflight` (all 8 static checks PASSED in 24.33s).
- **WP3 Completed:**
  - **Independent Read-Only Subagent Spot-Check:** **PASS** — verified 27/27 package completeness, exact scorecard arithmetic (`14 COVERED`, `12 MISSING_FEATURE_IN_EXISTING_SPEC`, `1 MISSING_SPEC_CONTEXT`), 4/4 spot-checked gaps (`pacframework/testing` 8 modules / 1,797 LOC / 28 exports, `SceneDebugRenderer` in `FW-UI-HUD`, `FW-LPC-CLI` stale path/command drift, `InputActionRegistry`/`ControlsConfig` in `FW-ENGINE-BOOTSTRAP`), and zero `src/`/`tests/` edits.
  - **Ink Freshness Note:** First `run_qa.py` run hit a sub-second `git merge` mtime tie on `demo_game/assets/story/main_story.json` vs `scenes/*.ink` (`CDE-INK-003-C-03`). Recompiled `main_story.json` via `inklecate.exe` (zero git content diff) and re-ran `poetry run python run_qa.py` — all 15/15 checks PASSED in 79.47s.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** Full Framework, E2E, Tools, Scripts, Skills, and Demo Game suites -> `poetry run python run_qa.py` (15/15 PASS)
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py` (Ruff, Pyright, ASE Static Compliance PASS)

### 2. Compliance Check
- [x] Layer boundaries are respected (zero modifications under `src/` or `tests/`).
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Independent read-only subagent spot-check passed (`PASS`, 27/27 packages & 4/4 gap claims verified).

### 3. Test & Verification Output
```bash
========================================================================
  SUMMARY (79.47s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.27s)
  [PASS]  Ruff Lint Check (Framework) (0.31s)
  [PASS]  Pyright Type Check (Framework) (39.18s)
  [PASS]  ASE Static Compliance Check (36.95s)
  [PASS]  Pytest Functional (Framework) (51.05s)
  [PASS]  Pytest E2E (Scene Designer) (15.08s)
  [PASS]  Pytest E2E (Framework) (11.03s)
  [PASS]  Pytest Tools (40.19s)
  [PASS]  Pytest Repository Scripts (12.79s)
  [PASS]  Pytest Agent Skills (45.03s)
  [PASS]  Ruff Format Check (Demo Game) (0.23s)
  [PASS]  Ruff Lint Check (Demo Game) (0.21s)
  [PASS]  Pyright Type Check (Demo Game) (6.49s)
  [PASS]  Pytest Functional (Demo Game) (15.96s)
  [PASS]  Pytest Compliance (Demo Game) (11.66s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 9 user turns / 52 agent steps
- **Phases (Tools & Turns):** Prep: 14 tools (3 user turns) | Impl: 72 tools (6 user turns)
- **Orientation Overhead:** Impl Orient: 72 calls (before first code edit) | Prep Orient: 14 calls
- **Total Tool Invocations:** 86
- **Top Tools:** `read_file`: 24 (27.9%), `update_focus`: 20 (23.3%), `run_command`: 19 (22.1%), `edit_file`: 13 (15.1%), `update_steps`: 5 (5.8%)
- **Code Churn:** +31 / -5 lines (Net: +26, Total: 36 across 5 files)
- **Read-to-Write Ratio:** 66.20 | **AST-to-View Ratio:** 0.00 | **Targeted Inspection Ratio:** 0.04

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (72 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High Read-to-Write Ratio (66.2:1). Large amounts of context were read relative to small code changes. Consider AST-first inspection ('inspect-ast' or native MCP tools) to read only targeted symbols.

### 4. Actionable Lessons Learned for Repository
- Parallel read-only `research` subagents partitioned by subsystem slice (`core/`, `presentation/` + `rendering/`, `builder/` + `paccli/` + `testing/`) plus an independent `flash` spot-check verifier enabled 100% 27-package coverage with zero failed edits or commands.
- Watch out for sub-second `git merge`/`git checkout` mtime ties on `demo_game/assets/story/main_story.json` vs `scenes/*.ink` triggering `CDE-INK-003-C-03` (`validate_ink_story_freshness`); consider adding a small mtime tolerance or content-hash check in a future `pacframework.testing` hardening pass.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-306-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

