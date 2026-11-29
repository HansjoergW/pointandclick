---
id: TASK-284
title: Specify Framework Core Runtime Rendering and Navigation
type: task
status: active
task_type: GENERAL
description: "Task TASK-284: Specify Framework Core Runtime Rendering and Navigation."
tags: [task, general]
---

# TASK-284: Specify Framework Core Runtime Rendering and Navigation

## metadata
- **Status:** COMPLETED
- **Task Type:** GENERAL
- **References:** 
  - Specification Catalog: [docs/product/specs/fw/README.md](../../../product/specs/fw/README.md)
  - Subsystem Architecture: [engine_config_and_assets.md](../../../product/architecture/subsystems/engine_config_and_assets.md), [scene_and_scenery.md](../../../product/architecture/subsystems/scene_and_scenery.md), [drawables_and_rendering.md](../../../product/architecture/subsystems/drawables_and_rendering.md), [sprites_and_animations.md](../../../product/architecture/subsystems/sprites_and_animations.md), [viewport_and_cameras.md](../../../product/architecture/subsystems/viewport_and_cameras.md), [navigation_and_movement.md](../../../product/architecture/subsystems/navigation_and_movement.md)
  - Related Planned Tasks: [TASK-285](./TASK-285-specify-framework-gameplay-narrative-and-ui.md), [TASK-286](./TASK-286-specify-framework-platform-services-and-cli.md), [TASK-287](./TASK-287-specify-demo-game-framework-feature-showcase.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (`spec.md`, `architecture.md`, `code.md`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `23847fd1-1a84-4421-8faf-7c01d7fb0516`
  - **Implementation Conversation ID:** `faf36340-235d-45db-9633-a16f54bd4b9e`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-284-thoughts.md](../../../scratch/TASK-284-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-284-preparation-logs.zip](./TASK-284-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-284-logs.zip](./TASK-284-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-284-retro-logs.zip](./TASK-284-retro-logs.zip) (Optional)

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
Reverse-engineer and document the first batch of user-facing Framework (`fw/`) context specifications under `docs/product/specs/fw/` from the existing `src/pacframework/` codebase and test suite:
- **`FW-ENGINE-BOOTSTRAP`**: Engine configuration (`game_config.yaml`), convention-over-configuration project layout, YAML/JSON schema validation, asset catalog, Builders (`GameEnvironmentBuilder`, `GameContextBuilder`, `GameUIBuilder`), Component Registries, and Event Bus extensibility.
- **`FW-SCENE-RENDERING`**: Scenes, backgrounds/foregrounds, entrances, Z-sorting/parallax, perspective scaling, static & animated drawables, Sprite-Sheet Manifests (`walk_*`, `idle_*`, `wait_*`, `loop`), and shadows/rendering.
- **`FW-VIEWPORT-CAMERA`**: Virtual canvas resolution, responsive letterboxing, camera follow/scroll/bounds, zoom, and screen-to-world coordinate projection.
- **`FW-NAVIGATION-MOVEMENT`**: Walkboxes, point-and-click A* pathfinding, obstacle avoidance, entrance transitions, and autonomous movement controllers (patrol, ellipse/orbit, destination).

### 2. Functional & Technical Acceptance Criteria
- [x] **4 Context Specifications Created:** `docs/product/specs/fw/FW-ENGINE-BOOTSTRAP.md`, `FW-SCENE-RENDERING.md`, `FW-VIEWPORT-CAMERA.md`, and `FW-NAVIGATION-MOVEMENT.md` are scaffolded from `.agents/skills/create-spec-doc/resources/spec_template.md` with uppercase Context IDs, `status: COMPLETED` (or `DRAFT` if unreviewed), Scope & Boundaries, Narrative Story, and `related_specs` cross-links.
- [x] **User-Facing Reverse-Engineering Accuracy:** Every Feature (`F-FW-<CONTEXT>-XXX`) and Constraint (`F-FW-<CONTEXT>-XXX-C-YYY`) describes observable capabilities from a **Game Developer** or **Player** perspective, verified against the actual `src/pacframework/` implementation and subsystem docs (no hallucinated or unimplemented capabilities presented as existing).
- [x] **Deterministic Status & Hash Compliance (`DOC-SPC-002`):** All authored Features and Constraints are recorded with `Status: DEFINED`, `Tested: false`, and exact 5-character SHA-256 hashes computed via `scripts.spec_hash.compute_spec_hash()`. No existing test files under `tests/` are modified in this task.
- [x] **Ubiquitous Language Adherence:** All terminology strictly follows `docs/domain/glossary.md` (e.g., `Scene`, `Walkbox`, `Hotspot`, `Sprite-Sheet Manifest`, `Perspective Scaling`, `Point`/`PixelPoint`/`PixelPolygon`/`PixelBoundingBox`/`Dimension`).
- [x] **Overview Catalog & Dependency Graph Sync:** `docs/product/specs/README.md` and `docs/product/specs/fw/README.md` are regenerated cleanly via `poetry run python -m tools.ase_compliance.governance.spec.overview` (or `overview.py`), displaying all 4 new `FW-*` specs and their inter-spec dependencies.
- [x] **Quality Gate Pass:** `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-SPC-002` and `poetry run python run_qa.py` pass with 0 violations.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None (documentation-only reverse-engineering task; no Python source or JSON/YAML schema files are modified).
- **Interface & API Changes:** None.
- **Design Decisions & Patterns:**
  - **User-Facing Specification Lens:** Features and Constraints capture observable engine contracts (declarative YAML/JSON configuration, builder/registry extension points, rendering/animation behavior, camera/viewport guarantees, navigation/movement rules) rather than internal private class mechanics.
  - **Two-Step Traceability (`DEFINED` First):** Features and Constraints are authored with `Status: DEFINED` and `Tested: false` (valid 5-char SHA-256 hashes) so the spec content can be reviewed by the user before a dedicated test-marker linking pass (`@pytest.mark.spec` -> `IMPLEMENTED` / `Tested: true`).
  - **Template & Hash Determinism:** All 4 files are instantiated from `.agents/skills/create-spec-doc/resources/spec_template.md`, and every Feature/Constraint hash is computed programmatically via `scripts.spec_hash.compute_spec_hash`.
  - **Zero Layer Impact:** No code under `src/` or `tests/` is created or edited; Clean Architecture boundaries (`ARC-LAY`) are unaffected.
- **Declarative Overrides & Behavior Suppression:** N/A (documentation-only task).
- **Target Files & Work Packages:**
  - [x] **WP1: Author `FW-ENGINE-BOOTSTRAP.md`**
    - Target Spec: `docs/product/specs/fw/FW-ENGINE-BOOTSTRAP.md`
    - Codebase & Docs Inspected (via `ast-inspector` MCP): `src/pacframework/core/engine/`, `src/pacframework/core/assets/`, `src/pacframework/core/json/`, `src/pacframework/core/registries/`, `src/pacframework/core/events/`, `src/pacframework/builder/`, `docs/product/architecture/subsystems/engine_config_and_assets.md`, `docs/product/architecture/subsystems/event_bus.md`
    - Gate: `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-SPC-002` -> `git commit`
  - [x] **WP2: Author `FW-SCENE-RENDERING.md`**
    - Target Spec: `docs/product/specs/fw/FW-SCENE-RENDERING.md`
    - Codebase & Docs Inspected (via `ast-inspector` MCP): `src/pacframework/core/scene/`, `src/pacframework/rendering/` (`animation/`, `drawables/`), `docs/product/architecture/subsystems/scene_and_scenery.md`, `docs/product/architecture/subsystems/drawables_and_rendering.md`, `docs/product/architecture/subsystems/sprites_and_animations.md`
    - Gate: `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-SPC-002` -> `git commit`
  - [x] **WP3: Author `FW-VIEWPORT-CAMERA.md`**
    - Target Spec: `docs/product/specs/fw/FW-VIEWPORT-CAMERA.md`
    - Codebase & Docs Inspected (via `ast-inspector` MCP): `src/pacframework/presentation/` (`viewport_manager.py`, `camera_controller.py`, `coordinators/viewport_coordinator.py`), `docs/product/architecture/subsystems/viewport_and_cameras.md`
    - Gate: `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-SPC-002` -> `git commit`
  - [x] **WP4: Author `FW-NAVIGATION-MOVEMENT.md`**
    - Target Spec: `docs/product/specs/fw/FW-NAVIGATION-MOVEMENT.md`
    - Codebase & Docs Inspected (via `ast-inspector` MCP): `src/pacframework/core/navigation/` (`pathfinding.py`, `walkbox.py`, `controllers/`), `docs/product/architecture/subsystems/navigation_and_movement.md`
    - Gate: `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-SPC-002` -> `git commit`
  - [x] **WP5: Regenerate Specification Overviews & Full QA Gate**
    - Target Files: `docs/product/specs/README.md`, `docs/product/specs/fw/README.md` (auto-generated via `overview.py`)
    - Verification: `poetry run python run_qa.py` (Full QA gate) -> final atomic commit
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `docs/product/specs/fw/FW-ENGINE-BOOTSTRAP.md` | Spec Doc | 0 (New) | ~180–250 | Keep (Markdown Spec) |
  | `docs/product/specs/fw/FW-SCENE-RENDERING.md` | Spec Doc | 0 (New) | ~200–280 | Keep (Markdown Spec) |
  | `docs/product/specs/fw/FW-VIEWPORT-CAMERA.md` | Spec Doc | 0 (New) | ~120–180 | Keep (Markdown Spec) |
  | `docs/product/specs/fw/FW-NAVIGATION-MOVEMENT.md` | Spec Doc | 0 (New) | ~160–240 | Keep (Markdown Spec) |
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
- [x] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/spec.md).
*(Note: `scripts/spec_hash.py` was previously migrated to `tools/ase_compliance/governance/spec/hasher.py` and `drift.py`; hashes were deterministically computed via `poetry run python -m tools.ase_compliance.governance.spec.drift --sync-hashes`.)*

