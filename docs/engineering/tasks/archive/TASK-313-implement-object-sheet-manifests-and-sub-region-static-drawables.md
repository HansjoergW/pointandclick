---
id: TASK-313
title: Implement Object Sheet Manifests and Sub-Region Static Drawables
type: task
status: validating
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-313: Implement Object Sheet Manifests and Sub-Region Static Drawables."
tags: [task, feature_implementation, object_sheet, rendering, designer]
---

# TASK-313: Implement Object Sheet Manifests and Sub-Region Static Drawables

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Spec Session: [SPEC-SESSION-019](../../specs/archive/SPEC-SESSION-019-object-sheet-drawables.md)
  - Domain Glossary: [glossary.md](../../../domain/glossary.md) (`Object Sheet`, `Object-Sheet Manifest`)
  - Domain Rules: [domain_rules.md](../../../domain/domain_rules.md) (`DR-007`)
  - Specifications:
    - [FW-SCENE-RENDERING.md](../../../product/specs/fw/FW-SCENE-RENDERING.md) (`F-FW-SCENE-RENDERING-004-C-004`, `F-FW-SCENE-RENDERING-007`, `F-FW-SCENE-RENDERING-007-C-001..003`)
    - [FW-CLI.md](../../../product/specs/fw/FW-CLI.md) (`F-FW-CLI-002-C-004`)
    - [DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md) (`F-DSN-CANVAS-008-C-014`)
    - [DSN-HIERARCHY.md](../../../product/specs/dsn/DSN-HIERARCHY.md) (`F-DSN-HIERARCHY-005-C-003`)
    - [DSN-INSPECTOR.md](../../../product/specs/dsn/DSN-INSPECTOR.md) (`F-DSN-INSPECTOR-004-C-009`, `F-DSN-INSPECTOR-007-C-008..009`)
  - Active Guidelines: [architecture.md](../../guidelines/architecture.md) (`DES-ARC-004`, `P-DES-ARC-005`), [code.md](../../guidelines/code.md) (`CDE-PYT-018`, `CDE-PYT-021`, `P-CDE-PYT-007`, `P-CDE-QT6-012`, `P-CDE-QT6-014`, `P-CDE-QT6-015`), [tests.md](../../guidelines/tests.md) (`CDE-TST-001`, `CDE-TST-011`), [spec.md](../../guidelines/spec.md) (`DOC-SPC-002`, `DOC-SPC-003`, `DOC-SPC-006`, `P-DOC-SPC-008`, `P-DOC-SPC-009`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `18f688f4-069f-4eb2-960e-635e21069348`
  - **Implementation Conversation ID:** `b20727d0-0e38-40fe-b396-8be119558108`
  - **Retrospective Conversation ID:** `b20727d0-0e38-40fe-b396-8be119558108`
  - **Design & Thought Log:** [TASK-313-thoughts.md](../../../scratch/TASK-313-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-313-preparation-logs.zip](./TASK-313-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-313-logs.zip](./TASK-313-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-313-retro-logs.zip](./TASK-313-retro-logs.zip) (Optional)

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

### 1. Goal
Enable `pacframework` and `pacdesigner` to load, render, validate, and visually select individual named objects cropped from composite `Object Sheet` images (such as `demo_game/assets/objects/wild_west_shop_objectsheet.png`) via declarative `Object-Sheet Manifest` YAML files (`ObjectSheetManifestModel`). Both `StaticImageDrawingModel` (`static_img_object`) and `MovingImageDrawingModel` (`moving_image`) support an optional `object_id` alongside `image`, with 1:1 sub-region rendering parity on Arcade and `GamePane`, expanded inline object tiles in `ScopedAssetPicker`, schema export via `pac schema export`, and synchronized architecture and user documentation.

*(Note: `F-DSN-SHELL-004` — the visual Object Sheet Slicer dialog — remains `DRAFT` and is explicitly out of scope for this task.)*

### 2. Functional & Technical Acceptance Criteria
- [x] `ObjectSheetManifestModel` and `ObjectRegionModel` validate YAML/JSON manifests with non-empty `sheet_id`, non-empty `image`, and `objects: dict[str, ObjectRegionModel]` using `DR-007` integer top-left pixel bounds (`x >= 0`, `y >= 0`, `width > 0`, `height > 0`, rejecting fractional floats).
- [x] `pac schema export` supports `object_sheet` (`ObjectSheetManifestModel`) in `SCHEMA_REGISTRY` (both full export and `-s object_sheet`).
- [x] `StaticImageDrawingModel` and `MovingImageDrawingModel` accept optional `object_id: str | None = None` with a model validator requiring non-empty `object_id` when `image` ends with `.yaml`/`.yml` and forbidding `object_id` for standalone binary images.
- [x] A shared static-image/object-sheet loader resolves `image` consistently against `assets_path` (and resolves manifest backing images relative to the manifest directory with `assets_path` fallback), validates `object_id` existence and region bounds, caches cropped `arcade.Texture` instances per `(manifest_path, object_id)`, and raises `InvalidAssetManifestError` / `AssetNotFoundError` on invalid or missing inputs.
- [x] Both `StaticImageDrawable` and `MovingImageDrawable` delegate texture loading to the shared loader.
- [x] In `pacdesigner`, `StaticDrawing` resolves `Object-Sheet Manifest`s and crops the backing `QPixmap` via `QPixmap.copy(x, y, width, height)` with caching, rendering `GamePane` in 1:1 visual parity with `pacframework` (with clean fallback if invalid).
- [x] `ScopedAssetPicker` defaults to `assets/objects/` for `static_img_object` and `moving_image`, expands valid `Object-Sheet Manifest` `.yaml`/`.yml` files inline into individual cropped-thumbnail tiles searchable by `object_id` and `sheet_id`, suppresses backing sheet PNGs from standalone tiles, skips malformed YAMLs with a logged warning, pre-selects the active `(asset_path, object_id)` tile on re-open, and returns a typed `(asset_path, object_id)` result.
- [x] `AddDrawingDialog` initializes `StaticImageDrawingModel` with both `image` and `object_id` and sizes default `drawbox` from the cropped object dimensions.
- [x] `DrawingVisualSection` displays both `image` and `object_id`, computes aspect ratio from the cropped object dimensions, and commits `(image, object_id)` transitions (including clearing `object_id` when switching to a standalone image) in a single atomic `QUndoCommand` without intermediate validation errors.
- [x] E2E tests, Use Case documents, and `e2e_coverage.yaml` cover all newly implemented `FW-*` and `DSN-*` constraints (`DOC-SPC-006`).
- [x] Architecture docs (`asset_directory.md`, `scene_data_model.md`, `renderer_hierarchy.md`, `registry.md`, `subsystems/drawables_and_rendering.md`, `subsystems/cli.md`, `subsystems/scene_designer_canvas.md`, `subsystems/scene_designer_inspector.md`), `surface_ownership.yaml` (`P-DOC-SPC-009`), and user docs (`docs/user/framework/`, `docs/user/designer/`) are reviewed and updated.
- [x] Full QA gate (`poetry run python run_qa.py`) passes with >90% coverage and zero compliance violations.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `F-FW-SCENE-RENDERING-004-C-004` | Constraint | `object_id` on `StaticImageDrawingModel` & `MovingImageDrawingModel` + validator + shared `assets_path` loader | [x] | [x] | [x] |
| `F-FW-SCENE-RENDERING-007` | Feature | Declarative Object-Sheet Manifests & Sub-Region Texture Loading | [x] | [x] | [x] |
| `F-FW-SCENE-RENDERING-007-C-001` | Constraint | `ObjectSheetManifestModel` & `ObjectRegionModel` schema (`DR-007` integers) | [x] | [x] | [x] |
| `F-FW-SCENE-RENDERING-007-C-002` | Constraint | Manifest parsing, bounds validation, and `(manifest_path, object_id)` texture cache | [x] | [x] | [x] |
| `F-FW-SCENE-RENDERING-007-C-003` | Constraint | Explicit `InvalidAssetManifestError` / `AssetNotFoundError` on invalid/missing manifests or regions | [x] | [x] | [x] |
| `F-FW-CLI-002-C-004` | Constraint | `object_sheet` registered in `SCHEMA_REGISTRY` for `pac schema export` | [x] | [x] | [x] |
| `F-DSN-CANVAS-008-C-014` | Constraint | `StaticDrawing` crops backing `QPixmap` via `QPixmap.copy(...)` for `GamePane` parity | [x] | [x] | [x] |
| `F-DSN-HIERARCHY-005-C-003` | Constraint | `AddDrawingDialog` scopes `static_img_object` to `assets/objects/`, sets `object_id` and cropped `drawbox` | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-004-C-009` | Constraint | `DrawingVisualSection` shows `image` + `object_id`, cropped aspect ratio, atomic `(image, object_id)` commit | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-007-C-008` | Constraint | `ScopedAssetPicker` inline manifest expansion in `assets/objects/`, search, malformed-YAML skip | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-007-C-009` | Constraint | Backing sheet PNG suppression, `(asset_path, object_id)` pre-selection and typed selection return | [x] | [x] | [x] |

- **Data Model Changes:**
  - New module `src/pacframework/rendering/object_sheet.py`:
    - `ObjectRegionModel(BaseModel)`: `x: StrictInt | int` (`ge=0`, integer pixel grid per `DR-007` rejecting fractional floats), `y: int` (`ge=0`), `width: int` (`gt=0`), `height: int` (`gt=0`).
    - `ObjectSheetManifestModel(BaseModel)`: `sheet_id: str = Field(min_length=1)`, `image: str = Field(min_length=1)`, `objects: dict[str, ObjectRegionModel] = Field(default_factory=dict)`.
  - `StaticImageDrawingModel` & `MovingImageDrawingModel`:
    - Add `object_id: str | None = Field(default=None, description="Optional object identifier within an Object-Sheet Manifest.")`.
    - Add `@model_validator(mode="after")` validating: if `Path(self.image).suffix.lower() in {".yaml", ".yml"}` then `self.object_id` must be a non-empty string; otherwise `self.object_id` must be `None`.
- **Interface & API Changes:**
  - `src/pacframework/rendering/object_sheet.py` exports:
    - `ObjectRegionModel`, `ObjectSheetManifestModel`
    - `resolve_object_sheet_region(*, manifest_path: Path, object_id: str, assets_path: Path | None = None) -> tuple[Path, ObjectRegionModel]` (pure, Arcade-independent helper reusable by both `pacframework` and `pacdesigner` per `DES-ARC-004` / `DR-004`)
    - `load_static_image_texture(*, image: str, object_id: str | None = None, assets_path: Path | None = None) -> arcade.Texture` (resolves path, loads full image or crops region via PIL/Arcade with `(resolved_manifest, object_id)` cache)
    - `clear_object_sheet_texture_cache() -> None` (test isolation helper per `LL-IMP-026`)
  - `src/paccli/commands/schema.py`: Register `"object_sheet": ObjectSheetManifestModel` in `SCHEMA_REGISTRY`.
  - `src/pacdesigner/dialogs/scoped_asset_picker.py`:
    - Add `AssetSelection(NamedTuple)` or frozen dataclass `(asset_path: str, object_id: str | None = None)`.
    - Constructor accepts optional `current_object_id: str | None = None`.
    - Expose `get_selected_asset_selection() -> AssetSelection | None` alongside `get_selected_asset() -> str | None` (returning `asset_path` for callers that only browse standalone images like backgrounds/foregrounds).
  - `src/pacdesigner/canvaspane/drawing/static_drawing.py`:
    - `StaticDrawing.__init__` accepts optional `object_id: str | None = None` and `assets_path: Path | None = None` (or `source_rect: tuple[int, int, int, int] | None = None` computed via `resolve_object_sheet_region`). Passing `source_rect: tuple[int, int, int, int] | None = None` into `StaticDrawing` keeps `StaticDrawing` purely visual and decoupled from YAML parsing, while `drawing_strategies.py` resolves `(image_path, source_rect)` via `resolve_object_sheet_region`!
    - Note: `"copy"` is already whitelisted in `pyproject.toml` (`[tool.compliance.keyword_only_calls]`), so `QPixmap.copy(x, y, width, height)` requires no whitelist edit.
  - `src/pacdesigner/commands/drawing_commands.py`:
    - Add `UpdateDrawingAssetCommand(BaseCommand)` that atomically updates `(image, object_id)` together (e.g. via `model_copy(update={"image": ..., "object_id": ...})` or direct atomic attribute assignment + `model_validate`) so switching between standalone PNG and sheet object never hits an invalid intermediate state on do/undo/redo, and is invoked from `DrawingVisualSection._on_browse_asset` (`P-DES-ARC-005`).
- **Design Decisions & Patterns:**
  - **Shared Manifest Resolution (`DES-ARC-004`):** `resolve_object_sheet_region` lives in `pacframework.rendering.object_sheet` (pure Pydantic + `Path` + `load_data_file`, no Arcade/Qt dependency) so both `pacframework` (`load_static_image_texture`) and `pacdesigner` (`drawing_strategies.py`, `ScopedAssetPicker`, `DrawingVisualSection`, `AddDrawingDialog`) share identical resolution and validation semantics.
  - **UI Method Decomposition (`CDE-PYT-021`):** Decompose `ScopedAssetPicker` asset discovery into private helpers (`_scan_object_sheet_manifests()`, `_add_object_sheet_tiles()`, `_add_standalone_image_tiles()`, `_select_initial_item()`) to keep `_populate_assets()` flat and well below Ruff complexity thresholds.
  - **Headless Qt & Registry Safety (`LL-IMP-026`, `P-CDE-QT6-014`, `P-CDE-QT6-015`):** Guard `DrawingVisualSection.refresh()` with `shiboken6.isValid(self)`, avoid `.isVisible()` in headless tests, and reset texture caches in unit test fixtures.
- **Declarative Overrides & Behavior Suppression:** None required (additive declarative manifest support).
- **Target Files & Work Packages:**
  - [x] **WP1: Framework Object-Sheet Models, Shared Sub-Region Loader & CLI Schema Export**
    - Source:
      - `[NEW]` `src/pacframework/rendering/object_sheet.py`
      - `[MODIFY]` `src/pacframework/rendering/__init__.py`
      - `[MODIFY]` `src/pacframework/rendering/drawables/static_image.py`
      - `[MODIFY]` `src/pacframework/rendering/drawables/moving_image.py`
      - `[MODIFY]` `src/paccli/commands/schema.py`
    - Tests:
      - `[NEW]` `tests/functional/unit/pacframework/rendering/test_object_sheet.py`
      - `[MODIFY]` `tests/functional/unit/pacframework/rendering/drawables/test_static_image.py`
      - `[MODIFY]` `tests/functional/unit/pacframework/rendering/drawables/test_moving_image.py`
      - `[MODIFY]` `tests/functional/unit/paccli/commands/test_schema.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: Scene Designer Canvas Parity (`StaticDrawing` & Drawing Projection)**
    - Source:
      - `[MODIFY]` `src/pacdesigner/canvaspane/drawing/static_drawing.py`
      - `[MODIFY]` `src/pacdesigner/canvaspane/registries/drawing_strategies.py`
    - Tests:
      - `[MODIFY]` `tests/functional/unit/pacdesigner/canvaspane/drawing/test_static_drawing.py`
      - `[NEW]` `tests/functional/unit/pacdesigner/canvaspane/registries/test_drawing_strategies.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: Expanded `ScopedAssetPicker`, `AddDrawingDialog`, `DrawingVisualSection` & Atomic Undo Command**
    - Source:
      - `[MODIFY]` `src/pacdesigner/dialogs/scoped_asset_picker.py`
      - `[MODIFY]` `src/pacdesigner/hierarchy/add_drawing_dialog.py`
      - `[MODIFY]` `src/pacdesigner/commands/drawing_commands.py`
      - `[MODIFY]` `src/pacdesigner/inspector/drawing_visual_section.py`
    - Tests:
      - `[MODIFY]` `tests/functional/unit/pacdesigner/dialogs/test_scoped_asset_picker.py`
      - `[MODIFY]` `tests/functional/unit/pacdesigner/hierarchy/test_add_drawing_dialog.py`
      - `[MODIFY]` `tests/functional/unit/pacdesigner/commands/test_drawing_commands.py`
      - `[MODIFY]` `tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP4: E2E Tests, Use Cases & `e2e_coverage.yaml` Alignment (`DOC-SPC-006`)**
    - Tests:
      - `[MODIFY]` `tests/functional/e2e/pacframework/test_e2e_fw_scene_rendering.py`
      - `[MODIFY]` `tests/functional/e2e/pacframework/test_e2e_fw_cli.py`
      - `[MODIFY]` `tests/functional/e2e/pacdesigner/test_e2e_canvas_rendering_and_hotspots.py`
      - `[MODIFY]` `tests/functional/e2e/pacdesigner/test_e2e_hierarchy_lifecycle_and_parallax.py`
      - `[MODIFY]` `tests/functional/e2e/pacdesigner/test_e2e_inspector_drawables_and_components.py`
      - `[MODIFY]` `tests/functional/e2e/pacdesigner/test_e2e_inspector_pickers.py`
    - Docs/Registries:
      - Update corresponding `docs/product/usecases/fw/UC-FW-*.md`, `docs/product/usecases/dsn/UC-DSN-*.md`, `docs/product/usecases/fw/e2e_coverage.yaml`, and `docs/product/usecases/dsn/e2e_coverage.yaml`.
    - Gate: Targeted E2E pytest + `poetry run python -m tools.ase_compliance e2e-coverage` -> `git commit`
  - [x] **WP5: Spec Status Sync, Architecture Documentation & User Documentation Updates**
    - Specs & Surface Ownership:
      - Promote `SPEC-SESSION-019` `DEFINED` constraints/features to `IMPLEMENTED` (`Tested: true`) in `FW-SCENE-RENDERING.md`, `FW-CLI.md`, `DSN-CANVAS.md`, `DSN-HIERARCHY.md`, `DSN-INSPECTOR.md` (keeping `F-DSN-SHELL-004` as `DRAFT`).
      - Register new public symbols (`ObjectRegionModel`, `ObjectSheetManifestModel`, `resolve_object_sheet_region`, `load_static_image_texture`, `clear_object_sheet_texture_cache`) in `docs/product/specs/fw/surface_ownership.yaml` (`P-DOC-SPC-009`).
    - Architecture & User Documentation (review and update all affected overviews):
      - `[MODIFY]` `docs/product/architecture/asset_directory.md` (`assets/objects/` & `Object-Sheet Manifest` + `Object Sheet` pairing)
      - `[MODIFY]` `docs/product/architecture/scene_data_model.md` (Drawable Visual component overview: `image` + optional `object_id`)
      - `[MODIFY]` `docs/product/architecture/renderer_hierarchy.md` (Drawable & Renderer hierarchy overview: `StaticImageDrawingModel`/`MovingImageDrawingModel` + shared sub-region loader)
      - `[MODIFY]` `docs/product/architecture/registry.md` (Drawable registry overview: `"static_img_object"` and `"moving_image"` Object Sheet sub-region support)
      - `[MODIFY]` `docs/product/architecture/subsystems/drawables_and_rendering.md` (`ObjectSheetManifestModel`, `ObjectRegionModel`, `object_sheet.py` shared loader)
      - `[MODIFY]` `docs/product/architecture/subsystems/cli.md` (`pac schema export` `object_sheet` registration)
      - `[MODIFY]` `docs/product/architecture/subsystems/scene_designer_canvas.md` (`StaticDrawing` cropped `QPixmap.copy(...)` parity)
      - `[MODIFY]` `docs/product/architecture/subsystems/scene_designer_inspector.md` (`ScopedAssetPicker` inline Object Sheet expansion & `DrawingVisualSection` `object_id` handling)
      - `[MODIFY]` `docs/user/framework/` & `docs/user/designer/` (Object Sheet authoring, scene `object_id` usage, expanded `ScopedAssetPicker`)
      - Run `poetry run python -m tools.indexing` to refresh `module_map.md`, `code_index.json`, `test_index.json`.
    - Gate: `poetry run python -m tools.ase_compliance check` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP6: Compliance, Independent Audit & Full Quality Gate**
    - Verification: `poetry run python run_qa.py` (Full monolithic QA gate) + independent read-only subagent audit -> final atomic commit.

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacframework/rendering/object_sheet.py` | Source | 0 (NEW) | ~140 | Keep (Green zone) |
  | `src/pacframework/rendering/drawables/static_image.py` | Source | 122 | ~25 | Keep (Green zone) |
  | `src/pacframework/rendering/drawables/moving_image.py` | Source | 182 | ~25 | Keep (Green zone) |
  | `src/paccli/commands/schema.py` | Source | 105 | ~5 | Keep (Green zone) |
  | `src/pacdesigner/canvaspane/drawing/static_drawing.py` | Source | 118 | ~20 | Keep (Green zone) |
  | `src/pacdesigner/canvaspane/registries/drawing_strategies.py` | Source | 215 | ~30 | Keep (Green zone) |
  | `src/pacdesigner/dialogs/scoped_asset_picker.py` | Source | 246 | ~130 | Keep (~376 LOC, decompose helpers per `CDE-PYT-021`) |
  | `src/pacdesigner/hierarchy/add_drawing_dialog.py` | Source | 138 | ~35 | Keep (Green zone) |
  | `src/pacdesigner/commands/drawing_commands.py` | Source | 395 | ~55 | Keep (~450 LOC, green zone; monitor <500) |
  | `src/pacdesigner/inspector/drawing_visual_section.py` | Source | 326 | ~65 | Keep (~391 LOC, green zone) |
  | `tests/functional/unit/pacframework/rendering/test_object_sheet.py` | Test | 0 (NEW) | ~160 | Keep (Green zone) |
  | `tests/functional/unit/pacframework/rendering/drawables/test_static_image.py` | Test | 26 | ~60 | Keep (Green zone) |
  | `tests/functional/unit/pacframework/rendering/drawables/test_moving_image.py` | Test | 95 | ~60 | Keep (Green zone) |
  | `tests/functional/unit/paccli/commands/test_schema.py` | Test | 82 | ~25 | Keep (Green zone) |
  | `tests/functional/unit/pacdesigner/canvaspane/drawing/test_static_drawing.py` | Test | 88 | ~55 | Keep (Green zone) |
  | `tests/functional/unit/pacdesigner/canvaspane/registries/test_drawing_strategies.py` | Test | 0 (NEW) | ~80 | Keep (Green zone) |
  | `tests/functional/unit/pacdesigner/dialogs/test_scoped_asset_picker.py` | Test | 103 | ~140 | Keep (Green zone) |
  | `tests/functional/unit/pacdesigner/hierarchy/test_add_drawing_dialog.py` | Test | 49 | ~60 | Keep (Green zone) |
  | `tests/functional/unit/pacdesigner/commands/test_drawing_commands.py` | Test | 200 | ~65 | Keep (Green zone) |
  | `tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py` | Test | 148 | ~80 | Keep (Green zone) |
  | `tests/functional/e2e/pacframework/test_e2e_fw_scene_rendering.py` | Test (E2E) | 146 | ~65 | Keep (Green zone) |
  | `tests/functional/e2e/pacframework/test_e2e_fw_cli.py` | Test (E2E) | 176 | ~30 | Keep (Green zone) |
  | `tests/functional/e2e/pacdesigner/test_e2e_canvas_rendering_and_hotspots.py` | Test (E2E) | 149 | ~45 | Keep (Green zone) |
  | `tests/functional/e2e/pacdesigner/test_e2e_hierarchy_lifecycle_and_parallax.py` | Test (E2E) | 225 | ~45 | Keep (Green zone) |
  | `tests/functional/e2e/pacdesigner/test_e2e_inspector_drawables_and_components.py` | Test (E2E) | 170 | ~55 | Keep (Green zone) |
  | `tests/functional/e2e/pacdesigner/test_e2e_inspector_pickers.py` | Test (E2E) | 55 | ~80 | Keep (Green zone) |
- **ADR Reference:** None required (extends existing manifest-driven rendering architecture established for `SpriteManifestModel`).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](../../guidelines/).
*(If deviations were necessary, document them here explicitly with justification)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **WP1: Framework Object-Sheet Models, Shared Loader & CLI Schema Export**
  - [NEW] [object_sheet.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/object_sheet.py)
  - [MODIFY] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/__init__.py)
  - [MODIFY] [static_image.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/drawables/static_image.py)
  - [MODIFY] [moving_image.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/drawables/moving_image.py)
  - [MODIFY] [schema.py](file:///c:/ieu/projects/pointAndClick/src/paccli/commands/schema.py)
- [x] **WP2: Scene Designer Canvas Parity**
  - [MODIFY] [static_drawing.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/drawing/static_drawing.py)
  - [MODIFY] [drawing_strategies.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/registries/drawing_strategies.py)
- [x] **WP3: Expanded `ScopedAssetPicker`, `AddDrawingDialog`, `DrawingVisualSection` & Atomic Undo Command**
  - [MODIFY] [scoped_asset_picker.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/dialogs/scoped_asset_picker.py)
  - [MODIFY] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/dialogs/__init__.py)
  - [MODIFY] [add_drawing_dialog.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/hierarchy/add_drawing_dialog.py)
  - [MODIFY] [drawing_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/drawing_commands.py)
  - [MODIFY] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/__init__.py)
  - [MODIFY] [drawing_visual_section.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/drawing_visual_section.py)
  - [MODIFY] [drawing_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/drawing_inspector.py)

#### Test Code Changes (New & Modified Tests)
- [x] **WP1 Unit Tests**
  - [NEW] [test_object_sheet.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/rendering/test_object_sheet.py)
  - [MODIFY] [test_static_image.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/rendering/drawables/test_static_image.py)
  - [MODIFY] [test_moving_image.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/rendering/drawables/test_moving_image.py)
  - [MODIFY] [test_schema.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/paccli/commands/test_schema.py)
- [x] **WP2 Unit Tests**
  - [MODIFY] [test_static_drawing.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvaspane/drawing/test_static_drawing.py)
  - [NEW] [test_drawing_strategies.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvaspane/registries/test_drawing_strategies.py)
- [x] **WP3 Unit Tests**
  - [MODIFY] [test_scoped_asset_picker.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/dialogs/test_scoped_asset_picker.py)
  - [MODIFY] [test_add_drawing_dialog.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/hierarchy/test_add_drawing_dialog.py)
  - [MODIFY] [test_drawing_commands.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/commands/test_drawing_commands.py)
  - [MODIFY] [test_drawing_visual_section.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py)
- [x] **WP4 E2E Tests & Coverage Maps**
  - [MODIFY] [test_e2e_fw_scene_rendering.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacframework/test_e2e_fw_scene_rendering.py)
  - [MODIFY] [test_e2e_fw_cli.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacframework/test_e2e_fw_cli.py)
  - [MODIFY] [test_e2e_canvas_rendering_and_hotspots.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/test_e2e_canvas_rendering_and_hotspots.py)
  - [MODIFY] [test_e2e_hierarchy_lifecycle_and_parallax.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/test_e2e_hierarchy_lifecycle_and_parallax.py)
  - [MODIFY] [test_e2e_inspector_pickers.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/test_e2e_inspector_pickers.py)
  - [MODIFY] [hierarchy_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/support/hierarchy_driver.py)
  - [MODIFY] [e2e_coverage.yaml](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/fw/e2e_coverage.yaml)
  - [MODIFY] [e2e_coverage.yaml](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/dsn/e2e_coverage.yaml)

### 3. Execution Log / Notes
- **WP1:** Implemented `ObjectRegionModel`, `ObjectSheetManifestModel`, `resolve_object_sheet_region`, `load_static_image_texture`, and `clear_object_sheet_texture_cache` in `pacframework.rendering.object_sheet`. Added `object_id` + model validator and shared loader delegation to `StaticImageDrawingModel`/`StaticImageDrawable` and `MovingImageDrawingModel`/`MovingImageDrawable`. Registered `object_sheet` in `paccli.commands.schema.SCHEMA_REGISTRY`. Targeted unit tests (16 passed) and `--preflight` passed.
- **WP2:** Added `source_rect` cropping (`QPixmap.copy(...)` + bounds guard + caching) to `StaticDrawing` and Object-Sheet region resolution with clean fallback in `project_static_image_drawing`. Targeted unit tests and `--preflight` passed.
- **WP3:** Expanded `ScopedAssetPicker` with `AssetSelection`, inline Object-Sheet expansion, backing PNG suppression, search filtering, malformed YAML warning skip, and `(asset_path, object_id)` pre-selection. Updated `AddDrawingDialog` for `object_id` and cropped `drawbox` sizing. Added `UpdateDrawingAssetCommand` for atomic `(image, object_id)` undo/redo and wired `DrawingVisualSection` + `DrawingInspector` with `object_id` display and cropped aspect ratio. Targeted unit tests and `--preflight` passed.
- **WP4:** Added FW and DSN E2E coverage for Object-Sheet rendering, `pac schema export -s object_sheet`, `StaticDrawing` `GamePane` parity, `AddDrawingDialog` cropped `drawbox`, expanded `ScopedAssetPicker` suppression, and atomic `UpdateDrawingAssetCommand` Undo/Redo; registered all 11 spec IDs in `fw/e2e_coverage.yaml` and `dsn/e2e_coverage.yaml`. Targeted E2E tests, `e2e-coverage`, and `--preflight` passed.
- **WP5:** Promoted all 11 `SPEC-SESSION-019` spec items to `IMPLEMENTED` (`Tested: true`), verified package ownership in `surface_ownership.yaml`, updated all 8 architecture docs (`asset_directory.md`, `scene_data_model.md`, `renderer_hierarchy.md`, `registry.md`, `drawables_and_rendering.md`, `cli.md`, `scene_designer_canvas.md`, `scene_designer_inspector.md`) and user guides (`cli-reference.md`, `scenes-and-rendering.md`, `property-inspectors.md`), and refreshed `tools.indexing`. Compliance & `--preflight` passed.
- **WP6 (Independent Audit & QA Gate):** Read-only `research` subagent audit (`7d1e5d7a-9b7e-4bfa-9d05-33764757e6a5`) verified 10/11 Spec IDs and flagged 2 defects: (1) `project_static_image_drawing` asserted `StaticImageDrawingModel` only instead of also supporting `MovingImageDrawingModel` (`F-DSN-CANVAS-008-C-014`); (2) `DrawingVisualSection._get_native_aspect()` skipped `DocumentContext.resolve_asset_path()` / `assets/`-relative fallback (`F-DSN-INSPECTOR-004-C-009`). Both defects were fixed with mirrored unit tests (`test_project_moving_image_drawing_resolves_object_sheet_subregion` + `objects/shop.yaml` aspect test), docstring audit cache synced, and `--preflight` passed.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** Targeted unit & E2E suites + full `poetry run pytest tests/` via `run_qa.py`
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
  SUMMARY (82.60s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.34s)
  [PASS]  Ruff Lint Check (Framework) (0.36s)
  [PASS]  Pyright Type Check (Framework) (42.33s)
  [PASS]  ASE Static Compliance Check (40.63s)
  [PASS]  Pytest Functional (Framework) (52.03s)
  [PASS]  Pytest E2E (Scene Designer) (16.66s)
  [PASS]  Pytest E2E (Framework) (10.77s)
  [PASS]  Pytest Tools (43.95s)
  [PASS]  Pytest Repository Scripts (17.40s)
  [PASS]  Pytest Agent Skills (47.25s)
  [PASS]  Ruff Format Check (Demo Game) (0.26s)
  [PASS]  Ruff Lint Check (Demo Game) (0.28s)
  [PASS]  Pyright Type Check (Demo Game) (8.30s)
  [PASS]  Pytest Functional (Demo Game) (19.52s)
  [PASS]  Pytest Compliance (Demo Game) (12.03s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 5 user turns / 101 agent steps
- **Phases (Tools & Turns):** Prep: 15 tools (2 user turns) | Impl: 243 tools (3 user turns)
- **Orientation Overhead:** Impl Orient: 27 calls (before first code edit) | Prep Orient: 15 calls
- **Total Tool Invocations:** 258
- **Top Tools:** `edit_file`: 73 (28.3%), `read_file`: 67 (26.0%), `update_focus`: 36 (14.0%), `run_command`: 34 (13.2%), `call_mcp_tool`: 29 (11.2%)
- **Code Churn:** +1027 / -174 lines (Net: +853, Total: 1201 across 50 files)
- **Read-to-Write Ratio:** 4.00 | **AST-to-View Ratio:** 0.43 | **Targeted Inspection Ratio:** 0.45

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (27 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 Multiple failed commands detected (7 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (10 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- **Shared Registry Projector Verification:** When modifying a canvas projector (e.g. `project_static_image_drawing`), check `drawing_projector_registry` registrations first to confirm all discriminator types routed to that factory (both `static_img_object` and `moving_image`) are supported without narrow `isinstance` assertions.
- **YAML Parse Error Handling on Directory Scans:** `load_data_file()` propagates `yaml.YAMLError` on syntactically broken YAML files; always catch `yaml.YAMLError` alongside `(EngineError, ValidationError, ValueError, OSError)` in resilient directory scanners (`ScopedAssetPicker`) and manifest loaders (`object_sheet.py`).
- **Single-Window Win32 Arcade E2E Isolation:** On Windows, opening a second `arcade.Window` in the same E2E test module can trigger `pyglet.gl.lib.GLException (0x1282)`; consolidate multi-feature rendering assertions into steps within a single `GameplayAppDriver` test function.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-313-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
