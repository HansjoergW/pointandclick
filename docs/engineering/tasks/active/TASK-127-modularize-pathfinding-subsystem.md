---
id: TASK-127
title: Modularize Pathfinding Subsystem and Decompose Navigation Graph
type: task
status: in_progress
task_type: REFACTORING
description: Decompose pathfinding.py into cohesive modules (A* search, visibility graph builder, clearance expansion) and reduce pathfinding module size strictly below 400 lines.
tags: [task, refactoring, pathfinding, navigation, a-star, visibility-graph, clearance]
conversation_id: "35fc1a0d-7d1b-4cb2-9b24-a7dee886bb4e"
references:
  requirement: null
  bug_report: null
  adr: null
  guidelines: docs/engineering/guidelines/code/python_coding_guideline.md
---

# TASK-127: Modularize Pathfinding Subsystem and Decompose Navigation Graph

## metadata
- **Status:** IN_PROGRESS
- **Task Type:** REFACTORING
- **References:**
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): null
  - Active Guidelines: [docs/engineering/guidelines/code/python_coding_guideline.md](../../../engineering/guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `35fc1a0d-7d1b-4cb2-9b24-a7dee886bb4e`
  - **Design & Thought Log:** null
  - **Execution Logs Archive:** [TASK-127-logs.zip](./TASK-127-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Decompose `src/pacframework/core/navigation/pathfinding.py` (458 lines) into cohesive, granular modules separated by distinct algorithmic responsibilities (Visibility Graph construction, A* search routing, and Clearance expansion/orchestration). Remove `pathfinding.py` from the compliance whitelist.

### 2. Functional & Technical Acceptance Criteria
- [ ] `pathfinding.py` and all extracted navigation modules strictly adhere to `<= 400` lines of code.
- [ ] The algorithmic separation provides balanced domain granularity:
  - Graph construction, ray-casting geometry, line-of-sight checks, and waypoint smoothing are encapsulated in `visibility_graph.py`.
  - A* search graph traversal, open/closed sets, and path reconstruction are encapsulated in `astar.py`.
  - Clamping (`clamp_point_to_walkbox`, `clamp_point_outside_obstacles`) and high-level path orchestration (`find_path`) remain in `pathfinding.py`.
- [ ] Existing pathfinding behavior, obstacle evasion, and non-convex walkbox handling remain 100% intact with bitwise identical or equivalent path routes.
- [ ] Whitelist entry for `src/pacframework/core/navigation/pathfinding.py` is removed from `tests/compliance/code/test_module_size.py`.
- [ ] Full test coverage and QA suite passes (`poetry run python run_qa.py`).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Component Decomposition:**
  - `pacframework/core/navigation/astar.py`:
    - `run_astar_search(...)`: Core A* graph search implementation taking candidate nodes and adjacency list (or constructing it), tracking `open_set`, `g_score`, `came_from`, and invoking path reconstruction.
    - `reconstruct_path(...)`: Path index unwinding helper.
  - `pacframework/core/navigation/visibility_graph.py`:
    - Geometric raycast & collision primitives: `segments_intersect`, `point_inside_polygon`, `closest_point_on_segment`.
    - Line-of-sight checks: `is_line_of_sight_clear`, `is_walkbox_los_clear`, `is_obstacles_los_clear`.
    - Candidate node generators: `generate_nav_nodes`, `get_walkbox_nav_nodes`, `get_obstacle_nav_nodes`, `add_unique_nav_node`.
    - Graph construction & smoothing: `build_visibility_graph`, `smooth_path`.
  - `pacframework/core/navigation/pathfinding.py`:
    - Clamping logic: `clamp_point_to_walkbox`, `clamp_point_outside_obstacles`.
    - High-level coordinator: `find_path(...)` (orchestrating clamping, direct LOS short-circuit, candidate node generation, A* search, and path smoothing).
- **Target Files & Detailed Work Packages:**
  - **WP1: Extract `astar.py`**
    - Create `src/pacframework/core/navigation/astar.py` with `run_astar_search` and `reconstruct_path`.
    - Ensure keyword-only parameters and full Google-style docstrings with Pyright strict type annotations.
  - **WP2: Extract `visibility_graph.py`**
    - Create `src/pacframework/core/navigation/visibility_graph.py` with geometric primitives, LOS checks, waypoint generators, adjacency graph builder, and string-pulling smoother.
  - **WP3: Refactor `pathfinding.py` as Coordinator**
    - Clean up `src/pacframework/core/navigation/pathfinding.py` to import from `visibility_graph.py` and `astar.py`.
    - Preserve canonical public API (`find_path`, `clamp_point_to_walkbox`, `clamp_point_outside_obstacles`).
  - **WP4: Update Compliance Whitelist & Run QA Gate**
    - Remove `src/pacframework/core/navigation/pathfinding.py` from `KNOWN_OVERSIZED_LEGACY_MODULES` in `tests/compliance/code/test_module_size.py`.
    - Verify all navigation unit and integration tests pass.
    - Run `poetry run python run_qa.py`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Navigation Subsystem**
  - [NEW] `src/pacframework/core/navigation/astar.py` (64 lines)
  - [NEW] `src/pacframework/core/navigation/visibility_graph.py` (330 lines)
  - [MODIFY] `src/pacframework/core/navigation/pathfinding.py` (114 lines, down from 458 lines)

#### Test Code Changes
- [x] **Unit & Compliance Tests**
  - [MODIFY] `tests/compliance/code/test_module_size.py` (Removed `pathfinding.py` from whitelist)
- [x] **Index Updates**
  - [MODIFY] `docs/product/architecture/code_index.json`
  - [MODIFY] `docs/product/architecture/test_index.json`

### 3. Execution Log / Notes
- WP1 completed: Created `astar.py` containing `run_astar_search` and `reconstruct_path` with full Google docstrings, strict type hints, and keyword-only arguments.
- WP2 completed: Created `visibility_graph.py` encapsulating raycast/segment math (`closest_point_on_segment`, `segments_intersect`, `point_inside_polygon`), LOS checks (`is_walkbox_los_clear`, `is_obstacles_los_clear`, `is_line_of_sight_clear`), waypoint generation (`generate_nav_nodes`, `get_walkbox_nav_nodes`, `get_obstacle_nav_nodes`, `add_unique_nav_node`), adjacency graph construction (`build_visibility_graph`), and path smoothing (`smooth_path`).
- WP3 completed: Refactored `pathfinding.py` to coordinate clamping (`clamp_point_to_walkbox`, `clamp_point_outside_obstacles`) and orchestrate navigation in `find_path` by delegating to `visibility_graph.py` and `astar.py`. Preserved public API contracts.
- WP4 completed: Removed `src/pacframework/core/navigation/pathfinding.py` from `KNOWN_OVERSIZED_LEGACY_MODULES` in `tests/compliance/code/test_module_size.py`. All module size compliance checks passed without violations.
- Verified all navigation unit & integration tests and executed full project QA suite (`run_qa.py`), passing format, lint, Pyright, and pytest checks.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacframework/core/navigation/ tests/functional/core/navigation/` (29 passed)
- [x] **Full QA Suite:** `poetry run python run_qa.py` (All checks passed)

### 2. Compliance Check
- [x] Target module <= 400 lines (`pathfinding.py`: 114 lines, `visibility_graph.py`: 330 lines, `astar.py`: 64 lines).
- [x] Whitelist entry removed.

### 3. Test & Verification Output
- `poetry run python run_qa.py`:
  - [PASS] Ruff Format Check (Framework)
  - [PASS] Ruff Lint Check (Framework)
  - [PASS] Pyright Type Check (Framework)
  - [PASS] Pytest Functional (Framework)
  - [PASS] Pytest Compliance (Framework)
  - [PASS] Pytest Agent Skills
  - [PASS] Ruff Format Check (Demo Game)
  - [PASS] Ruff Lint Check (Demo Game)
  - [PASS] Pyright Type Check (Demo Game)
  - [PASS] Pytest Functional (Demo Game)
  - [PASS] Pytest Compliance (Demo Game)

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-127-logs.zip`.
- [ ] Update metadata and archive task file.