### 2. Implementation Checklist & Files Changed

#### Specification Documents
- [x] **WP1: Framework Engine Bootstrap Specification**
  - [NEW] [FW-ENGINE-BOOTSTRAP.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/fw/FW-ENGINE-BOOTSTRAP.md) (6 Features, 18 Constraints; hashes synced via `tools.ase_compliance.governance.spec.drift --sync-hashes`)
- [x] **WP2: Framework Scene & Rendering Specification**
  - [NEW] [FW-SCENE-RENDERING.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/fw/FW-SCENE-RENDERING.md) (6 Features, 18 Constraints; hashes synced)
- [x] **WP3: Framework Viewport & Camera Specification**
  - [NEW] [FW-VIEWPORT-CAMERA.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/fw/FW-VIEWPORT-CAMERA.md) (4 Features, 12 Constraints; hashes synced)
- [x] **WP4: Framework Navigation & Movement Specification**
  - [NEW] [FW-NAVIGATION-MOVEMENT.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/fw/FW-NAVIGATION-MOVEMENT.md) (4 Features, 13 Constraints; hashes synced)
- [x] **WP5: Regenerated Specification Overviews**
  - [MODIFY] [README.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/README.md)
  - [MODIFY] [README.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/fw/README.md)

### 3. Execution Log / Notes
- **WP1:** Authored `FW-ENGINE-BOOTSTRAP.md` covering `PACGameConfig`, `AssetConfig` & catalog, `load_data_file`/`SceneLoader`/polymorphic registry deserialization, fluent builders (`GameEnvironmentBuilder`, `GameContextBuilder`, `GameUIBuilder`), `ComponentRegistry`, and `EventBus`. Verified `DOC-SPC-002` (0 violations).
- **WP2:** Authored `FW-SCENE-RENDERING.md` covering `SceneModel` & entrances, multi-layer parallax & `visible_if`, Y-depth sorting & `PerspectiveScalingModel`, built-in drawables (`static_image`, `animated_sprite`, `moving_image`, player), `SpriteManifestModel`/`ManifestSpriteSheet` lifecycles, and canonical layout/shadow calculations. Verified `DOC-SPC-002` (0 violations).
- **WP3:** Authored `FW-VIEWPORT-CAMERA.md` covering `ViewportManager` letterboxing, three-tier coordinate projection (`screen_to_virtual`, `virtual_to_screen`, `GameplayViewportCoordinator`), `CameraController` smooth follow/deadzone/clamping/pixel-snap, and dynamic zoom via `CameraZoomRequestedEvent`/`CameraResetRequestedEvent`. Verified `DOC-SPC-002` (0 violations).
- **WP4:** Authored `FW-NAVIGATION-MOVEMENT.md` covering geometric Value Objects (`Point`/`PixelPoint`/`PixelPolygon`/`PixelBoundingBox`/`Direction`), walkbox clamping, visibility-graph A* pathfinding & obstacle avoidance, destination/entrance navigation, and autonomous movement controllers (`Patrol`, `Ellipse`, `Stationary`). Verified `DOC-SPC-002` (0 violations).
- **WP5:** Regenerated specification overview catalogs (`docs/product/specs/README.md`, `docs/product/specs/fw/README.md`) via `poetry run python -m tools.ase_compliance.governance.spec.overview` and passed full QA gate (`poetry run python run_qa.py`, 14/14 checks passed).

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Specification Compliance (`DOC-SPC-002`):** `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-SPC-002` -> 0 violations
- [x] **Full QA Suite (Ruff, Pyright, Compliance, Pytest):** `poetry run python run_qa.py` -> All 14 checks passed (80.71s)

