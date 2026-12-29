---
id: TASK-332
title: Implement Parallax Layer Coverage Validator and Advisory Check
type: task
status: in_progress
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-332: Implement Parallax Layer Coverage Validator and Advisory Check."
tags: [task, feature_implementation]
---

# TASK-332: Implement Parallax Layer Coverage Validator and Advisory Check

## metadata
- **Status:** IN_PROGRESS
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
- [ ] `validate_parallax_layer_coverage(*, config: PACGameConfig) -> None` inspects all discovered Scene Bundles under `config.scenes_dir`, reads each layer image's intrinsic dimensions via Pillow, computes canonical world-space dimensions via `calculate_parallax_layer_size`, and raises `AssertionError` if any non-repeating full-span background layer (`z_index < 0`, `visible_if is None`, zero axis offset) fails to cover the camera scroll span (`scaled_w < virtual_width + max(0.0, (world_width - virtual_width) * scroll_factor_x)` for X when `not repeat_x`, and symmetrically for Y when `world_height > virtual_height` and `not repeat_y`).
- [ ] `check_parallax_layer_coverage_advisories(*, config: PACGameConfig) -> list[str]` emits `PACContentAdvisoryWarning` (and returns findings) when any non-repeating foreground (`z_index >= 0`), offset (`offset_x != 0` / `offset_y != 0`), or conditional (`visible_if is not None`) parallax layer does not cover the full camera scroll span along an unrepeated axis.
- [ ] Layers with `repeat_x=True` skip horizontal coverage checks; layers with `repeat_y=True` skip vertical coverage checks. Missing image files are skipped cleanly (already reported by `validate_scene_bundles`).
- [ ] Both functions are exported from `pacframework.testing` (`__all__`) and auto-collected by `PACComplianceFile` in `pytest_plugin.py` (`test_parallax_layer_coverage` / `DOC-PRX-001` and `test_advisory_parallax_layer_coverage` / `ADV-PRX-001`).
- [ ] All new/updated constraints (`F-FW-TESTING-002-C-008`, `F-FW-TESTING-004-C-004`) are covered by targeted unit tests with `@pytest.mark.spec(...)` markers, synced to `IMPLEMENTED` / `true` in `FW-TESTING.md`, and pass `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")
#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `F-FW-TESTING-002-C-008` | Constraint | Hard validator `validate_parallax_layer_coverage` (`DOC-PRX-001`) for full-span background parallax layers | [ ] | [ ] | [x] |
| `F-FW-TESTING-004-C-004` | Constraint | Advisory check `check_parallax_layer_coverage_advisories` (`ADV-PRX-001`) for foreground/offset/conditional parallax layers | [ ] | [ ] | [x] |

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
  - [ ] **WP1: Parallax Coverage Validator & Unit Tests**
    - Source: `src/pacframework/testing/validators_parallax.py`
    - Tests: `tests/functional/unit/pacframework/testing/test_validators_parallax.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [ ] **WP2: Pytest Plugin Wiring, Package Exports & Plugin Tests**
    - Source: `src/pacframework/testing/__init__.py`, `src/pacframework/testing/pytest_plugin.py`
    - Tests: `tests/functional/unit/pacframework/testing/test_pytest_plugin.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [ ] **WP3: Compliance, Independent Audit & Full Quality Gate**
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
- [ ] Independent read-only subagent audit completed against target spec/invariants/guideline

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
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-332-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

