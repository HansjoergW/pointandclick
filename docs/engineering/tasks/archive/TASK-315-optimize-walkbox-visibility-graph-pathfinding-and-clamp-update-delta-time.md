---
id: TASK-315
title: Optimize Walkbox Visibility Graph Pathfinding and Clamp Update Delta Time
type: task
status: validating
task_type: BUG_FIX
description: "Task TASK-315: Optimize Walkbox Visibility Graph Pathfinding and Clamp Update Delta Time."
tags: [task, bug_fix]
---

# TASK-315: Optimize Walkbox Visibility Graph Pathfinding and Clamp Update Delta Time

## metadata
- **Status:** COMPLETED
- **Task Type:** BUG_FIX
- **References:**
  - Specifications:
    - [FW-NAVIGATION-MOVEMENT.md](../../../product/specs/fw/FW-NAVIGATION-MOVEMENT.md) (`F-FW-NAVIGATION-MOVEMENT-002`, `F-FW-NAVIGATION-MOVEMENT-003`)
    - [FW-VIEWPORT-CAMERA.md](../../../product/specs/fw/FW-VIEWPORT-CAMERA.md)
  - Reported Reproduction Scene: [room_wild_west.yaml](../../../../demo_game/assets/data/scenes/room_wild_west.yaml) (48-vertex multi-alcove walkbox)
  - Active Guidelines: [architecture.md](../../guidelines/architecture.md), [code.md](../../guidelines/code.md) (`CDE-PYT-018`), [tests.md](../../guidelines/tests.md) (`CDE-TST-001`, `CDE-TST-011`, `DOC-TSK-005`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `83b32ddc-5ddb-4ec1-98c0-bdebc96f46f7`
  - **Implementation Conversation ID:** `83b32ddc-5ddb-4ec1-98c0-bdebc96f46f7`
  - **Retrospective Conversation ID:** `83b32ddc-5ddb-4ec1-98c0-bdebc96f46f7`
  - **Design & Thought Log:** [TASK-315-thoughts.md](../../../scratch/TASK-315-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-315-preparation-logs.zip](./TASK-315-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-315-logs.zip](./TASK-315-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-315-retro-logs.zip](./TASK-315-retro-logs.zip) (Optional)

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
Eliminate the multi-second click freeze and subsequent player character teleportation observed in scenes with large non-convex walkboxes (such as `demo_game/assets/data/scenes/room_wild_west.yaml` with 48 vertices and ~10 doorway alcoves). Optimize visibility-graph node generation and line-of-sight checks, cache the static per-scene visibility graph across clicks, and clamp `delta_time` in `PACGameplayView.on_update` so frame hitches can never cause single-frame position jumps.

### 2. Functional & Technical Acceptance Criteria
- [x] `get_walkbox_nav_nodes` generates navigation candidates only for reflex (concave) walkbox vertices using inward bisector clearance (with narrow-corridor fallback), eliminating convex-vertex and 8-direction grid node explosion.
- [x] `is_walkbox_los_clear` and `is_obstacles_los_clear` replace the 19-step ray-cast loop with exact interval-midpoint containment checks (1 midpoint check at `t = 0.5` when no polygon vertex lies on the open segment, or sub-interval midpoints when a vertex is grazed) and avoid per-call vertex tuple reallocations.
- [x] Static scene visibility graphs are cached per `(walkbox, obstacles, character_radius)` so subsequent `find_path` calls only connect `start` and `end` in $O(N)$ time.
- [x] Pathfinding on a 48-vertex multi-alcove walkbox (modeled after `room_wild_west.yaml`) computes a valid, non-clipping path in `< 50 ms` on cold build and `< 5 ms` on cached queries.
- [x] `PACGameplayView.on_update` clamps `delta_time` to `MAX_UPDATE_DELTA_TIME = 0.1` seconds before advancing player movement and world simulation, preventing teleportation after any frame hitch.
- [x] All existing navigation, pathfinding, and gameplay view tests pass with `>= 90%` coverage and zero regressions.

### 3. Architecture & Design Specification (The "Design-Freeze")
#### Bug Reproduction & Root Cause
- **Observed Behavior:** Clicking in `demo_game/assets/data/scenes/room_wild_west.yaml` (48-vertex walkbox) freezes the main loop for 0.5–3+ seconds whenever direct line-of-sight is blocked, and immediately after the freeze the player character teleports forward across the room.
- **Expected Behavior:** Pathfinding completes in single-digit milliseconds without noticeable frame drops, and even if an external frame hitch occurs, player movement advances smoothly without teleporting.
- **Root Cause Hypothesis:**
  1. `get_walkbox_nav_nodes` creates up to 9 nodes per walkbox vertex (including convex vertices), inflating 48 vertices into ~150–250 nodes ($N$).
  2. `find_path` rebuilds the entire $O(N^2)$ visibility graph from scratch on every click with zero caching.
  3. `is_line_of_sight_clear` reallocates `walkbox_verts` on every pair and `is_walkbox_los_clear` runs 19 ray-cast point-in-polygon checks per pair ($O(N^2 \cdot V)$ in pure Python).
  4. `PACGameplayView.on_update` passes raw unclamped `delta_time` to `self.player.update`, so a 1.5s freeze produces a `speed * 1.5` single-frame jump.

- **Data Model Changes:** None (declarative scene schemas and `Polygon` models remain unchanged).
- **Interface & API Changes:**
  - `src/pacframework/core/navigation/visibility_graph.py`:
    - Add `StaticVisibilityGraph` (frozen dataclass: `nodes`, `adj`, `walkbox_verts`, `obstacle_verts_list`).
    - Add `get_or_build_static_visibility_graph(*, walkbox: Polygon | None, obstacles: Sequence[Polygon], character_radius: float) -> StaticVisibilityGraph` backed by a bounded `lru_cache` keyed on hashable vertex tuples and `character_radius`, plus `clear_visibility_graph_cache() -> None`.
    - Add `connect_dynamic_endpoints(*, static_graph: StaticVisibilityGraph, start: tuple[float, float], end: tuple[float, float], walkbox: Polygon | None, obstacles: Sequence[Polygon], character_radius: float) -> tuple[list[tuple[float, float]], list[list[tuple[int, float]]], int, int]`.
    - Refactor `get_walkbox_nav_nodes` to select reflex vertices (computing polygon winding once) and place inward bisector offset(s) with narrow-corridor fallback (`1.0px`) when `margin` falls outside thin corridors.
    - Optimize `is_walkbox_los_clear` and `is_obstacles_los_clear` to use exact interval-midpoint containment checks (`t = 0.5` in the common case, or midpoints between any boundary vertices lying on the open segment) after strict segment-intersection checks, and reuse pre-extracted vertex tuples.
  - `src/pacframework/core/navigation/pathfinding.py`:
    - Update `find_path` to obtain the cached `StaticVisibilityGraph` and connect `start`/`end` in $O(N)$ before running `run_astar_search` and `smooth_path`.
  - `src/pacframework/presentation/views/gameplay_view.py`:
    - Add module constant `MAX_UPDATE_DELTA_TIME: float = 0.1` and clamp `dt = min(delta_time, MAX_UPDATE_DELTA_TIME)` at the entry of `PACGameplayView.on_update`.
- **Design Decisions & Patterns:**
  - Pure-function LRU caching on immutable coordinate tuples keeps `find_path` stateless for callers (`DestinationMovementController`, `CutscenePreviewPlayer`) without requiring lifecycle plumbing or cache invalidation hooks across views/controllers.
  - Reflex-only visibility graphs are mathematically optimal for shortest paths in 2D polygonal domains; convex vertices never lie on shortest detour paths.
- **Declarative Overrides & Behavior Suppression:** None.
- **Target Files & Work Packages:**
  - [x] **WP1: Bug Reproduction & Regression Tests (`DOC-TSK-005`)**
    - Source: None
    - Tests:
      - `tests/functional/unit/pacframework/core/navigation/test_visibility_graph.py` (reflex-only node count bound, static graph caching, narrow-corridor connectivity)
      - `tests/functional/unit/pacframework/core/navigation/test_pathfinding.py` (48-vertex multi-alcove walkbox routing accuracy & latency budget)
      - `tests/functional/unit/pacframework/presentation/views/test_gameplay_view.py` (`on_update` `delta_time` clamping under simulated frame hitch)
    - Gate: Verify new reproduction tests fail prior to fix; `poetry run python run_qa.py --preflight`
  - [x] **WP2: Visibility Graph Optimization, Caching & Delta-Time Clamping**
    - Source:
      - `src/pacframework/core/navigation/visibility_graph.py`
      - `src/pacframework/core/navigation/pathfinding.py`
      - `src/pacframework/presentation/views/gameplay_view.py`
    - Tests:
      - `tests/functional/unit/pacframework/core/navigation/test_visibility_graph.py`
      - `tests/functional/unit/pacframework/core/navigation/test_pathfinding.py`
      - `tests/functional/unit/pacframework/presentation/views/test_gameplay_view.py`
    - Gate: Targeted pytest (`tests/functional/unit/pacframework/core/navigation/ tests/functional/unit/pacframework/presentation/views/test_gameplay_view.py`) + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: Compliance, Independent Audit & Full Quality Gate**
    - Verification: `poetry run python run_qa.py` (Full monolithic QA gate) + independent read-only subagent audit -> final atomic commit
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacframework/core/navigation/visibility_graph.py` | Source | 329 | +90 | Keep (~419 LOC, green zone) |
  | `src/pacframework/core/navigation/pathfinding.py` | Source | 113 | +15 | Keep (~128 LOC, green zone) |
  | `src/pacframework/presentation/views/gameplay_view.py` | Source | 323 | +5 | Keep (~328 LOC, green zone) |
  | `tests/functional/unit/pacframework/core/navigation/test_visibility_graph.py` | Test | 116 | +80 | Keep (~196 LOC, green zone) |
  | `tests/functional/unit/pacframework/core/navigation/test_pathfinding.py` | Test | 102 | +60 | Keep (~162 LOC, green zone) |
  | `tests/functional/unit/pacframework/presentation/views/test_gameplay_view.py` | Test | 304 | +25 | Keep (~329 LOC, green zone) |
- **ADR Reference:** None (internal algorithm optimization & defensive frame-step clamping).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/architecture.md).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Core Navigation (`visibility_graph`, `pathfinding`)**
  - [MODIFY] [visibility_graph.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/navigation/visibility_graph.py)
  - [MODIFY] [pathfinding.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/navigation/pathfinding.py)
- [x] **Component: Presentation (`PACGameplayView`)**
  - [MODIFY] [gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/views/gameplay_view.py)
- [x] **Component: Compliance Metadata**
  - [MODIFY] [docstring_audit_cache.json](file:///c:/ieu/projects/pointAndClick/docs/engineering/compliance/docstring_audit_cache.json)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_visibility_graph.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/navigation/test_visibility_graph.py)
  - [MODIFY] [test_pathfinding.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/navigation/test_pathfinding.py)
  - [MODIFY] [test_gameplay_view.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/views/test_gameplay_view.py)

### 3. Execution Log / Notes
- **WP1 (Reproduction Tests):** Confirmed all 3 reproduction tests fail against current code (`209` nav nodes generated for 48-vertex walkbox; 2 pathfinding queries took ~5s and placed waypoint on boundary `(1150.0, 27.0)` failing `walkbox.inside`; `on_update(delta_time=2.5)` passed unclamped `2.5` to `player.update`). Preflight static checks passed.
- **WP2 (Implementation):** Implemented reflex-only inward-bisector nav node generation with narrow-corridor fallback, AABB-filtered boundary checks with open-segment vertex-grazing rejection and single midpoint containment check, LRU-cached `StaticVisibilityGraph` + O(N) `connect_dynamic_endpoints`, and `MAX_UPDATE_DELTA_TIME = 0.1` clamping in `PACGameplayView.on_update` (preserving wall-clock `playtime_seconds`). All 64 targeted unit tests pass in 3.53s and all 8 `--preflight` checks pass.
- **WP3 (Full QA Gate):** Executed `poetry run python run_qa.py` — all 15 checks passed in 87.00s with zero errors.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** Targeted navigation & gameplay view unit suites -> `poetry run pytest tests/functional/unit/pacframework/core/navigation/ tests/functional/unit/pacframework/presentation/views/test_gameplay_view.py` (64 passed in 3.53s)
- [x] **Static Code Analysis & Full QA Gate:** `poetry run python run_qa.py` (all 15 checks passed in 87.00s)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Reproduction test confirmed failing before fix and passing after fix

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (87.00s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.32s)
  [PASS]  Ruff Lint Check (Framework) (0.32s)
  [PASS]  Pyright Type Check (Framework) (42.54s)
  [PASS]  ASE Static Compliance Check (41.50s)
  [PASS]  Pytest Functional (Framework) (55.04s)
  [PASS]  Pytest E2E (Scene Designer) (17.24s)
  [PASS]  Pytest E2E (Framework) (12.30s)
  [PASS]  Pytest Tools (51.42s)
  [PASS]  Pytest Repository Scripts (15.08s)
  [PASS]  Pytest Agent Skills (69.55s)
  [PASS]  Ruff Format Check (Demo Game) (0.22s)
  [PASS]  Ruff Lint Check (Demo Game) (0.22s)
  [PASS]  Pyright Type Check (Demo Game) (7.29s)
  [PASS]  Pytest Functional (Demo Game) (15.87s)
  [PASS]  Pytest Compliance (Demo Game) (12.22s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 8 user turns / 58 agent steps
- **Phases (Tools & Turns):** Prep: 54 tools (7 user turns) | Impl: 44 tools (1 user turns)
- **Orientation Overhead:** Impl Orient: 10 calls (before first code edit) | Prep Orient: 54 calls
- **Total Tool Invocations:** 98
- **Top Tools:** `read_file`: 26 (26.5%), `call_mcp_tool`: 21 (21.4%), `run_command`: 19 (19.4%), `edit_file`: 17 (17.3%), `update_focus`: 7 (7.1%)
- **Code Churn:** +22 / -5 lines (Net: +17, Total: 27 across 9 files)
- **Read-to-Write Ratio:** 44.70 | **AST-to-View Ratio:** 0.81 | **Targeted Inspection Ratio:** 0.85

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High Read-to-Write Ratio (44.7:1). Large amounts of context were read relative to small code changes. Consider AST-first inspection ('inspect-ast' or native MCP tools) to read only targeted symbols.
- 💡 Frequent file re-editing detected (3 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- None


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-315-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

