---
id: TASK-332
title: Implement Parallax Layer Coverage Validator and Advisory Check
type: task
status: validating
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-332: Implement Parallax Layer Coverage Validator and Advisory Check."
tags: [task, feature_implementation]
---

# TASK-332: Implement Parallax Layer Coverage Validator and Advisory Check

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Specification: [FW-TESTING.md](../../../product/specs/fw/FW-TESTING.md) (`F-FW-TESTING-002-C-008`, `F-FW-TESTING-004-C-004`), [FW-SCENE-RENDERING.md](../../../product/specs/fw/FW-SCENE-RENDERING.md) (`F-FW-SCENE-RENDERING-002-C-005`, `F-FW-SCENE-RENDERING-006-C-004`)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (`CDE-PYT-018`, `CDE-TST-001`, `CDE-TST-011`, `DOC-SPC-002`, `DOC-SPC-006`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `951f4996-8a04-4c4d-9c79-cfcd6afc93e9`
  - **Implementation Conversation ID:** `951f4996-8a04-4c4d-9c79-cfcd6afc93e9`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-332-thoughts.md](../../../scratch/TASK-332-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-332-preparation-logs.zip](./TASK-332-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-332-logs.zip](./TASK-332-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-332-retro-logs.zip](./TASK-332-retro-logs.zip) (Optional)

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
Add automated parallax layer coverage validation to `pacframework.testing` so scrolling Scenes cannot accidentally ship with under-sized non-repeating parallax images that expose blank viewport gaps at camera scroll extremes. Full-span background layers (`z_index < 0`, `visible_if is None`, zero axis offset) fail hard (`DOC-PRX-001`), while foreground, offset, or conditional layers emit a non-blocking `PACContentAdvisoryWarning` (`ADV-PRX-001`).

