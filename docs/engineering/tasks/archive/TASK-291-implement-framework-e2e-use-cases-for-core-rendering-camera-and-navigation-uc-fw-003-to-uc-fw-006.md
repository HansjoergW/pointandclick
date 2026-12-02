---
id: TASK-291
title: Implement Framework E2E Use Cases for Core, Rendering, Camera, and Navigation (UC-FW-003 to UC-FW-006)
type: task
status: planned
task_type: GENERAL
description: "Task TASK-291: Implement Framework E2E Use Cases for Core, Rendering, Camera, and Navigation (UC-FW-003 to UC-FW-006)."
tags: [task, general, e2e, pacframework]
---

# TASK-291: Implement Framework E2E Use Cases for Core, Rendering, Camera, and Navigation (UC-FW-003 to UC-FW-006)

## metadata
- **Status:** COMPLETED
- **Task Type:** GENERAL
- **References:** 
  - Prerequisite Task: [TASK-290](../archive/TASK-290-establish-framework-e2e-testing-foundation-and-uc-fw-001-prototype.md)
  - Related Planned Tasks: [TASK-292](./TASK-292-implement-framework-e2e-use-cases-for-gameplay-narrative-and-ui-uc-fw-007-to-uc-fw-009.md), [TASK-293](./TASK-293-implement-framework-e2e-use-cases-for-platform-services-and-cli-uc-fw-010-to-uc-fw-012.md)
  - Target Specifications: [FW-ENGINE-BOOTSTRAP.md](../../../product/specs/fw/FW-ENGINE-BOOTSTRAP.md), [FW-SCENE-RENDERING.md](../../../product/specs/fw/FW-SCENE-RENDERING.md), [FW-VIEWPORT-CAMERA.md](../../../product/specs/fw/FW-VIEWPORT-CAMERA.md), [FW-NAVIGATION-MOVEMENT.md](../../../product/specs/fw/FW-NAVIGATION-MOVEMENT.md)
  - Framework E2E Coverage SSOT: [docs/product/usecases/fw/e2e_coverage.yaml](../../../product/usecases/fw/e2e_coverage.yaml)
  - Active Guidelines: [tests.md](../../guidelines/tests.md) (`CDE-FW-E2E-001`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `1adc00c4-711e-426e-b4cd-4cac3474aab4`
  - **Implementation Conversation ID:** `b0b8fee2-7193-41a7-b323-010446d41e6c`
  - **Retrospective Conversation ID:** `b0b8fee2-7193-41a7-b323-010446d41e6c`
  - **Design & Thought Log:** [TASK-291-thoughts.md](../../../scratch/TASK-291-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-291-preparation-logs.zip](./TASK-291-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-291-logs.zip](./TASK-291-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-291-retro-logs.zip](./TASK-291-retro-logs.zip) (Optional)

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
Implement the pre-authored `DRAFT` Use Cases `UC-FW-003` through `UC-FW-006` (driver extensions, sandbox overlay helpers, automated E2E tests, flipping UC status `draft` → `approved`, and hash-verified `e2e_coverage.yaml` dispositions) to achieve full E2E coverage/disposition accounting across Cluster 1: `FW-ENGINE-BOOTSTRAP`, `FW-SCENE-RENDERING`, `FW-VIEWPORT-CAMERA`, and `FW-NAVIGATION-MOVEMENT`.

### 2. Functional & Technical Acceptance Criteria
- [x] **UC-FW-003 (`Game Developer`):** Implement [UC-FW-003](../../../product/usecases/fw/UC-FW-003-declarative-config-conventions-and-registry.md) in `tests/functional/e2e/pacframework/test_e2e_fw_bootstrap_and_registry.py` and flip its status to `approved`.
- [x] **UC-FW-004 (`Player`):** Implement [UC-FW-004](../../../product/usecases/fw/UC-FW-004-scene-rendering-parallax-and-sprites.md) in `tests/functional/e2e/pacframework/test_e2e_fw_scene_rendering.py` (using sandbox overlay to inject a parallax layer without mutating `tests/functional/support/resources/`) and flip its status to `approved`.
- [x] **UC-FW-005 (`Player`):** Implement [UC-FW-005](../../../product/usecases/fw/UC-FW-005-viewport-letterboxing-and-camera.md) in `tests/functional/e2e/pacframework/test_e2e_fw_viewport_and_camera.py` and flip its status to `approved`.
- [x] **UC-FW-006 (`Player`):** Implement [UC-FW-006](../../../product/usecases/fw/UC-FW-006-walkbox-clamping-pathfinding-and-movement.md) in `tests/functional/e2e/pacframework/test_e2e_fw_navigation_and_movement.py` (using sandbox overlay to inject a `blocks_movement: true` obstacle) and flip its status to `approved`.
- [x] **Coverage SSOT & Compliance:** All constraints in `FW-ENGINE-BOOTSTRAP`, `FW-SCENE-RENDERING`, `FW-VIEWPORT-CAMERA`, and `FW-NAVIGATION-MOVEMENT` are registered in `docs/product/usecases/fw/e2e_coverage.yaml` (`covered`, `implicit`, or `skipped` with exact 5-char SHA hashes), `poetry run python -m tools.ase_compliance e2e-coverage --context fw` passes with 0 integrity errors, and `poetry run python run_qa.py` passes.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None (`docs/` and `tests/` only).
- **Interface & API Changes:**
  - Extend `tests/functional/e2e/pacframework/support/synthetic_game_fixture.py` with `patch_scene_in_sandbox(*, assets_dir: Path, scene_id: str, patcher: Callable[[dict[str, Any]], None]) -> None` to overlay parallax layers or `blocks_movement: true` obstacles per test without mutating shared `tests/functional/support/resources/`.
  - Extend `GameplayAppDriver` (`tests/functional/e2e/pacframework/support/gameplay_driver.py`) with: `resize_window(*, width: int, height: int)`, `get_viewport_rect()`, `get_camera_position()`, `get_camera_zoom()`, `request_camera_zoom(*, zoom: float)`, `request_camera_reset()`, `get_entity_position(*, entity_id: str)`, `get_player_scale()`, `get_player_action()`.
  - Extend `BootstrapAppDriver` (`tests/functional/e2e/pacframework/support/bootstrap_driver.py`) with `write_config_file(...)`, `load_config_from_file(...)`, `register_custom_component(...)`.
- **Design Decisions & Patterns:**
  - **Sandbox Overlay Isolation:** Shared `tests/functional/support/resources/` stays immutable; test-specific scene features (parallax, blocking obstacles) are injected into the copied `tmp_path` sandbox.
  - Strict adherence to `CDE-FW-E2E-001` (`FrameworkE2ETestingRule`): zero direct `arcade` imports, zero `view.on_update` / `time.sleep()`, mandatory `driver.step(...)` and `@pytest.mark.e2e` / `@pytest.mark.usecase("UC-FW-XXX")`, synthetic sandbox only.
  - Pure schema/serialization invariants better verified by unit tests are documented in `e2e_coverage.yaml` under `skipped` with rationale.
- **Target Files & Work Packages:**
  - [x] **WP1: Sandbox Overlays + `UC-FW-003` (`FW-ENGINE-BOOTSTRAP`) & `UC-FW-004` (`FW-SCENE-RENDERING`)**
    - Use Cases (status `draft` → `approved`): `docs/product/usecases/fw/UC-FW-003-declarative-config-conventions-and-registry.md`, `docs/product/usecases/fw/UC-FW-004-scene-rendering-parallax-and-sprites.md`
    - Support & Tests: `tests/functional/e2e/pacframework/support/synthetic_game_fixture.py`, `tests/functional/e2e/pacframework/support/bootstrap_driver.py`, `tests/functional/e2e/pacframework/support/gameplay_driver.py`, `tests/functional/e2e/pacframework/test_e2e_fw_bootstrap_and_registry.py`, `tests/functional/e2e/pacframework/test_e2e_fw_scene_rendering.py`
    - Gate: `poetry run pytest tests/functional/e2e/pacframework/ -v` + `poetry run python run_qa.py --preflight`
  - [x] **WP2: `UC-FW-005` (`FW-VIEWPORT-CAMERA`) & `UC-FW-006` (`FW-NAVIGATION-MOVEMENT`) + `e2e_coverage.yaml`**
    - Use Cases (status `draft` → `approved`) & Coverage: `docs/product/usecases/fw/UC-FW-005-viewport-letterboxing-and-camera.md`, `docs/product/usecases/fw/UC-FW-006-walkbox-clamping-pathfinding-and-movement.md`, `docs/product/usecases/fw/e2e_coverage.yaml`
    - Tests: `tests/functional/e2e/pacframework/test_e2e_fw_viewport_and_camera.py`, `tests/functional/e2e/pacframework/test_e2e_fw_navigation_and_movement.py`
    - Gate: `poetry run pytest tests/functional/e2e/pacframework/ -v` + `poetry run python -m tools.ase_compliance e2e-coverage --context fw`
  - [x] **WP3: Full Quality Gate**
    - Verification: `poetry run python run_qa.py`
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `tests/functional/e2e/pacframework/support/synthetic_game_fixture.py` | Test Support | 65 | ~30 | Keep (~95 LOC) |
  | `tests/functional/e2e/pacframework/support/gameplay_driver.py` | Test Support | 206 | ~80 | Keep (~286 LOC) |
  | `tests/functional/e2e/pacframework/support/bootstrap_driver.py` | Test Support | 133 | ~60 | Keep (~193 LOC) |
  | `tests/functional/e2e/pacframework/test_e2e_fw_bootstrap_and_registry.py` | E2E Test | 0 (new) | ~100 | Keep |
  | `tests/functional/e2e/pacframework/test_e2e_fw_scene_rendering.py` | E2E Test | 0 (new) | ~100 | Keep |
  | `tests/functional/e2e/pacframework/test_e2e_fw_viewport_and_camera.py` | E2E Test | 0 (new) | ~100 | Keep |
  | `tests/functional/e2e/pacframework/test_e2e_fw_navigation_and_movement.py` | E2E Test | 0 (new) | ~110 | Keep |
- **ADR Reference:** None required.

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](../../guidelines/tests.md).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- None (`docs/` and `tests/` only).

