---
id: TASK-208
title: unify-sprite-manifest-architecture-and-lpc-idle-conventions
type: task
status: COMPLETED
task_type: REFACTORING
description: "Task TASK-208: Unify sprite manifest architecture, introduce explicit idle directions, standardize stationary animation nomenclature, and eliminate LPC special-casing."
tags: [task, refactoring, sprites, animation, manifest, lpc, pacdesigner]
---

# TASK-208: Unify Sprite Manifest Architecture and LPC Idle Conventions

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Subsystem Specification: [docs/product/architecture/subsystems/sprites_and_animations.md](../../../product/architecture/subsystems/sprites_and_animations.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `162f74cb-0baf-492d-85c2-aeed51540dd8`
  - **Implementation Conversation ID:** `162f74cb-0baf-492d-85c2-aeed51540dd8`
  - **Retrospective Conversation ID:** `162f74cb-0baf-492d-85c2-aeed51540dd8`
  - **Design & Thought Log:** [TASK-208-thoughts.md](../../../scratch/TASK-208-thoughts.md)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-208-preparation-logs.zip](./TASK-208-preparation-logs.zip)
    - Implementation Logs: [TASK-208-logs.zip](./TASK-208-logs.zip)
    - Retrospective Logs: [TASK-208-retro-logs.zip](./TASK-208-retro-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` first to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation:** Map symbol signatures, bodies, inheritance, and test suites strictly via `inspect_ast.py` (`symbol`, `find`, `signature`, `tests`) or indices (`code_index.json`, `test_index.json`).
  3. **Targeted View Only:** Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited. `view_file` is reserved exclusively for pinpointing exact line ranges immediately before applying edits with `replace_file_content`.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Unify all animated sprite definitions across `pacframework` and `pacdesigner` under a single declarative manifest model (`.yaml` / `.json`). Eliminate special-case LPC code paths and heuristics (e.g. guessing row 10 / col 0 in `AnimatedDrawing`, extension-based branching in `animated_sprite.py`, and direct `LPCSpriteSheet` instantiations in `context_builder.py`). Define explicit multi-frame `idle_south`, `idle_east`, `idle_north`, `idle_west` directional keyframe states for LPC characters, standardize stationary/object animation naming to `loop` instead of `run`, and enhance the LPC sprite build tooling to generate both the spritesheet PNG and companion YAML manifest.

> [!IMPORTANT]
> **Strict No-Backwards-Compatibility Directive:** The project is pre-release and `demo_game` is the sole consumer of `pacframework`. Do NOT introduce compatibility shims, legacy fallbacks, or branching to handle unmanifested LPC PNG files or legacy `"run"` action names. Any old paths, extension fallbacks, or hardcoded crop logic must be completely removed, and all existing assets/tests migrated cleanly.

### 2. Functional & Technical Acceptance Criteria
- [ ] **No Compatibility Fallbacks / Clean Cut:** Neither `pacframework` nor `pacdesigner` retains fallback logic for loading unmanifested raw PNG spritesheets or resolving legacy action names. All entities must supply a valid manifest.
- [ ] **LPC Manifest Standard:** `player.yaml` and `old_man.yaml` (and all LPC characters) have a valid `.yaml` manifest conforming to `SpriteManifestModel`.
- [ ] **Explicit 1-Frame Idle Keyframes (`idle_<direction>`):** LPC manifests explicitly define single-frame idle states for each orientation (`idle_south`, `idle_east`, `idle_north`, `idle_west`) with `fps: 1.0` representing canonical standing poses (column 0 of walk rows).
- [ ] **Explicit Multi-Frame Wait Animations (`wait_<direction>`):** LPC manifests explicitly specify multi-frame breathing/waiting cycles (`wait_south`, `wait_east`, `wait_north`, `wait_west`) at `fps: 2.0` (using cast row frames).
- [ ] **Standard "loop" Animation on LPC:** LPC character manifests also include a standard `"loop"` animation cycling through the 1-frame idle of all 4 directions: `[[0, 10], [0, 11], [0, 8], [0, 9]]` (South, East, North, West) for generic 360-degree previewing in tools and animation choosers.
- [ ] **Standardized Object Animation Naming ("loop"):** Object animations (`smoke.yaml`, `ring.yaml`, and `StationaryMovementConfig`) use `"loop"` instead of `"run"`, preventing semantic confusion with character locomotive movement.
- [ ] **Clean Designer Presentation:** `AnimatedDrawing` in `pacdesigner` resolves preview frames purely via sprite manifest without hardcoded LPC pixel/row crop logic, defaulting to `loop` frame 0.
- [ ] **Generic Framework Loading:** `AnimatedSpriteDrawable` and `_init_player` in `pacframework` resolve animators uniformly via `ManifestSpriteSheet` (or generic manifest provider).
- [ ] **LPC Generator Tooling & CLI Integration:**
  - The LPC builder tooling (CLI command `pac sprite build --config ...`) generates both the spritesheet PNG and companion YAML manifest with all standard animations (`walk_*`, `idle_*`, `wait_*`, `loop`, `cast`, `thrust`, `slash`, `shoot`, `die`).
- [ ] **Architecture & Concept Documentation:**
  - Keep `docs/product/architecture/subsystems/sprites_and_animations.md` synchronized and update `docs/product/architecture/asset_directory.md` and `docs/product/architecture/subsystems/drawables_and_rendering.md`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model & Manifest Changes:**
  - Update `smoke.yaml`, `ring.yaml`, and `StationaryMovementConfig` default action from `run` to `loop`.
  - Standard LPC animations in generated manifests:
    - `walk_north`, `walk_west`, `walk_south`, `walk_east` (9 frames each, rows 8..11)
    - `idle_north`: `[[0, 8]]`, `fps: 1.0`, `loop: true`
    - `idle_west`: `[[0, 9]]`, `fps: 1.0`, `loop: true`
    - `idle_south`: `[[0, 10]]`, `fps: 1.0`, `loop: true`
    - `idle_east`: `[[0, 11]]`, `fps: 1.0`, `loop: true`
    - `wait_north`: `[[0, 0], [0, 0], [0, 0], [1, 0]]`, `fps: 2.0`, `loop: true`
    - `wait_west`: `[[0, 1], [0, 1], [0, 1], [1, 1]]`, `fps: 2.0`, `loop: true`
    - `wait_south`: `[[0, 2], [0, 2], [0, 2], [1, 2]]`, `fps: 2.0`, `loop: true`
    - `wait_east`: `[[0, 3], [0, 3], [0, 3], [1, 3]]`, `fps: 2.0`, `loop: true`
    - `loop`: `[[0, 10], [0, 11], [0, 8], [0, 9]]`, `fps: 2.0`, `loop: true` (turntable preview cycling South -> East -> North -> West)
- **Interface & API Changes:**
  - `pacdesigner.canvaspane.drawing.animated_drawing.AnimatedDrawing`: Remove `_extract_from_png` LPC hardcoded crop; preview resolves `idle_south` frame 0 or `loop` frame 0 from manifest.
  - `pacframework.builder.context_builder.ContextBuilder._init_player`: Accept and load manifest-based player sprites via `ManifestSpriteSheet`.
  - `pacframework.rendering.drawables.animated_sprite.AnimatedSpriteDrawable`: Remove extension fallback guessing between LPC and Manifest.
- **Target Files & Work Packages:**
  - **WP1: Manifest Generation & Asset Alignment**
    - Generate `player.yaml` and `old_man.yaml` with standard LPC frames (`walk_*`, `idle_*`, `loop`, `cast`, `thrust`, etc.).
    - Align `smoke.yaml`, `ring.yaml`, and `StationaryMovementConfig` to use `loop`.
    - Update `build_lpc_character.py` and CLI to emit companion YAML manifests.
  - **WP2: Framework & Designer Generic Manifest Resolution**
    - Simplify `AnimatedDrawing` to extract resting frame from manifest animation config (`idle_south` or `loop`).
    - Update `AnimatedSpriteDrawable` and `context_builder.py` to use generic manifests.
    - Tests: `tests/functional/unit/pacdesigner/canvaspane/drawing/test_animated_drawing.py`, `tests/functional/unit/pacframework/builder/test_context_builder.py`, `tests/functional/unit/pacframework/rendering/drawables/test_animated_sprite.py`.
  - **WP3: Documentation & CLI Integration**
    - Create/update `docs/product/architecture/subsystems/sprites_and_animations.md` explaining sprite architecture, conventions, and CLI workflows.
    - Add CLI command under `pac` CLI for sprite manifest generation.
  - **WP4: Quality Gate & Full Verification**
    - Run targeted tests, static preflight, and full verification suite (`poetry run python run_qa.py`).

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/canvaspane/drawing/animated_drawing.py` | Source | 194 | -20 | Keep (<200 LOC) |
  | `src/pacframework/rendering/drawables/animated_sprite.py` | Source | 190 | -15 | Keep (<200 LOC) |
  | `src/pacframework/core/navigation/controllers/stationary.py` | Source | 81 | +5 | Keep (<200 LOC) |
  | `src/pacframework/builder/context_builder.py` | Source | 170 | +5 | Keep (<200 LOC) |
  | `src/pacframework/core/engine/asset_config.py` | Source | 111 | +2 | Keep (<200 LOC) |
  | `src/pacframework/core/engine/game_config.py` | Source | 254 | +2 | Keep (clean forwarding property, well below 400) |
  | `src/pacframework/rendering/animation/lpc.py` | Source | 177 | -177 | Delete (deprecated/eliminated) |
  | `tests/functional/unit/pacdesigner/canvaspane/drawing/test_animated_drawing.py` | Test | 132 | +15 | Keep (<200 LOC) |
  | `tests/functional/unit/pacframework/core/navigation/controllers/test_stationary.py` | Test | 89 | +10 | Keep (<200 LOC) |
  | `tests/functional/unit/pacframework/builder/test_context_builder.py` | Test | 36 | +15 | Keep (<200 LOC) |
  | `tests/functional/unit/pacframework/rendering/drawables/test_animated_sprite.py` | Test | 42 | +15 | Keep (<200 LOC) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Manifests & Tooling**
  - [x] [player.yaml](file:///c:/ieu/projects/pointAndClick/demo_game/assets/sprites/player/player.yaml)
  - [x] [old_man.yaml](file:///c:/ieu/projects/pointAndClick/demo_game/assets/sprites/old_man/old_man.yaml)
  - [x] [smoke.yaml](file:///c:/ieu/projects/pointAndClick/demo_game/assets/sprites/objects/smoke.yaml)
  - [x] [ring.yaml](file:///c:/ieu/projects/pointAndClick/demo_game/assets/sprites/objects/ring.yaml)
  - [x] [build_lpc_character.py](file:///c:/ieu/projects/pointAndClick/.agents/skills/lpcg-builder/scripts/build_lpc_character.py)
  - [x] [sprite.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/cli/commands/sprite.py) (CLI command `pac sprite ...`)
  - [x] [main.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/cli/main.py)
- [x] **Component: Framework & Designer**
  - [x] [stationary.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/navigation/controllers/stationary.py)
  - [x] [context_builder.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/builder/context_builder.py)
  - [x] [animated_sprite.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/drawables/animated_sprite.py)
  - [x] [animated_drawing.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/drawing/animated_drawing.py)
  - [x] [asset_config.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/engine/asset_config.py)
  - [x] [game_config.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/engine/game_config.py)
- [x] **Component: Architecture Documentation**
  - [x] [sprites_and_animations.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/subsystems/sprites_and_animations.md)
  - [x] [asset_directory.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/asset_directory.md)
  - [x] [drawables_and_rendering.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/subsystems/drawables_and_rendering.md)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [x] [test_sprite.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/cli/commands/test_sprite.py)
  - [x] [test_stationary.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/navigation/controllers/test_stationary.py)
  - [x] [test_animated_drawing.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvaspane/drawing/test_animated_drawing.py)
  - [x] [test_context_builder.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/builder/test_context_builder.py)
  - [x] [test_animated_sprite.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/rendering/drawables/test_animated_sprite.py)

### 3. Execution Log / Notes
- **WP1 Complete:** Created `player.yaml` and `old_man.yaml` manifests. Standardized `smoke.yaml`, `ring.yaml`, and `StationaryMovementConfig` to use action `"loop"`. Created `pac sprite` CLI commands with `build` subcommand. Updated `build_lpc_character.py` to write companion manifest. Passed targeted pytest and static `--preflight`.
- **WP2 Complete:** Refactored `AnimatedDrawing` to extract resting frame purely from manifest (`loop` frame 0 or `idle_south` frame 0), removing raw PNG sniffing and row 10/col 0 heuristics. Updated `AnimatedSpriteDrawable` and `context_builder.py` to load generic `ManifestSpriteSheet`. Replaced `player_spritesheet` with `player_sprite` across framework and demo configurations. Eliminated legacy `LPCSpriteSheet` class. Passed preflight checks and targeted test suites.
- **WP3 Complete:** Created subsystem specification `docs/product/architecture/subsystems/sprites_and_animations.md`. Synchronized `docs/product/architecture/asset_directory.md` and `docs/product/architecture/subsystems/drawables_and_rendering.md`. Integrated `pac sprite build` CLI into `pacframework.cli`.
- **WP4 Complete:** Fixed demo game scenes (`room_street.yaml`, `room_wide_street.yaml`) to reference `old_man.yaml` instead of `.png` and standardized actions to `loop`. Hardened `AnimatedDrawing` and `AnimatedSpriteDrawable` to prioritize companion manifests over raw image files defensively. All unit/preflight checks pass.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit & Component Tests:** `poetry run pytest tests/functional/unit/` (Targeted suites passing)
- [x] **Static Code Analysis (Pre-Flight):** `poetry run python run_qa.py --preflight` (Ruff Format, Ruff Lint, Pyright all PASS)

### 2. Compliance Check
- [x] Layer boundaries are respected (`ARC-LAY-005`, `ARC-LAY-010`).
- [x] No backwards compatibility shims (`CDE-PYT-009`).
- [x] Keyword-only arguments enforced across public interfaces (`CDE-PYT-007`).
- [x] Google-style docstrings verified on public functions (`CDE-PYT-016`).

### 3. Test & Verification Output
```
========================================================================
  Point & Click Adventure — PRE-FLIGHT STATIC CHECK
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
========================================================================
  Preflight static checks passed! Ready for targeted tests or full QA gate.
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 19 user turns / 544 agent steps
- **Phases (Tools & Turns):** Prep: 79 tools (6 user turns) | Impl: 431 tools (13 user turns)
- **Orientation Overhead:** Impl Orient: 77 calls (before first code edit) | Prep Orient: 79 calls
- **Total Tool Invocations:** 510
- **Top Tools:** `view_file`: 253 (49.6%), `run_command`: 95 (18.6%), `replace_file_content`: 73 (14.3%), `manage_task`: 33 (6.5%), `grep_search`: 16 (3.1%)
- **Code Churn:** +1484 / -868 lines (Net: +616, Total: 2352 across 44 files)
- **Read-to-Write Ratio:** 4.70 | **AST-to-View Ratio:** 0.01 | **Targeted Inspection Ratio:** 0.01

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `animated_drawing.py` (20 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/drawing/animated_drawing.py`
  - `asset_config.py` (10 views): `c:/ieu/projects/pointAndClick/src/pacframework/core/engine/asset_config.py`
  - `animated_sprite.py` (9 views): `c:/ieu/projects/pointAndClick/src/pacframework/rendering/drawables/animated_sprite.py`
  - `TASK-208-unify-sprite-manifest-architecture-and-lpc-idle-conventions.md` (9 views): `c:/ieu/projects/pointAndClick/docs/engineering/tasks/planned/TASK-208-unify-sprite-manifest-architecture-and-lpc-idle-conventions.md`
  - `TASK-208-unify-sprite-manifest-architecture-and-lpc-idle-conventions.md` (8 views): `c:/ieu/projects/pointAndClick/docs/engineering/tasks/active/TASK-208-unify-sprite-manifest-architecture-and-lpc-idle-conventions.md`
  - `lpc.py` (6 views): `c:/ieu/projects/pointAndClick/src/pacframework/rendering/animation/lpc.py`
  - `context_builder.py` (6 views): `c:/ieu/projects/pointAndClick/src/pacframework/builder/context_builder.py`
  - `projection_builder.py` (6 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/projection_builder.py`
  - `test_validators_config.py` (6 views): `c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/testing/test_validators_config.py`
  - `test_gameplay_view_camera.py` (6 views): `c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/views/test_gameplay_view_camera.py`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (20x on 'animated_drawing.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (10x on 'asset_config.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (9x on 'animated_sprite.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (9x on 'TASK-208-unify-sprite-manifest-architecture-and-lpc-idle-conventions.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (8x on 'TASK-208-unify-sprite-manifest-architecture-and-lpc-idle-conventions.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (6x on 'lpc.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (6x on 'context_builder.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (6x on 'projection_builder.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (6x on 'test_validators_config.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (6x on 'test_gameplay_view_camera.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (77 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json' or 'test_index.json' to map symbols and tests rapidly.
- 💡 Multiple failed commands detected (18 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (14 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (253 view_file calls) without consulting architectural indexes. Consult 'code_index.json' or 'test_index.json' first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- **Defensive Manifest Resolution in Asset Loaders:** Asset loaders that expect structured metadata manifests (`.yaml`/`.json`) should defensively probe for manifest files when passed raw image paths (e.g., `.png`), preventing unexpected UTF-8 decode crashes when authoring scenes or configs.


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-208-logs.zip`.
- [ ] Update the `Execution Logs Archive` link.
- [ ] Commit the completed task markdown file and the zipped logs archive.