### 2. Functional & Technical Acceptance Criteria
- [x] `validate_parallax_layer_coverage(*, config: PACGameConfig) -> None` inspects all discovered Scene Bundles under `config.scenes_dir`, reads each layer image's intrinsic dimensions via Pillow, computes canonical world-space dimensions via `calculate_parallax_layer_size`, and raises `AssertionError` if any non-repeating full-span background layer (`z_index < 0`, `visible_if is None`, zero axis offset) fails to cover the camera scroll span (`scaled_w < virtual_width + max(0.0, (world_width - virtual_width) * scroll_factor_x)` for X when `not repeat_x`, and symmetrically for Y when `world_height > virtual_height` and `not repeat_y`).
- [x] `check_parallax_layer_coverage_advisories(*, config: PACGameConfig) -> list[str]` emits `PACContentAdvisoryWarning` (and returns findings) when any non-repeating foreground (`z_index >= 0`), offset (`offset_x != 0` / `offset_y != 0`), or conditional (`visible_if is not None`) parallax layer does not cover the full camera scroll span along an unrepeated axis.
- [x] Layers with `repeat_x=True` skip horizontal coverage checks; layers with `repeat_y=True` skip vertical coverage checks. Missing image files are skipped cleanly (already reported by `validate_scene_bundles`).
- [x] Both functions are exported from `pacframework.testing` (`__all__`) and auto-collected by `PACComplianceFile` in `pytest_plugin.py` (`test_parallax_layer_coverage` / `DOC-PRX-001` and `test_advisory_parallax_layer_coverage` / `ADV-PRX-001`).
- [x] All new/updated constraints (`F-FW-TESTING-002-C-008`, `F-FW-TESTING-004-C-004`) are covered by targeted unit tests with `@pytest.mark.spec(...)` markers, synced to `IMPLEMENTED` / `true` in `FW-TESTING.md`, and pass `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")
#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `F-FW-TESTING-002-C-008` | Constraint | Hard validator `validate_parallax_layer_coverage` (`DOC-PRX-001`) for full-span background parallax layers | [x] | [x] | [x] |
| `F-FW-TESTING-004-C-004` | Constraint | Advisory check `check_parallax_layer_coverage_advisories` (`ADV-PRX-001`) for foreground/offset/conditional parallax layers | [x] | [x] | [x] |

- **Data Model Changes:** None (uses existing `SceneModel`, `SceneryLayerModel`, `WorldBoundsModel`, and `PACGameConfig.resolution`).
- **Interface & API Changes:**
  - New module `src/pacframework/testing/validators_parallax.py`:
    - `validate_parallax_layer_coverage(*, config: PACGameConfig) -> None`
    - `check_parallax_layer_coverage_advisories(*, config: PACGameConfig) -> list[str]`
  - Re-exported in `src/pacframework/testing/__init__.py` (`__all__`).
  - Registered in `src/pacframework/testing/pytest_plugin.py`:
    - `test_parallax_layer_coverage` (`DOC-PRX-001`) in `PACComplianceFile._collect_config_items`
    - `test_advisory_parallax_layer_coverage` (`ADV-PRX-001`) in `PACComplianceFile._collect_advisory_items`
- **Design Decisions & Patterns:**
  - Shared internal coverage inspection helper (`_collect_parallax_coverage_findings`) computes exact camera-extreme bounds from `ParallaxSceneryRenderer.draw_layers` (`x_left = vis_min * (1 - s) + offset`) using `calculate_parallax_layer_size` from `pacframework.rendering.layout` (single source of truth) and classifies findings into `(hard_errors, advisories)` so hard validation and advisory checking never drift.
  - Epsilon tolerance `1e-3` px prevents false failures from floating-point division in aspect-ratio height fitting.
  - Dedicated module `validators_parallax.py` keeps `validators_scenes.py` and `validators_advisories.py` focused and avoids duplication.
- **Declarative Overrides & Behavior Suppression:** None.
- **Target Files & Work Packages:**
  - [x] **WP1: Parallax Coverage Validator & Unit Tests**
    - Source: `src/pacframework/testing/validators_parallax.py`
    - Tests: `tests/functional/unit/pacframework/testing/test_validators_parallax.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: Pytest Plugin Wiring, Package Exports & Plugin Tests**
    - Source: `src/pacframework/testing/__init__.py`, `src/pacframework/testing/pytest_plugin.py`
    - Tests: `tests/functional/unit/pacframework/testing/test_pytest_plugin.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: Compliance, Independent Audit & Full Quality Gate**
    - Sync `FW-TESTING.md` constraint statuses (`IMPLEMENTED` / `true`), run independent read-only subagent audit, execute `poetry run python run_qa.py` -> final atomic commit.
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :---: | :---: | :--- |
  | `src/pacframework/testing/validators_parallax.py` | Source | 0 (New) | ~160 | Keep (green zone) |
  | `src/pacframework/testing/__init__.py` | Source | 93 | +6 | Keep (green zone) |
  | `src/pacframework/testing/pytest_plugin.py` | Source | 516 | +20 | Keep (cohesive collector, ~536 LOC < 800 ceiling) |
  | `tests/functional/unit/pacframework/testing/test_validators_parallax.py` | Test | 0 (New) | ~260 | Keep (green zone) |
  | `tests/functional/unit/pacframework/testing/test_pytest_plugin.py` | Test | 560 | +20 | Keep (~580 LOC < 800 ceiling) |
- **ADR Reference:** None required (extends existing `FW-TESTING` validator architecture).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](../../guidelines/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Parallax Coverage Validation (`pacframework.testing`)**
  - [NEW] [validators_parallax.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/testing/validators_parallax.py)
  - [MODIFY] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/testing/__init__.py)
  - [MODIFY] [pytest_plugin.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/testing/pytest_plugin.py)
  - [MODIFY] [scene.yaml](file:///c:/ieu/projects/pointAndClick/demo_game/assets/scenes/wild_west/room_wild_west/scene.yaml) (adjusted `layer_2` `scroll_factor_x` from `0.6` to `0.5` to fix real `68.3px` parallax gap caught by `DOC-PRX-001`)
  - [MODIFY] [content-validation-and-testing.md](file:///c:/ieu/projects/pointAndClick/docs/user/framework/qa-engineer/content-validation-and-testing.md), [README.md](file:///c:/ieu/projects/pointAndClick/docs/user/framework/README.md), [art-bible-and-assets.md](file:///c:/ieu/projects/pointAndClick/docs/user/gamedev/art-bible-and-assets.md) (documented `DOC-PRX-001`, `ADV-PRX-001`, and the parallax width formula)
  - [MODIFY] [create-task/SKILL.md](file:///c:/ieu/projects/pointAndClick/.agents/skills/create-task/SKILL.md), [implement-task/SKILL.md](file:///c:/ieu/projects/pointAndClick/.agents/skills/implement-task/SKILL.md), [AGENTS.md](file:///c:/ieu/projects/pointAndClick/.agents/AGENTS.md) (added mandatory `docs/user/` synchronization checks to task planning, implementation, audit, and documentation review)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] [test_validators_parallax.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/testing/test_validators_parallax.py)
  - [MODIFY] [test_pytest_plugin.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/testing/test_pytest_plugin.py)

### 3. Execution Log / Notes
- Implemented `validate_parallax_layer_coverage` (`DOC-PRX-001`) and `check_parallax_layer_coverage_advisories` (`ADV-PRX-001`) sharing `_collect_parallax_coverage_findings` and `calculate_parallax_layer_size` from `pacframework.rendering.layout`.
- Verified 100% statement coverage (82/82) on `validators_parallax.py` and 22/22 passing unit tests across `test_validators_parallax.py` and `test_pytest_plugin.py`.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** Targeted `test_validators_parallax.py` (8 passed, 100% coverage on `validators_parallax.py`) and `test_pytest_plugin.py` (14 passed) -> `poetry run pytest tests/functional/unit/pacframework/testing/test_validators_parallax.py tests/functional/unit/pacframework/testing/test_pytest_plugin.py`
- [x] **Static Code Analysis & Full QA Gate:** All 15 checks passed -> `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+; `validators_parallax.py` at 100%).
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline (**PASS** across parallax math, `FW-TESTING` spec alignment, and engineering guardrails).