#### Test Code Changes (New & Modified Tests)
- [x] **E2E Support & Fixtures**
  - [MODIFY] [synthetic_game_fixture.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacframework/support/synthetic_game_fixture.py) (`patch_scene_in_sandbox`)
  - [MODIFY] [conftest.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacframework/conftest.py) (`gameplay_driver_factory`)
  - [MODIFY] [bootstrap_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacframework/support/bootstrap_driver.py) (`write_config_file`, `load_config_from_file`, `register_custom_component`, `dispatch_hotspot_action`)
  - [MODIFY] [gameplay_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacframework/support/gameplay_driver.py) (`resize_window`, `get_viewport_rect`, `get_camera_position`, `get_camera_zoom`, `request_camera_zoom`, `request_camera_reset`, `get_entity_position`, `get_player_scale`, `get_player_action`)
- [x] **Framework E2E Tests**
  - [NEW] [test_e2e_fw_bootstrap_and_registry.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacframework/test_e2e_fw_bootstrap_and_registry.py) (`UC-FW-003`)
  - [NEW] [test_e2e_fw_scene_rendering.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacframework/test_e2e_fw_scene_rendering.py) (`UC-FW-004`)
  - [NEW] [test_e2e_fw_viewport_and_camera.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacframework/test_e2e_fw_viewport_and_camera.py) (`UC-FW-005`)
  - [NEW] [test_e2e_fw_navigation_and_movement.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacframework/test_e2e_fw_navigation_and_movement.py) (`UC-FW-006`)