### 2. Compliance Check
- [x] Layer boundaries are respected (documentation-only task; zero `src/` or `tests/` modifications).
- [x] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```bash
========================================================================
  SUMMARY (80.71s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.39s)
  [PASS]  Ruff Lint Check (Framework) (0.40s)
  [PASS]  Pyright Type Check (Framework) (48.10s)
  [PASS]  ASE Static Compliance Check (41.67s)
  [PASS]  Pytest Functional (Framework) (67.86s)
  [PASS]  Pytest E2E (Scene Designer) (9.97s)
  [PASS]  Pytest Tools (41.09s)
  [PASS]  Pytest Repository Scripts (21.57s)
  [PASS]  Pytest Agent Skills (56.72s)
  [PASS]  Ruff Format Check (Demo Game) (0.27s)
  [PASS]  Ruff Lint Check (Demo Game) (0.27s)
  [PASS]  Pyright Type Check (Demo Game) (8.74s)
  [PASS]  Pytest Functional (Demo Game) (20.65s)
  [PASS]  Pytest Compliance (Demo Game) (16.53s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 4 user turns / 51 agent steps
- **Phases (Tools & Turns):** Prep: 11 tools (3 user turns) | Impl: 119 tools (1 user turns)
- **Orientation Overhead:** Impl Orient: 119 calls (before first code edit) | Prep Orient: 11 calls
- **Total Tool Invocations:** 130
- **Top Tools:** `call_mcp_tool`: 41 (31.5%), `read_file`: 27 (20.8%), `run_command`: 22 (16.9%), `edit_file`: 15 (11.5%), `update_focus`: 11 (8.5%)
- **Code Churn:** +221 / -106 lines (Net: +115, Total: 327 across 5 files)
- **Read-to-Write Ratio:** 4.40 | **AST-to-View Ratio:** 1.52 | **Targeted Inspection Ratio:** 1.56

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (119 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 Multiple failed commands detected (3 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.

### 4. Actionable Lessons Learned for Repository
- `create-spec-doc/SKILL.md` still references the legacy `scripts/spec_hash.py` path; use `poetry run python -m tools.ase_compliance.governance.spec.drift --sync-hashes <path>` directly to deterministically compute and sync 5-char SHA-256 specification hashes in place.
- Clean execution across all 5 WPs with 0 QA retries and 0 compliance violations (`lessons_learned.md` audited for `TASK-284`).


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-284-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