### 3. Test & Verification Output
```bash
========================================================================
  SUMMARY (94.77s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.32s)
  [PASS]  Ruff Lint Check (Framework) (0.36s)
  [PASS]  Pyright Type Check (Framework) (43.19s)
  [PASS]  ASE Static Compliance Check (46.48s)
  [PASS]  Pytest Functional (Framework) (57.36s)
  [PASS]  Pytest E2E (Scene Designer) (18.73s)
  [PASS]  Pytest E2E (Framework) (15.72s)
  [PASS]  Pytest Tools (48.17s)
  [PASS]  Pytest Repository Scripts (14.78s)
  [PASS]  Pytest Agent Skills (50.23s)
  [PASS]  Ruff Format Check (Demo Game) (0.23s)
  [PASS]  Ruff Lint Check (Demo Game) (0.22s)
  [PASS]  Pyright Type Check (Demo Game) (6.50s)
  [PASS]  Pytest Functional (Demo Game) (17.29s)
  [PASS]  Pytest Compliance (Demo Game) (13.32s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 8 user turns / 69 agent steps
- **Phases (Tools & Turns):** Prep: 66 tools (3 user turns) | Impl: 65 tools (5 user turns)
- **Orientation Overhead:** Impl Orient: 2 calls (before first code edit) | Prep Orient: 66 calls
- **Total Tool Invocations:** 131
- **Top Tools:** `read_file`: 28 (21.4%), `run_command`: 26 (19.8%), `call_mcp_tool`: 23 (17.6%), `edit_file`: 23 (17.6%), `update_focus`: 20 (15.3%)
- **Code Churn:** +830 / -210 lines (Net: +620, Total: 1040 across 16 files)
- **Read-to-Write Ratio:** 1.60 | **AST-to-View Ratio:** 0.82 | **Targeted Inspection Ratio:** 0.86

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file re-editing detected (4 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- User documentation (`docs/user/`) synchronization was missing from `create-task`, `implement-task`, and `AGENTS.md` Section 2.5; resolved immediately inline during `TASK-332` so future feature/constraint tasks explicitly plan and audit affected user guides.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-332-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