- [x] **Use Cases & Coverage SSOT**
  - [MODIFY] [UC-FW-003](../../../product/usecases/fw/UC-FW-003-declarative-config-conventions-and-registry.md), [UC-FW-004](../../../product/usecases/fw/UC-FW-004-scene-rendering-parallax-and-sprites.md), [UC-FW-005](../../../product/usecases/fw/UC-FW-005-viewport-letterboxing-and-camera.md), [UC-FW-006](../../../product/usecases/fw/UC-FW-006-walkbox-clamping-pathfinding-and-movement.md) (`draft` -> `approved`)
  - [MODIFY] [e2e_coverage.yaml](../../../product/usecases/fw/e2e_coverage.yaml)

### 3. Execution Log / Notes
- **WP1:** Extended `synthetic_game_fixture.py` (`patch_scene_in_sandbox`), `conftest.py` (`gameplay_driver_factory`), `bootstrap_driver.py` (`write_config_file`, `load_config_from_file`, `register_custom_component`, `dispatch_hotspot_action`), and `gameplay_driver.py` (`resize_window`, `get_viewport_rect`, `get_camera_position`, `get_camera_zoom`, `request_camera_zoom`, `request_camera_reset`, `get_entity_position`, `get_player_scale`, `get_player_action`). Implemented `UC-FW-003` and `UC-FW-004` E2E tests and approved both use cases.
- **WP2:** Implemented `UC-FW-005` and `UC-FW-006` E2E tests, approved both use cases, and registered all Cluster 1 spec constraints (`FW-ENGINE-BOOTSTRAP`, `FW-SCENE-RENDERING`, `FW-VIEWPORT-CAMERA`, `FW-NAVIGATION-MOVEMENT`) in `docs/product/usecases/fw/e2e_coverage.yaml` with 0 uncovered items.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Framework E2E & Coverage SSOT:** `poetry run pytest tests/functional/e2e/pacframework/ -v` (6 passed) & `poetry run python -m tools.ase_compliance e2e-coverage --context fw` (0 integrity errors)
- [x] **Static Code Analysis & Full QA Gate:** `poetry run python run_qa.py` (all 15 checks passed)

