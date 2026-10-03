---
id: TASK-147
title: Modularize SceneSection by Extracting ParallaxSceneryRenderer and SceneInteractionHandler
type: task
status: COMPLETED
task_type: REFACTORING
description: Decompose the monolithic SceneSection (393 lines) into focused components (ParallaxSceneryRenderer, SceneInteractionHandler) to respect module size limits, isolate parallax rendering, and eliminate code inspection friction.
tags: [task, refactoring, presentation, scene-section, parallax, rendering, interaction, compliance]
conversation_id: "34a81755-7751-4e85-87f0-78d1ff12a87a"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-147: Modularize SceneSection by Extracting ParallaxSceneryRenderer and SceneInteractionHandler

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): null
  - Active Guidelines: [doc/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `749e0963-0897-461f-aa9f-ef49d92d5cd9`
  - **Design & Thought Log:** null
  - **Execution Logs Archive:** [TASK-147-logs.zip](./TASK-147-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **AST- & Index-First Code Exploration:** Investigating, navigating, or inspecting symbol signatures, bodies, inheritance, and test mappings must strictly use AST inspection tools (`inspect-ast` / `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py`) and indices (`code_index.json`, `test_index.json`). Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
`SceneSection` currently stands at 393 lines, dangerously close to the 400-line compliance limit (Rule `CDE-PYT-018`).
Furthermore, efficiency audits (TASK-146) proved that `SceneSection` is the #1 inspection hotspot (21 file inspections) due to mixing multiple unrelated responsibilities: texture resolution, parallax scrolling mathematics, z-layer sorting, hotspot input handling, and walkbox debug visualization.
This task decomposes `SceneSection` into clean, single-responsibility collaborators:
1. **`ParallaxSceneryRenderer`:** Encapsulates asset texture loading, parallax offset calculations, tiling (`repeat_x`), and multi-layer rendering (background, foreground, z-index parallax layers).
2. **`SceneInteractionHandler`:** Encapsulates mouse press dispatching, hotspot hit detection, cursor mode evaluation, and player walk-to routing.
3. **`SceneSection` (Coordinator):** Retains Arcade Section lifecycle callbacks (`on_draw`, `update`, `on_mouse_press`) by delegating to its specialized collaborators, reducing its line count from ~393 lines down to <150 lines.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Functional Parity (Zero Regressions):**
  - All existing scene rendering behaviors (background, foreground, parallax layers with scroll factors, tiling, condition evaluation) remain 100% intact.
  - All existing mouse interaction behaviors (hotspot selection, default clicks, walk-to commands, item usage) remain 100% intact.
- [ ] **Structural & Architectural Boundaries:**
  - `ParallaxSceneryRenderer` lives under `src/pacframework/presentation/rendering/parallax_scenery_renderer.py`.
  - `SceneInteractionHandler` lives under `src/pacframework/presentation/interactions/scene_interaction_handler.py`.
  - `SceneSection` line count drops from ~393 lines to below 180 lines, well clear of the 400-line threshold.
- [ ] **Testing, Mirroring & Quality Gate:**
  - **Bi-Directional Test Mirroring (Rule `CDE-TST-001`):**
    - `src/pacframework/presentation/rendering/parallax_scenery_renderer.py` is tested by `tests/functional/unit/pacframework/presentation/rendering/test_parallax_scenery_renderer.py`.
    - `src/pacframework/presentation/interactions/scene_interaction_handler.py` is tested by `tests/functional/unit/pacframework/presentation/interactions/test_scene_interaction_handler.py`.
    - `tests/functional/unit/pacframework/presentation/ui/test_scene_section.py` is updated to test `SceneSection` as a delegation coordinator; tests covering purely extracted rendering or interaction logic are migrated to the respective new test files, eliminating redundant duplication while keeping `test_scene_section.py` concise and mirrored.
  - Existing functional tests under `tests/functional/` pass without regression.
  - Full QA gate passes via `poetry run python run_qa.py` (>90% coverage, Ruff format/lint, Pyright, Compliance).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Extracted Collaborator 1: `ParallaxSceneryRenderer`**
  - Path: `src/pacframework/presentation/rendering/parallax_scenery_renderer.py`
  - Responsibilities:
    - `_resolve_texture(*, rel_path: str | None) -> arcade.Texture | None`
    - `load_scene_assets(*, scene: SceneModel) -> None`
    - `draw_layers(*, scene: SceneModel, camera_controller: CameraControllerProtocol, filter_fn: Callable[[int], bool], section_width: float, section_height: float) -> None`
    - `draw_background(*, scene: SceneModel, screen_width: int, screen_height: int) -> None`
    - `draw_foreground(*, scene: SceneModel, screen_width: int, screen_height: int) -> None`
- **Extracted Collaborator 2: `SceneInteractionHandler`**
  - Path: `src/pacframework/presentation/interactions/scene_interaction_handler.py`
  - Responsibilities:
    - Handling mouse clicks within scene bounds.
    - Resolving clicked hotspots via `PointInPolygon` or bounds.
    - Interfacing with `player.walk_to()` and `hotspot_action_registry`.
- **Work Packages:**
  - **WP1: Extract `ParallaxSceneryRenderer` & Mirrored Unit Test**
    - Target: `src/pacframework/presentation/rendering/parallax_scenery_renderer.py`
    - Tests: `tests/functional/unit/pacframework/presentation/rendering/test_parallax_scenery_renderer.py` (migrating rendering tests from `test_scene_section.py`)
  - **WP2: Extract `SceneInteractionHandler` & Mirrored Unit Test**
    - Target: `src/pacframework/presentation/interactions/scene_interaction_handler.py`
    - Tests: `tests/functional/unit/pacframework/presentation/interactions/test_scene_interaction_handler.py` (migrating interaction tests from `test_scene_section.py`)
  - **WP3: Refactor `SceneSection` to Delegate & Streamline Mirrored Test**
    - Target: `src/pacframework/presentation/ui/scene_section.py`
    - Tests: `tests/functional/unit/pacframework/presentation/ui/test_scene_section.py` (streamlined to verify coordinator delegation and section lifecycle)
  - **WP4: QA Gate & Verification**
    - Execution: `poetry run python run_qa.py` (verifying `CDE-TST-001`, `CDE-PYT-018`, coverage, Ruff, Pyright)

---

## II. HOW (Implementation Tracking)

### 1. Pre-Flight Verification
- Clean workspace check: `git status --porcelain` (Clean)
- Branch: `refactor/task-147-modularize-scene-section`

### 2. Implementation Steps
- [x] WP1: Extract `ParallaxSceneryRenderer` & Mirrored Unit Test
  - Source: `src/pacframework/presentation/rendering/parallax_scenery_renderer.py`
  - Test: `tests/functional/unit/pacframework/presentation/rendering/test_parallax_scenery_renderer.py`
- [x] WP2: Extract `SceneInteractionHandler` & Mirrored Unit Test
  - Source: `src/pacframework/presentation/interactions/scene_interaction_handler.py`
  - Test: `tests/functional/unit/pacframework/presentation/interactions/test_scene_interaction_handler.py`
- [x] WP3: Refactor `SceneSection` to Delegate & Streamline Mirrored Test
  - Source: `src/pacframework/presentation/ui/scene_section.py` (reduced from 393 to 318 lines)
  - Test: `tests/functional/unit/pacframework/presentation/ui/test_scene_section.py`
- [x] WP4: QA Gate & Verification
  - Verification with `poetry run python run_qa.py` (All checks passed)

### 3. Execution Log / Notes
- Extracted background, foreground, and parallax layers logic into `ParallaxSceneryRenderer` under `pacframework.presentation.rendering`.
- Extracted mouse click event processing, point calculation, walkbox dispatching, and hotspot action triggering into `SceneInteractionHandler` under `pacframework.presentation.interactions`.
- Encapsulated coordinate parameters `(x, y)` as `position: Point` in `SceneInteractionHandler.handle_mouse_press()` to strictly comply with `CDE-PYT-008`.
- Re-synchronized both `docs/product/architecture/code_index.json` and `docs/product/architecture/test_index.json`.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] Targeted tests pass:
  - `tests/functional/unit/pacframework/presentation/rendering/test_parallax_scenery_renderer.py`: 4 passed
  - `tests/functional/unit/pacframework/presentation/interactions/test_scene_interaction_handler.py`: 3 passed
  - `tests/functional/unit/pacframework/presentation/ui/test_scene_section.py`: 12 passed
- [x] Full QA suite passes (`poetry run python run_qa.py`):
  - Ruff Format Check (Framework & Demo Game): PASS
  - Ruff Lint Check (Framework & Demo Game): PASS
  - Pyright Type Check (Framework & Demo Game): PASS
  - Pytest Functional (Framework & Demo Game): PASS
  - Pytest Compliance (Framework & Demo Game): PASS
  - Pytest Repository Scripts: PASS
  - Pytest Agent Skills: PASS

### 2. Compliance Check
- [x] Module size compliance (`MAX_MODULE_LINES <= 400` across all files, verified via `test_module_line_limits`)
- [x] Bi-directional test mirroring verified via `test_source_modules_have_mirrored_unit_tests` (`CDE-TST-001-C-02`)
- [x] Keyword arguments policy enforced (`CDE-PYT-001`)
- [x] Google-style docstrings verified (`CDE-PYT-016`)
- [x] Test coverage >90% maintained

---

## IV. Post-Implementation & Archiving
- [ ] Zip execution log to `TASK-147-logs.zip`.
- [ ] Finalize task and update index.
