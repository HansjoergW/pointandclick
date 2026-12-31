---
id: TASK-337
title: Add Sprite Manifest Rendering Defaults and Scene Override Inheritance
type: task
status: validating
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-337: Add Sprite Manifest Rendering Defaults and Scene Override Inheritance."
tags: [task, feature_implementation]
---

# TASK-337: Add Sprite Manifest Rendering Defaults and Scene Override Inheritance

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Specification: [FW-SCENE-RENDERING.md](../../../product/specs/fw/FW-SCENE-RENDERING.md), [DSN-INSPECTOR.md](../../../product/specs/dsn/DSN-INSPECTOR.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (`CDE-PYT-018`, `CDE-PYT-021`, `CDE-TST-001`, `CDE-TST-011`, `DOC-SPC-002`, `DOC-SPC-006`, `P-CDE-QT6-013`, `P-CDE-QT6-014`, `P-CDE-QT6-015`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `d421781b-9f13-4d61-8c48-551e4c900e90`
  - **Implementation Conversation ID:** `341fe840-6108-4e91-a5df-a10aac7f8597`
  - **Retrospective Conversation ID:** `341fe840-6108-4e91-a5df-a10aac7f8597`
  - **Design & Thought Log:** [TASK-337-thoughts.md](../../../scratch/TASK-337-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-337-preparation-logs.zip](./TASK-337-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-337-logs.zip](./TASK-337-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-337-retro-logs.zip](./TASK-337-retro-logs.zip) (Optional)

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
Allow global default rendering settings (`draw_shadow`, `anchor_offset_y`, `elevation`) to be declared once inside a **Sprite-Sheet Manifest** (`SpriteManifestModel.defaults: SpriteDefaultsModel`), covering both the `Player` and reusable `animated_sprite` drawables across scenes. Make scene-level overrides (`PlayerSceneModel`, `AnimatedSpriteDrawingModel`, `DrawingBaseModel`) nullable (`None` = inherit from manifest) so runtime resolution follows a 3-tier chain (`Scene override` → `Manifest default` → `Engine fallback`), and update `pacdesigner` inspectors to display effective inherited values with explicit override/reset-to-inherit controls while only serializing explicit overrides to `scene.yaml`.

### 2. Functional & Technical Acceptance Criteria
- [x] **AC-1 (`SpriteDefaultsModel` on `SpriteManifestModel`):** `SpriteManifestModel` accepts an optional `defaults:` YAML/JSON block (`draw_shadow: bool = False`, `anchor_offset_y: int = 0`, `elevation: int = 0`), defaulting all three cleanly when `defaults:` is omitted; `load_sprite_manifest_defaults(manifest_path=...)` parses `defaults` without requiring an active OpenGL/Arcade window, and `ManifestSpriteSheet.manifest_defaults` exposes the parsed `SpriteDefaultsModel`.
- [x] **AC-2 (Nullable Scene Overrides & 3-Tier Resolution):** `PlayerSceneModel` and `AnimatedSpriteDrawingModel` declare `draw_shadow: bool | None = None`, `anchor_offset_y: int | None = None`, and `elevation: int | None = None`; `DrawingBaseModel` declares `anchor_offset_y: int | None = None` and `elevation: int | None = None` (resolving `None` to `0` for `static_image` and `moving_image`). `resolve_sprite_visuals(...)` deterministically resolves `Scene override` -> `Manifest default` -> `Engine fallback (False, 0, 0)`, allowing explicit scene-level `draw_shadow: false` or `anchor_offset_y: 0` to override non-default manifest values.
- [x] **AC-3 (Runtime Wiring for `Player` & `animated_sprite`):** `SceneTransitionCoordinator.change_scene(...)` resolves the `Player`'s effective `draw_shadow`, `anchor_offset_y`, and `elevation` using `scene.player` overrides and `self.player.animator.manifest_defaults` (when `isinstance(self.player.animator, ManifestSpriteSheet)`). `AnimatedSpriteDrawable._ensure_entity(...)` resolves the `MovingEntity`'s effective `draw_shadow`, `anchor_offset_y`, and `elevation` using `self.model` overrides and `animator.manifest_defaults`.
- [x] **AC-4 (`pacdesigner` Canvas Projection & Undo Commands):** `create_player_element` and `project_animated_sprite_drawing` resolve effective visuals via `resolve_sprite_visuals(...)` and `load_sprite_manifest_defaults(...)` so `GamePane` and `EditorPane` match runtime rendering identically. `UpdatePlayerPropertyCommand`, `UpdateDrawingShadowCommand`, and `UpdateDrawingVerticalOffsetsCommand` support both setting explicit overrides and clearing overrides back to `None` (inherit) with full atomic redo/undo.
- [x] **AC-5 (`pacdesigner` Inspector Inherit/Override UX & Clean YAML Persistence):** `PlayerInspector` and `DrawingVisualSection` (for `animated_sprite`) display the effective inherited manifest values when scene fields are `None` with an `(Inherited)` indicator, switch to `(Override)` with an active Reset (`↺`) button when explicitly overridden, restore `None` on Reset via atomic `QUndoCommand`, and `SceneIO.save_scene` omits inherited (`None`) fields from `scene.yaml` while persisting explicit overrides (including `false` and `0`).
- [x] **AC-6 (Specs, E2E Coverage, Demo Game & User Docs):** New constraints `F-FW-SCENE-RENDERING-005-C-005`, `F-FW-SCENE-RENDERING-005-C-006`, `F-DSN-INSPECTOR-004-C-012`, `F-DSN-INSPECTOR-009-C-007` (and `F-DSN-INSPECTOR-009-C-006`) are synced to `IMPLEMENTED` / `true` with unit + E2E tests and hash-verified `e2e_coverage.yaml` entries; user guides under `docs/user/framework/content-author/` and `docs/user/designer/property-inspectors.md` document manifest `defaults:` and scene override inheritance; `poetry run python run_qa.py` passes with ≥90% coverage.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `F-FW-SCENE-RENDERING-005-C-005` | Constraint | `SpriteManifestModel.defaults` (`SpriteDefaultsModel`), `ManifestSpriteSheet.manifest_defaults`, and GPU-free `load_sprite_manifest_defaults` helper (hash `7590d`). | [x] | [x] | [x] |
| `F-FW-SCENE-RENDERING-005-C-006` | Constraint | Nullable scene overrides on `PlayerSceneModel`, `AnimatedSpriteDrawingModel`, and `DrawingBaseModel` with canonical 3-tier `resolve_sprite_visuals` precedence (hash `a0db0`). | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-004-C-012` | Constraint | `DrawingVisualSection` displays inherited manifest defaults for `animated_sprite`, provides Reset-to-Inherit controls via atomic `QUndoCommand`s, and omits `None` on save (hash `88d6f`). | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-009-C-007` | Constraint | `PlayerInspector` displays inherited player manifest defaults, provides Reset-to-Inherit controls via atomic `UpdatePlayerPropertyCommand`, and omits `None` on save (hash `3e8f2`). | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-009-C-006` | Constraint | Close existing E2E coverage gap for `PlayerInspector` `Anchor Offset Y` & `Elevation` editing alongside `C-007` (hash `2c2fd`). | [x] | [x] | [x] |

- **Data Model Changes:**
  - `src/pacframework/rendering/animation/models.py`:
    - Add `SpriteDefaultsModel(BaseModel)` with `draw_shadow: bool = False`, `anchor_offset_y: int = 0`, `elevation: int = 0`.
    - Add `defaults: SpriteDefaultsModel = Field(default_factory=SpriteDefaultsModel, ...)` to `SpriteManifestModel`.
    - Add `ResolvedSpriteVisuals(BaseModel)` (or frozen dataclass with `draw_shadow: bool`, `anchor_offset_y: int`, `elevation: int`).
    - Add pure helper `resolve_sprite_visuals(*, draw_shadow: bool | None, anchor_offset_y: int | None, elevation: int | None, manifest_defaults: SpriteDefaultsModel | None = None) -> ResolvedSpriteVisuals`.
    - Add GPU-free helper `load_sprite_manifest_defaults(*, manifest_path: Path | str) -> SpriteDefaultsModel` (uses `load_data_file` with safe fallback to `SpriteDefaultsModel()` when file is missing/unreadable; probes companion `.yaml`/`.yml`/`.json` if given a binary image path).
  - `src/pacframework/core/scene/models.py`:
    - `PlayerSceneModel`: change `draw_shadow: bool | None = Field(default=None, ...)`, `anchor_offset_y: int | None = Field(default=None, ...)`, `elevation: int | None = Field(default=None, ...)`.
  - `src/pacframework/core/scene/drawings.py`:
    - `DrawingBaseModel`: change `anchor_offset_y: int | None = Field(default=None, ...)` and `elevation: int | None = Field(default=None, ...)` (keeps Pyright subclass invariance clean across all `DrawingBaseModel` subclasses).
  - `src/pacframework/rendering/drawables/animated_sprite.py`:
    - `AnimatedSpriteDrawingModel`: change `draw_shadow: bool | None = Field(default=None, ...)`.
  - `src/pacframework/rendering/drawables/static_image.py` & `moving_image.py`:
    - Resolve `self.model.anchor_offset_y or 0` and `self.model.elevation or 0` (explicit `int(v) if v is not None else 0`) when computing pivots/entity offsets; `MovingImageDrawingModel.draw_shadow` remains `bool = False` (no Sprite-Sheet Manifest).
- **Interface & API Changes:**
  - `src/pacframework/rendering/animation/manifest.py`:
    - `ManifestSpriteSheet.__init__`: eagerly parse `self.manifest_defaults: SpriteDefaultsModel = load_sprite_manifest_defaults(manifest_path=self.manifest_path)` (no GPU/Arcade texture loading during `__init__`).
  - `src/pacframework/presentation/coordinators/scene_coordinator.py`:
    - In `change_scene(...)`: obtain `manifest_defaults = self.player.animator.manifest_defaults if isinstance(self.player.animator, ManifestSpriteSheet) else None`, call `resolve_sprite_visuals(...)`, and apply `resolved.draw_shadow`, `float(resolved.anchor_offset_y)`, `float(resolved.elevation)` to `self.player`.
  - `src/pacframework/rendering/drawables/animated_sprite.py`:
    - In `_ensure_entity(...)`: obtain `manifest_defaults = animator.manifest_defaults if isinstance(animator, ManifestSpriteSheet) else None`, call `resolve_sprite_visuals(...)`, and pass resolved values to `MovingEntity(...)`.
  - `src/pacdesigner/canvaspane/projection/drawable_projection.py` & `src/pacdesigner/canvaspane/registries/drawing_strategies.py`:
    - `create_player_element` and `project_animated_sprite_drawing` load `manifest_defaults = load_sprite_manifest_defaults(manifest_path=...)` and call `resolve_sprite_visuals(...)` to pass effective `draw_shadow`, `anchor_offset_y`, and `elevation` into `AnimatedDrawing` and `create_projected_movement_gizmo`.
    - Static/moving image projections resolve `int(config.anchor_offset_y or 0)` / `int(config.elevation or 0)` safely.
  - `src/pacdesigner/commands/scene_property_commands.py`:
    - `UpdatePlayerPropertyCommand.__init__`: add `clear_draw_shadow: bool = False`, `clear_anchor_offset_y: bool = False`, `clear_elevation: bool = False`, plus `old_anchor_offset_y: int | None = None`, `old_elevation: int | None = None` with explicit `_has_old_anchor` / `_has_old_elevation` tracking so reverting from an override back to `None` (inherited) works identically to `clear_perspective_scaling`.
  - `src/pacdesigner/commands/drawing_commands.py`:
    - `UpdateDrawingShadowCommand`: accept `new_draw_shadow: bool | None` (allowing `None` to reset to inherited on `animated_sprite`) and restore `self._old_draw_shadow: bool | None` on undo.
    - `UpdateDrawingVerticalOffsetsCommand`: add `clear_anchor_offset_y: bool = False`, `clear_elevation: bool = False`, tracking `self._old_anchor_offset_y: int | None` and `self._old_elevation: int | None` so undo restores `None` cleanly.
  - `src/pacdesigner/inspector/sprite_visual_override_widgets.py` (NEW reusable module, proactive decomposition per `CDE-PYT-018` / `CDE-PYT-021`):
    - `OverrideCheckBoxRow(QWidget)`: checkbox + status hint label (`Inherited` / `Override`) + Reset `↺` button (`QToolButton`, hidden/disabled when inherited). Methods: `sync_state(*, override_value: bool | None, inherited_value: bool, supports_inherit: bool = True)`, signals `override_toggled(bool)` and `reset_requested()`.
    - `OverrideSpinBoxRow(QWidget)`: `InspectorSpinBox` + status hint label + Reset `↺` button. Methods: `sync_state(*, override_value: int | None, inherited_value: int, supports_inherit: bool = True)`, signals `preview_changed(int)`, `override_committed(int, int | None)`, and `reset_requested()`.
    - Strictly enforces `P-CDE-QT6-001` (`blockSignals(True)` in-place updates), `P-CDE-QT6-013` (two-tier spinner dispatch), `P-CDE-QT6-014` (`shiboken6.isValid(self)`).
- **Design Decisions & Patterns:**
  - **Single Source of Truth (`DES-ARC-004`):** Both `pacframework` runtime and `pacdesigner` canvas/inspectors call the exact same `resolve_sprite_visuals` and `load_sprite_manifest_defaults` functions from `pacframework.rendering.animation.models`.
  - **No `hasattr`/`getattr`:** Runtime checks `isinstance(animator, ManifestSpriteSheet)` instead of dynamic attribute probing.
  - **Zero-Noise YAML Persistence:** `SceneIO.scene_to_dict` already serializes with `model_dump(exclude_none=True, by_alias=True)`, so inherited (`None`) fields are never written to `scene.yaml`, while explicit `false` or `0` overrides are preserved.
  - **Layer Architecture (`ARC-LAY`):** `SpriteDefaultsModel`, `ResolvedSpriteVisuals`, `resolve_sprite_visuals`, and `load_sprite_manifest_defaults` live in `pacframework.rendering.animation` (no presentation or Qt dependencies); `core.scene` models only hold pure primitive nullable fields (`bool | None`, `int | None`) with zero upward imports to `rendering`; `pacdesigner` imports downward from `pacframework`.
  - **PySide6 C++ Binding Whitelist (`P-CDE-PYT-007`):** Standard `QHBoxLayout`, `QCheckBox`, `QLabel`, `QToolButton`, `InspectorSpinBox` methods used are already whitelisted in `pyproject.toml`.
- **Declarative Overrides & Behavior Suppression:** All overrides are modeled purely declaratively via nullable Pydantic fields (`None` = inherit from manifest, concrete value = scene override); no runtime monkey-patching or event mutation.
- **Target Files & Work Packages:**
  - [x] **WP1: Framework Sprite Manifest Defaults & 3-Tier Runtime Resolution**
    - Source: `src/pacframework/rendering/animation/models.py`, `src/pacframework/rendering/animation/manifest.py`, `src/pacframework/rendering/animation/__init__.py`, `src/pacframework/core/scene/models.py`, `src/pacframework/core/scene/drawings.py`, `src/pacframework/rendering/drawables/animated_sprite.py`, `src/pacframework/rendering/drawables/static_image.py`, `src/pacframework/rendering/drawables/moving_image.py`, `src/pacframework/presentation/coordinators/scene_coordinator.py`
    - Tests: `tests/functional/unit/pacframework/rendering/animation/test_models.py`, `tests/functional/unit/pacframework/rendering/animation/test_manifest.py`, `tests/functional/unit/pacframework/core/scene/test_models.py`, `tests/functional/unit/pacframework/core/scene/test_drawings.py`, `tests/functional/unit/pacframework/rendering/drawables/test_animated_sprite.py`, `tests/functional/unit/pacframework/presentation/coordinators/test_scene_coordinator.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: Scene Designer Canvas Projections & Reversible Clear/Override Undo Commands**
    - Source: `src/pacdesigner/canvaspane/projection/drawable_projection.py`, `src/pacdesigner/canvaspane/registries/drawing_strategies.py`, `src/pacdesigner/commands/scene_property_commands.py`, `src/pacdesigner/commands/drawing_commands.py`
    - Tests: `tests/functional/unit/pacdesigner/canvaspane/projection/test_drawable_projection.py`, `tests/functional/unit/pacdesigner/canvaspane/registries/test_drawing_strategies.py`, `tests/functional/unit/pacdesigner/commands/test_scene_property_commands.py`, `tests/functional/unit/pacdesigner/commands/test_drawing_commands.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: Scene Designer Inherit/Override Inspector Widgets & Integration**
    - Source: `src/pacdesigner/inspector/sprite_visual_override_widgets.py` (NEW), `src/pacdesigner/inspector/player/player_inspector.py`, `src/pacdesigner/inspector/drawing_visual_section.py`
    - Tests: `tests/functional/unit/pacdesigner/inspector/test_sprite_visual_override_widgets.py` (NEW), `tests/functional/unit/pacdesigner/inspector/player/test_player_inspector.py`, `tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP4: E2E Tests, Use Cases, `e2e_coverage.yaml` & Spec Status Synchronization**
    - Source / Docs: `docs/product/specs/fw/FW-SCENE-RENDERING.md`, `docs/product/specs/dsn/DSN-INSPECTOR.md`, `docs/product/usecases/fw/e2e_coverage.yaml`, `docs/product/usecases/dsn/e2e_coverage.yaml`, affected `UC-FW-*.md` / `UC-DSN-*.md`
    - Tests: `tests/functional/e2e/pacframework/test_e2e_fw_scene_rendering.py`, `tests/functional/e2e/pacdesigner/test_e2e_inspector_drawables_and_components.py`, `tests/functional/e2e/pacdesigner/test_e2e_inspector_geometry_and_scene.py`
    - Gate: Targeted E2E pytest + `poetry run python -m tools.ase_compliance e2e-coverage --context fw --only-uncovered` + `dsn` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP5: Demo Game Alignment & User Documentation Sync**
    - Source / Docs: `docs/user/framework/content-author/scenes-and-rendering.md`, `docs/user/framework/content-author/scene-schema-reference.md`, `docs/user/designer/property-inspectors.md`, `demo_game/assets/shared/sprites/player/player.yaml` (showcase `defaults:` if appropriate without breaking existing demo tests)
    - Gate: `poetry run pytest demo_game/tests/` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP6: Compliance, Independent Audit & Full Quality Gate**
    - Verification: Independent read-only subagent audit against `FW-SCENE-RENDERING`, `DSN-INSPECTOR`, `P-CDE-QT6-*`, and `ARC-LAY`, followed by `poetry run python run_qa.py` (Full monolithic QA gate) -> final atomic commit

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacframework/rendering/animation/models.py` | Source | 56 | +65 | Keep (~121 LOC, Green) |
  | `src/pacframework/rendering/animation/manifest.py` | Source | 154 | +8 | Keep (~162 LOC, Green) |
  | `src/pacframework/core/scene/models.py` | Source | 164 | +5 | Keep (~169 LOC, Green) |
  | `src/pacframework/core/scene/drawings.py` | Source | 61 | +4 | Keep (~65 LOC, Green) |
  | `src/pacframework/rendering/drawables/animated_sprite.py` | Source | 167 | +15 | Keep (~182 LOC, Green) |
  | `src/pacframework/rendering/drawables/static_image.py` | Source | 119 | +4 | Keep (~123 LOC, Green) |
  | `src/pacframework/rendering/drawables/moving_image.py` | Source | 191 | +6 | Keep (~197 LOC, Green) |
  | `src/pacframework/presentation/coordinators/scene_coordinator.py` | Source | 149 | +15 | Keep (~164 LOC, Green) |
  | `src/pacdesigner/canvaspane/projection/drawable_projection.py` | Source | 79 | +15 | Keep (~94 LOC, Green) |
  | `src/pacdesigner/canvaspane/registries/drawing_strategies.py` | Source | 309 | +20 | Keep (~329 LOC, Green) |
  | `src/pacdesigner/commands/scene_property_commands.py` | Source | 329 | +35 | Keep (~364 LOC, Green) |
  | `src/pacdesigner/commands/drawing_commands.py` | Source | 538 | +25 | Cohesive (~563 LOC, Soft Advisory; small delta on existing commands) |
  | `src/pacdesigner/inspector/sprite_visual_override_widgets.py` | Source (NEW) | 0 | +160 | Proactive Decomposition (extracts shared inherit/override UI rows) |
  | `src/pacdesigner/inspector/player/player_inspector.py` | Source | 398 | +25 | Keep (~423 LOC, Green via widget extraction) |
  | `src/pacdesigner/inspector/drawing_visual_section.py` | Source | 482 | +25 | Cohesive (~507 LOC, Soft Advisory via widget extraction) |
  | `tests/functional/unit/pacframework/rendering/animation/test_models.py` | Test | 69 | +80 | Keep (~149 LOC, Green) |
  | `tests/functional/unit/pacframework/rendering/animation/test_manifest.py` | Test | 95 | +35 | Keep (~130 LOC, Green) |
  | `tests/functional/unit/pacframework/core/scene/test_models.py` | Test | 121 | +25 | Keep (~146 LOC, Green) |
  | `tests/functional/unit/pacframework/core/scene/test_drawings.py` | Test | 54 | +20 | Keep (~74 LOC, Green) |
  | `tests/functional/unit/pacframework/rendering/drawables/test_animated_sprite.py` | Test | 62 | +60 | Keep (~122 LOC, Green) |
  | `tests/functional/unit/pacframework/presentation/coordinators/test_scene_coordinator.py` | Test | 248 | +55 | Keep (~303 LOC, Green) |
  | `tests/functional/unit/pacdesigner/canvaspane/projection/test_drawable_projection.py` | Test | 315 | +45 | Keep (~360 LOC, Green) |
  | `tests/functional/unit/pacdesigner/canvaspane/registries/test_drawing_strategies.py` | Test | 130 | +45 | Keep (~175 LOC, Green) |
  | `tests/functional/unit/pacdesigner/commands/test_scene_property_commands.py` | Test | 153 | +55 | Keep (~208 LOC, Green) |
  | `tests/functional/unit/pacdesigner/commands/test_drawing_commands.py` | Test | 207 | +55 | Keep (~262 LOC, Green) |
  | `tests/functional/unit/pacdesigner/inspector/test_sprite_visual_override_widgets.py` | Test (NEW) | 0 | +130 | Keep (~130 LOC, Green; mirrored path) |
  | `tests/functional/unit/pacdesigner/inspector/player/test_player_inspector.py` | Test | 144 | +65 | Keep (~209 LOC, Green) |
  | `tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py` | Test | 200 | +65 | Keep (~265 LOC, Green) |
  | `tests/functional/e2e/pacframework/test_e2e_fw_scene_rendering.py` | E2E Test | 351 | +50 | Keep (~401 LOC, Green) |
  | `tests/functional/e2e/pacdesigner/test_e2e_inspector_drawables_and_components.py` | E2E Test | 183 | +45 | Keep (~228 LOC, Green) |
  | `tests/functional/e2e/pacdesigner/test_e2e_inspector_geometry_and_scene.py` | E2E Test | 194 | +55 | Keep (~249 LOC, Green) |
- **ADR Reference:** N/A (extends existing `Sprite-Sheet Manifest` schema and `DES-ARC-004` pure layout/resolution pattern).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).
*(If deviations were necessary, document them here explicitly with justification)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Framework Sprite Manifest Defaults & Runtime Resolution (WP1)**
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/animation/models.py)
  - [MODIFY] [manifest.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/animation/manifest.py)
  - [MODIFY] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/animation/__init__.py)
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/models.py)
  - [MODIFY] [drawings.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/drawings.py)
  - [MODIFY] [scene_manager.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/scene_manager.py)
  - [MODIFY] [animated_sprite.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/drawables/animated_sprite.py)
  - [MODIFY] [static_image.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/drawables/static_image.py)
  - [MODIFY] [moving_image.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/drawables/moving_image.py)
  - [MODIFY] [scene_coordinator.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/coordinators/scene_coordinator.py)
- [x] **Component: Scene Designer Canvas Projections & Undo Commands (WP2)**
  - [MODIFY] [drawable_projection.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/projection/drawable_projection.py)
  - [MODIFY] [drawing_strategies.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/registries/drawing_strategies.py)
  - [MODIFY] [scene_property_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/scene_property_commands.py)
  - [MODIFY] [drawing_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/drawing_commands.py)
- [x] **Component: Scene Designer Inherit/Override Inspector Widgets & Integration (WP3)**
  - [NEW] [sprite_visual_override_widgets.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/sprite_visual_override_widgets.py)
  - [MODIFY] [player_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/player/player_inspector.py)
  - [MODIFY] [drawing_visual_section.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/drawing_visual_section.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests (WP1)**
  - [MODIFY] [test_models.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/rendering/animation/test_models.py)
  - [MODIFY] [test_manifest.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/rendering/animation/test_manifest.py)
  - [MODIFY] [test_models.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/scene/test_models.py)
  - [MODIFY] [test_drawings.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/scene/test_drawings.py)
  - [MODIFY] [test_animated_sprite.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/rendering/drawables/test_animated_sprite.py)
  - [MODIFY] [test_scene_coordinator.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/coordinators/test_scene_coordinator.py)
- [x] **Unit Tests (WP2)**
  - [MODIFY] [test_drawable_projection.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvaspane/projection/test_drawable_projection.py)
  - [MODIFY] [test_drawing_strategies.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvaspane/registries/test_drawing_strategies.py)
  - [MODIFY] [test_scene_property_commands.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/commands/test_scene_property_commands.py)
  - [MODIFY] [test_drawing_commands.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/commands/test_drawing_commands.py)
- [x] **Unit Tests (WP3)**
  - [NEW] [test_sprite_visual_override_widgets.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/test_sprite_visual_override_widgets.py)
  - [MODIFY] [test_player_inspector.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/player/test_player_inspector.py)
  - [MODIFY] [test_drawing_visual_section.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py)
- [x] **E2E Tests & Drivers (WP4)**
  - [MODIFY] [gameplay_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacframework/support/gameplay_driver.py)
  - [MODIFY] [inspector_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/support/inspector_driver.py)
  - [MODIFY] [test_e2e_fw_scene_rendering.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacframework/test_e2e_fw_scene_rendering.py)
  - [MODIFY] [test_e2e_inspector_drawables_and_components.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/test_e2e_inspector_drawables_and_components.py)
  - [MODIFY] [test_e2e_inspector_geometry_and_scene.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/test_e2e_inspector_geometry_and_scene.py)

### 3. Execution Log / Notes
- **WP1:** Added `SpriteDefaultsModel`, `ResolvedSpriteVisuals`, `resolve_sprite_visuals`, and GPU-free `load_sprite_manifest_defaults` in `pacframework.rendering.animation.models`. Exposed `ManifestSpriteSheet.manifest_defaults` eagerly in `__init__`. Converted `PlayerSceneModel` (`draw_shadow`, `anchor_offset_y`, `elevation`), `DrawingBaseModel` (`anchor_offset_y`, `elevation`), and `AnimatedSpriteDrawingModel` (`draw_shadow`) to nullable overrides (`None` = inherit). Wired 3-tier resolution in `SceneTransitionCoordinator.change_scene`, `AnimatedSpriteDrawable._ensure_entity`, `StaticImageDrawable`, `MovingImageDrawable`, and `SceneManager` obstacle pivot calculation. All 35 targeted WP1 unit tests and `pacframework` Ruff/Pyright checks pass.
- **WP2:** Updated `create_player_element` and `project_animated_sprite_drawing` to resolve effective visuals via `load_sprite_manifest_defaults` + `resolve_sprite_visuals`, and safe-defaulted nullable offsets in static/moving image projections. Extended `UpdatePlayerPropertyCommand`, `UpdateDrawingShadowCommand`, and `UpdateDrawingVerticalOffsetsCommand` to support setting, clearing to `None` (inherit), and undoing back to a `None` baseline across two-tier spinner previews.
- **WP3:** Extracted reusable `OverrideCheckBoxRow` and `OverrideSpinBoxRow` widgets in `src/pacdesigner/inspector/sprite_visual_override_widgets.py` with two-tier spinner dispatch, `(Inherited)` / `(Override)` indicators, and Reset (`↺`) buttons. Integrated into `PlayerInspector` and `DrawingVisualSection` with atomic `QUndoCommand` reset support and clean YAML omission of inherited (`None`) fields.
- **WP4:** Added FW and DSN E2E tests covering manifest defaults inheritance, explicit `False`/`0` overrides, inspector Reset-to-Inherit buttons, undo/redo, and clean YAML persistence. Synced `FW-SCENE-RENDERING.md`, `DSN-INSPECTOR.md`, `fw/e2e_coverage.yaml`, `dsn/e2e_coverage.yaml`, and spec marker hashes (`DOC-SPC-002` / `DOC-SPC-006` 0 drift).
- **WP5:** Documented `SpriteManifestModel.defaults`, 3-tier resolution precedence, and `pacdesigner` inherit/override/reset UX in `scenes-and-rendering.md`, `scene-schema-reference.md`, and `property-inspectors.md`. Showcased explicit `defaults:` block in `demo_game/assets/shared/sprites/player/player.yaml`.
- **WP6 (Independent Audit):** Independent read-only `research` subagent (`a5fb6dc1-031a-48a3-807f-de951a412903`) audited all changed files against `FW-SCENE-RENDERING`, `DSN-INSPECTOR`, `ARC-LAY`, `P-CDE-QT6-*`, and `docs/user/`. Verdict: **PASS — No defects found.**

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** All framework, designer, E2E, tools, scripts, skills, and demo_game test suites -> `poetry run python run_qa.py`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (104.15s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.32s)
  [PASS]  Ruff Lint Check (Framework) (0.32s)
  [PASS]  Pyright Type Check (Framework) (49.97s)
  [PASS]  ASE Static Compliance Check (51.64s)
  [PASS]  Pytest Functional (Framework) (62.87s)
  [PASS]  Pytest E2E (Scene Designer) (20.89s)
  [PASS]  Pytest E2E (Framework) (17.47s)
  [PASS]  Pytest Tools (51.69s)
  [PASS]  Pytest Repository Scripts (14.73s)
  [PASS]  Pytest Agent Skills (51.45s)
  [PASS]  Ruff Format Check (Demo Game) (0.22s)
  [PASS]  Ruff Lint Check (Demo Game) (0.21s)
  [PASS]  Pyright Type Check (Demo Game) (7.85s)
  [PASS]  Pytest Functional (Demo Game) (16.38s)
  [PASS]  Pytest Compliance (Demo Game) (12.92s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 3 user turns / 78 agent steps
- **Phases (Tools & Turns):** Prep: 13 tools (1 user turns) | Impl: 227 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 19 calls (before first code edit) | Prep Orient: 13 calls
- **Total Tool Invocations:** 240
- **Top Tools:** `edit_file`: 71 (29.6%), `read_file`: 66 (27.5%), `run_command`: 40 (16.7%), `update_focus`: 25 (10.4%), `call_mcp_tool`: 25 (10.4%)
- **Code Churn:** +3321 / -1592 lines (Net: +1729, Total: 4913 across 51 files)
- **Read-to-Write Ratio:** 0.80 | **AST-to-View Ratio:** 0.38 | **Targeted Inspection Ratio:** 0.39

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `drawing_visual_section.py` (5 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/drawing_visual_section.py`
  - `player_inspector.py` (4 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/player/player_inspector.py`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (5x on 'drawing_visual_section.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'player_inspector.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (19 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 Multiple failed commands detected (5 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (11 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- When patching synthetic sprite manifests in E2E tests (`tests/functional/support/resources/`), verify whether a `.yaml` manifest co-exists alongside `.json` (e.g. `player.yaml` takes precedence over `player.json` in `ManifestSpriteSheet`).
- User documentation under `docs/user/` must cite Feature IDs (`F-*`) rather than Constraint IDs (`F-*-C-*`) to satisfy `P-DOC-SPC-008` / `P-DOC-SPC-009`.
- Prefer explicit `git add <paths>` over `git add -A` per Work Package commit to avoid sweeping unrelated concurrent edits in shared workspaces.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-337-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