### 2. Compliance Check
- [x] Layer boundaries are respected (`CDE-FW-E2E-001` verified).
- [x] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```bash
========================================================================
  SUMMARY (76.67s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.27s)
  [PASS]  Ruff Lint Check (Framework) (0.27s)
  [PASS]  Pyright Type Check (Framework) (33.54s)
  [PASS]  ASE Static Compliance Check (27.99s)
  [PASS]  Pytest Functional (Framework) (52.04s)
  [PASS]  Pytest E2E (Scene Designer) (8.55s)
  [PASS]  Pytest E2E (Framework) (14.01s)
  [PASS]  Pytest Tools (30.74s)
  [PASS]  Pytest Repository Scripts (15.23s)
  [PASS]  Pytest Agent Skills (62.41s)
  [PASS]  Ruff Format Check (Demo Game) (0.22s)
  [PASS]  Ruff Lint Check (Demo Game) (0.20s)
  [PASS]  Pyright Type Check (Demo Game) (6.87s)
  [PASS]  Pytest Functional (Demo Game) (15.36s)
  [PASS]  Pytest Compliance (Demo Game) (11.14s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 4 user turns / 68 agent steps
- **Phases (Tools & Turns):** Prep: 18 tools (2 user turns) | Impl: 135 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 53 calls (before first code edit) | Prep Orient: 18 calls
- **Total Tool Invocations:** 153
- **Top Tools:** `call_mcp_tool`: 41 (26.8%), `edit_file`: 35 (22.9%), `read_file`: 34 (22.2%), `run_command`: 26 (17.0%), `update_focus`: 8 (5.2%)
- **Code Churn:** +576 / -137 lines (Net: +439, Total: 713 across 14 files)
- **Read-to-Write Ratio:** 5.50 | **AST-to-View Ratio:** 1.21 | **Targeted Inspection Ratio:** 1.24

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (53 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 Multiple failed commands detected (9 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (5 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- Audited against `docs/engineering/lessons_learned.md`: `MovingEntity.current_scale` (vs static `.scale`) and `CameraZoomRequestedEvent` smooth interpolation must be verified via `advance_until` in E2E drivers; no new recurring friction pattern requiring a new guideline entry.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-291-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

