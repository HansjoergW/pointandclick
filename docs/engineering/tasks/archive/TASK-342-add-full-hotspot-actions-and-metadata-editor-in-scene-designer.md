---
id: TASK-342
title: Add Full Hotspot Actions and Metadata Editor in Scene Designer
type: task
status: validating
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-342: Add Full Hotspot Actions and Metadata Editor in Scene Designer."
tags: [task, feature_implementation]
---

# TASK-342: Add Full Hotspot Actions and Metadata Editor in Scene Designer

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Specifications (Designer — Spec-First updates required):
    - [DSN-INSPECTOR.md](../../../product/specs/dsn/DSN-INSPECTOR.md) (`HotspotInspector` & `EmbeddedHotspotSection` authoring capabilities)
    - [DSN-COMMAND-UNDO.md](../../../product/specs/dsn/DSN-COMMAND-UNDO.md) (Atomic undo/redo commands for Hotspot actions and metadata mutations)
  - Specifications (Framework — Runtime Contract SSOT):
    - [FW-INTERACTION-INVENTORY.md](../../../product/specs/fw/FW-INTERACTION-INVENTORY.md) (`F-FW-INTERACTION-INVENTORY-001`, `003`, `005`, `008` — `HotspotModel`, two-button verbs `talk`/`use`/`walk`/`look`, `use_item_<id>`, `enabled`, `visible_if`)
    - [FW-UI-HUD.md](../../../product/specs/fw/FW-UI-HUD.md) (`F-FW-UI-HUD-008` — hover tooltip `name_key`/`name` and `change_scene:` → `exit` cursor derivation)
  - User Documentation (Reference & Post-Implementation Sync):
    - [property-inspectors.md](../../../user/designer/property-inspectors.md) (Scene Designer inspector documentation to update)
    - [hotspots-and-inventory.md](../../../user/framework/content-author/hotspots-and-inventory.md) (Content Author reference for Hotspot actions, two-button LMB/RMB routing, and item-on-hotspot keys)
  - Related Task: [TASK-341](../archive/TASK-341-implement-two-button-interaction-mode-and-context-aware-hover-cursor.md) (Implemented runtime two-button mode & hover cursor in `pacframework`)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (`CDE-QT6`, `P-CDE-QT6-013`, `P-CDE-QT6-014`, `P-DES-ARC-005`, `CDE-PYT-018`, `CDE-PYT-021`, `CDE-TST-001`, `DOC-SPC-002`, `DOC-SPC-006`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `3f76a889-342f-44d4-9d52-f0b96a28a0e9`
  - **Implementation Conversation ID:** `93cf13cc-a924-4dc9-a4ea-b93b60b274c4`
  - **Retrospective Conversation ID:** `93cf13cc-a924-4dc9-a4ea-b93b60b274c4`
  - **Design & Thought Log:** [TASK-342-thoughts.md](../../../scratch/TASK-342-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-342-preparation-logs.zip](./TASK-342-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-342-logs.zip](./TASK-342-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-342-retro-logs.zip](./TASK-342-retro-logs.zip) (Optional)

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
Enable full visual authoring of **Hotspot** `actions` (`look`, `use`, `talk`, `walk`, `use_item_<id>`, and custom verb keys) and metadata (`name`, `name_key`, `walk_to`, `enabled`, `visible_if`) directly inside the Scene Designer (`pacdesigner`) for **both** standalone Hotspots (`HotspotInspector`) and embedded Drawable Hotspots (`EmbeddedHotspotSection`).

Currently:
- `EmbeddedHotspotSection` (`src/pacdesigner/inspector/hotspot/embedded_hotspot_section.py`) only exposes `Name` and `Walk To` (no `Actions` editor, no `name_key`, `enabled`, or `visible_if`).
- `HotspotInspector` (`src/pacdesigner/inspector/hotspot_inspector.py`) only renders text fields for action keys that already exist in `hotspot.actions` and provides no `+ Add Action` / `- Remove Action` controls or `enabled`/`visible_if` fields.

A shared reusable Hotspot Actions & Metadata editor widget (backed by atomic `QUndoCommand`s and payload autocomplete for `ink:`, `cutscene:`, `change_scene:`, and `audio:`) will let authors configure two-button interactions (`TASK-341`) and item-on-hotspot puzzles entirely inside the Scene Designer without editing `scene.yaml` by hand.

### 2. Functional & Technical Acceptance Criteria
- [x] **AC-1 (Shared Metadata Editing — Standalone & Embedded):** Both `HotspotInspector` (standalone Hotspots) and `EmbeddedHotspotSection` (embedded Drawing Hotspots) expose editable controls for `Name` (`name`), `Name Key` (`name_key`), optional `Walk To` (checkable toggle + integer X/Y `InspectorSpinBox`es; unchecking clears `walk_to` to `None`), `Enabled` (`enabled` checkbox, default `True`), and `Visible If` (`visible_if` Ink condition field; empty input normalizes to `None`).
- [x] **AC-2 (Full Actions CRUD — Add / Edit / Remove):** Both inspectors display all existing `(verb, payload)` entries in `hotspot.actions` with inline payload editing, a per-row `-` remove button, and an `+ Add Action` row with an editable verb selector pre-populated with unused standard verbs (`look`, `use`, `talk`, `walk`) and discovered `use_item_<id>` keys from the project's inventory database, rejecting empty or duplicate verb keys without mutating the model.
- [x] **AC-3 (Payload Autocomplete):** Action payload `QLineEdit` fields attach a case-insensitive `QCompleter` populated with `cutscene:<id>` (scene cutscenes), `change_scene:<scene_id>` (project Scene Bundles), `audio:<relative_path>` (project/scene audio assets), `ink:<knot>` (discovered `.ink` knot headers), and canonical action prefixes (`ink:`, `cutscene:`, `change_scene:`, `audio:`).
- [x] **AC-4 (Atomic Undo/Redo & Cross-Panel Sync):** Every metadata edit (`name`, `name_key`, `walk_to`, `enabled`, `visible_if`) and action mutation (add, edit, remove) on **both** standalone and embedded Hotspots executes through `QUndoStack` (`UpdateHotspotPropertyCommand`, `AddHotspotActionCommand`, `UpdateHotspotActionCommand`, `RemoveHotspotActionCommand`), emits `hotspot_changed` (and `drawing_changed` for embedded targets), preserves widget focus by updating unchanged action rows in-place, and cleanly restores prior state (including `None` values and removed/added keys) on Undo/Redo.
- [x] **AC-5 (Persistence & User Docs Sync):** Saving a scene with `SceneIO.save_scene` persists all authored Hotspot metadata and actions cleanly (omitting `None` optional fields), and [property-inspectors.md](../../../user/designer/property-inspectors.md) documents the updated Hotspot Inspector and Embedded Hotspot Section capabilities.
- [x] **AC-6 (E2E & Coverage Compliance):** Unit tests (strictly mirrored under `tests/functional/unit/`), E2E tests (`UC-DSN-003` and `UC-DSN-012`), `docs/product/usecases/dsn/e2e_coverage.yaml`, and full QA (`poetry run python run_qa.py`, >=90% coverage, zero Ruff/Pyright/compliance errors) pass.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `F-DSN-INSPECTOR-003-C-004` | Constraint | Shared `HotspotPropertiesWidget` exposes `name`, `name_key`, checkable `walk_to`, `enabled`, `visible_if` with atomic undo/redo on standalone and embedded Hotspots (`46ff9`). | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-003-C-005` | Constraint | Full `Actions` CRUD editor (`+ Add Action` with standard + `use_item_<id>` verb suggestions, in-place payload edit, per-row `-` remove) via atomic `QUndoCommand`s (`91210`). | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-003-C-006` | Constraint | Case-insensitive `QCompleter` payload suggestions for `cutscene:`, `change_scene:`, `audio:`, `ink:`, and canonical prefixes (`d7742`). | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-004-C-008` | Constraint | Embedded Hotspot component on drawings exposes localized `name_key` and action verbs without requiring polygon boundary definition (`4c83f`). | [x] | [x] | [x] |
| `F-DSN-COMMAND-UNDO-002-C-003` | Constraint | `UpdateHotspotPropertyCommand` atomically mutates/reverses `name`, `name_key`, `walk_to`, `enabled`, `visible_if`, `actions` with unset-sentinel `None` clearing and `drawing_changed` emission (`56cce`). | [x] | [x] | [x] |
| `F-DSN-COMMAND-UNDO-002-C-004` | Constraint | `AddHotspotActionCommand`, `UpdateHotspotActionCommand`, and `RemoveHotspotActionCommand` atomically mutate/reverse individual `(verb, payload)` entries on standalone and embedded Hotspots (`46a53`). | [x] | [x] | [x] |

- **Data Model Changes:**
  - None. `HotspotModel` and `EmbeddedHotspotModel` (`src/pacframework/core/interactions/models.py`) already define `name`, `name_key`, `walk_to`, `actions`, `visible_if`, and `enabled` (`default=True`).
- **Interface & API Changes:**
  - **`src/pacdesigner/commands/hotspot_commands.py`** (Layer: `designer.commands`):
    - Define module-level sentinel `_UNSET: Final[object] = object()` (or `UNSET_VALUE`).
    - Extend `UpdateHotspotPropertyCommand.__init__(*, context: DocumentContext, hotspot_id: str, name: str | None | object = _UNSET, name_key: str | None | object = _UNSET, walk_to: PixelPoint | None | object = _UNSET, actions: dict[str, str] | None | object = _UNSET, enabled: bool | object = _UNSET, visible_if: str | None | object = _UNSET, text: str = "Update Hotspot Properties") -> None`:
      - Resolves target via `SceneIO.find_hotspot_target(scene=context.scene, hotspot_id=hotspot_id)`.
      - Captures old values only for fields where `new_val is not _UNSET` (distinguishing "unchanged" from "explicitly cleared to `None`").
      - `_apply_properties(...)` mutates `hs`, emits `self._context.hotspot_changed.emit(self._hotspot_id)`, and when `drawing is not None and drawing.id is not None`, also emits `self._context.drawing_changed.emit(drawing.id)`.
    - Add `AddHotspotActionCommand(BaseCommand)`:
      - `__init__(*, context: DocumentContext, hotspot_id: str, verb: str, action_value: str = "") -> None`
      - `redo()` sets `hs.actions[self._verb] = self._action_value` (if key absent) and emits `hotspot_changed` (+ `drawing_changed` if embedded).
      - `undo()` pops `self._verb` (restoring prior absence) and emits `hotspot_changed` (+ `drawing_changed` if embedded).
    - Add `RemoveHotspotActionCommand(BaseCommand)`:
      - `__init__(*, context: DocumentContext, hotspot_id: str, verb: str) -> None`
      - Captures `_old_value: str | None` and `_had_key: bool` on init.
      - `redo()` pops `self._verb` and emits `hotspot_changed` (+ `drawing_changed` if embedded).
      - `undo()` restores `hs.actions[self._verb] = self._old_value` (when `_had_key` was `True`) and emits `hotspot_changed` (+ `drawing_changed` if embedded).
    - Export `AddHotspotActionCommand` and `RemoveHotspotActionCommand` from `src/pacdesigner/commands/__init__.py`.
  - **`src/pacdesigner/commands/cutscene_commands.py`** (Layer: `designer.commands`):
    - Update `UpdateHotspotActionCommand.redo()` and `.undo()` to resolve targets via `SceneIO.find_hotspot_target` so embedded hotspots also emit `self.context.drawing_changed.emit(drawing.id)` alongside `hotspot_changed`.
  - **`src/pacdesigner/inspector/hotspot/action_suggestions.py`** (NEW, Layer: `designer.inspector`):
    - Pure helper class `HotspotActionSuggestionProvider`:
      - `STANDARD_VERBS: tuple[str, ...] = ("look", "use", "talk", "walk")`
      - `CANONICAL_PREFIXES: tuple[str, ...] = ("ink:", "cutscene:", "change_scene:", "audio:")`
      - `build_verb_suggestions(*, context: DocumentContext, existing_verbs: Iterable[str]) -> list[str]`: returns unused standard verbs followed by unused `use_item_<id>` keys loaded from project inventory database (`assets/shared/data/items.{yaml,yml,json}` or `assets/data/items.{yaml,yml,json}` via `InventoryDatabaseModel` / `yaml.safe_load`, graceful fallback to `[]` on missing/invalid file).
      - `build_payload_suggestions(*, context: DocumentContext) -> list[str]`: aggregates `CANONICAL_PREFIXES`, `cutscene:<cid>` from `context.scene.cutscenes`, `change_scene:<bundle.scene_id>` from `ProjectResolver.discover_scene_bundles(project_root=context.project_root)`, `audio:<rel_path>` from scene-local/shared audio directories (`*.wav`, `*.ogg`, `*.mp3`, `*.flac`), and `ink:<knot>` parsed via regex `^\s*===\s*([A-Za-z_][A-Za-z0-9_]*)\s*=*` from scene-local `story.ink` and shared `assets/shared/story/**/*.ink` / `assets/story/**/*.ink`.
  - **`src/pacdesigner/inspector/hotspot/hotspot_properties_widget.py`** (NEW, Layer: `designer.inspector`):
    - Shared reusable widget `HotspotPropertiesWidget(QWidget)` parameterized by `*, context: DocumentContext, hotspot_id: str | None = None, drawing_id: str | None = None, parent: QWidget | None = None` (exactly one target provided).
    - Decomposed helper methods (`CDE-PYT-021`):
      - `_build_metadata_form()`: builds `Name` (`_name_edit`), `Name Key` (`_name_key_edit`), `Walk To` (`_walk_to_chk`, `_walk_x_spin`, `_walk_y_spin`), `Enabled` (`_enabled_chk`), `Visible If` (`_visible_if_edit`).
      - `_build_actions_group()`: builds `Actions` `QGroupBox` with dynamic rows container (`_actions_rows_layout`) and `+ Add Action` row (`_new_verb_combo` editable `QComboBox`, `_add_action_btn` `QPushButton`).
      - `_resolve_target() -> tuple[str, HotspotModel | EmbeddedHotspotModel] | None`: resolves canonical `hotspot_id` and model for either standalone or embedded mode.
      - `refresh() -> None`: guarded by `shiboken6.isValid(self)`; calls `_refresh_metadata(hs=...)` and `_refresh_actions(hs=...)`.
      - `_refresh_actions(*, hs: HotspotModel | EmbeddedHotspotModel) -> None`: updates existing row `QLineEdit`s and `QCompleter`s in-place (`blockSignals(True)`) when keys match (`P-CDE-QT6-001`), only inserting/removing row widgets when keys were added or removed, and refreshes `_new_verb_combo` items.
      - Commit handlers (`_on_name_committed`, `_on_name_key_committed`, `_on_walk_to_toggled`, `_on_walk_to_committed`, `_on_enabled_toggled`, `_on_visible_if_committed`, `_on_add_action_clicked`, `_on_action_committed`, `_on_remove_action_clicked`) — all dispatching `QUndoCommand`s via `self._context.push_command(command=...)`.
      - **Walk-To Toggle Semantics:** When `_walk_to_chk` is unchecked, X/Y spinboxes are disabled and `UpdateHotspotPropertyCommand(..., walk_to=None)` is pushed; when checked, X/Y spinboxes are enabled and `UpdateHotspotPropertyCommand(..., walk_to=PixelPoint(x=_walk_x_spin.value(), y=_walk_y_spin.value()))` is pushed.
      - **Add Action UX:** Clicking `+ Add` (or pressing Enter in `_new_verb_combo`) trims the verb key, rejects empty/duplicate keys with no mutation, pushes `AddHotspotActionCommand(..., verb=verb, action_value="")`, clears the combo input, and focuses the newly created payload `QLineEdit` so the author can type immediately.
  - **`src/pacdesigner/inspector/hotspot_inspector.py`** (Layer: `designer.inspector`):
    - Composes `self._properties = HotspotPropertiesWidget(context=context, hotspot_id=hotspot_id, parent=self)` above the `Polygon Boundary` `CoordinateListWidget`, forwarding `refresh()` and exposing `@property` accessors (`properties_widget`, `_name_edit`, `_walk_x_spin`, `_walk_y_spin`, `_action_edits`) and `_on_walk_to_committed` delegating to `self._properties` so existing unit/E2E callers (`test_inspector_panel.py`, `inspector_driver.py`) remain intact without duplication.
  - **`src/pacdesigner/inspector/hotspot/embedded_hotspot_section.py`** (Layer: `designer.inspector`):
    - Composes `self._properties = HotspotPropertiesWidget(context=context, drawing_id=drawing_id, parent=self)` inside the `QGroupBox("Hotspot Interaction")`, delegates `refresh()` (hiding the section when `drawing.hotspot is None`), and exposes `@property` accessors (`properties_widget`, `_name_edit`, `_walk_x_spin`, `_walk_y_spin`, `_action_edits`) delegating to `self._properties`. Removes direct `self._context.update_drawing_hotspot(...)` calls so all mutations use `QUndoStack`.
  - **E2E Driver Support (`tests/functional/e2e/pacdesigner/support/inspector_hotspot_driver.py` — NEW):**
    - Dedicated small mixin (keeping `inspector_driver.py` safely under 800 LOC!) mixed into `DesignerAppDriver` providing E2E helpers for editing Hotspot metadata (`name`, `name_key`, `walk_to` toggle/coords, `enabled`, `visible_if`) and Actions (`add_hotspot_action`, `edit_hotspot_action`, `remove_hotspot_action`) on both `HotspotInspector` and `EmbeddedHotspotSection`.
- **Design Decisions & Patterns:**
  - **Composition over Inheritance:** `HotspotPropertiesWidget` is composed into both `HotspotInspector` (standalone + polygon) and `EmbeddedHotspotSection` (drawing card, no polygon), guaranteeing 100% feature parity and single-source-of-truth maintenance.
  - **Strict `QUndoStack` Discipline (`P-DES-ARC-005`):** Every concrete `BaseCommand` subclass (`UpdateHotspotPropertyCommand`, `AddHotspotActionCommand`, `UpdateHotspotActionCommand`, `RemoveHotspotActionCommand`) has live UI callers in `HotspotPropertiesWidget`. Zero direct model mutation bypasses.
  - **PySide6 Signal & Lifecycle Safety (`P-CDE-QT6-001`, `P-CDE-QT6-014`):** `shiboken6.isValid(self)` guard in `refresh()`, `blockSignals(True)` on programmatic updates, in-place `QLineEdit` updates for existing verb keys, keyword-only slots with explicit lambda adapters (`CDE-QT6-008`).
  - **Layer Compliance (`ARC-LAY`):** All new code resides strictly in `src/pacdesigner/commands/` and `src/pacdesigner/inspector/hotspot/`, importing only downward from `pacdesigner.state` and `pacframework.core` (no `pacframework` changes required).
- **Declarative Overrides & Behavior Suppression:** Not applicable (pure editor authoring feature; no engine behavior suppression).
- **Target Files & Work Packages:**
  - [x] **WP1: Atomic Hotspot Property & Action Undo Commands + Suggestion Provider**
    - Source:
      - `src/pacdesigner/commands/hotspot_commands.py` (extend `UpdateHotspotPropertyCommand` with sentinel `None` clearing + `name_key`/`enabled`/`visible_if`/`drawing_changed`; add `AddHotspotActionCommand`, `RemoveHotspotActionCommand`)
      - `src/pacdesigner/commands/__init__.py` (export new commands)
      - `src/pacdesigner/commands/cutscene_commands.py` (update `UpdateHotspotActionCommand` to use `SceneIO.find_hotspot_target` and emit `drawing_changed` for embedded targets)
      - `src/pacdesigner/inspector/hotspot/action_suggestions.py` (NEW — `HotspotActionSuggestionProvider`)
    - Tests:
      - `tests/functional/unit/pacdesigner/commands/test_hotspot_commands.py` (add undo/redo tests for `name_key`, `enabled`, `visible_if`, clearing `walk_to`/`name` to `None`, `AddHotspotActionCommand`, `RemoveHotspotActionCommand` on both standalone & embedded targets)
      - `tests/functional/unit/pacdesigner/inspector/hotspot/test_action_suggestions.py` (NEW — mirrored unit tests for verb & payload suggestions)
    - Gate: `poetry run pytest tests/functional/unit/pacdesigner/commands/test_hotspot_commands.py tests/functional/unit/pacdesigner/inspector/hotspot/test_action_suggestions.py` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: Shared `HotspotPropertiesWidget` & Integration into `HotspotInspector` and `EmbeddedHotspotSection`**
    - Source:
      - `src/pacdesigner/inspector/hotspot/hotspot_properties_widget.py` (NEW — shared metadata + actions CRUD + completer widget)
      - `src/pacdesigner/inspector/hotspot_inspector.py` (refactor to embed `HotspotPropertiesWidget`)
      - `src/pacdesigner/inspector/hotspot/embedded_hotspot_section.py` (refactor to embed `HotspotPropertiesWidget` and route all edits through `QUndoStack`)
    - Tests:
      - `tests/functional/unit/pacdesigner/inspector/hotspot/test_hotspot_properties_widget.py` (NEW — mirrored unit tests for metadata, walk_to toggle, add/edit/remove actions, duplicate/empty rejection, completers, in-place refresh, undo/redo)
      - `tests/functional/unit/pacdesigner/inspector/test_hotspot_inspector.py` (update & expand for full metadata + actions)
      - `tests/functional/unit/pacdesigner/inspector/hotspot/test_embedded_hotspot_section.py` (update & expand for full metadata + actions + Undo/Redo)
    - Gate: `poetry run pytest tests/functional/unit/pacdesigner/inspector/test_hotspot_inspector.py tests/functional/unit/pacdesigner/inspector/hotspot/` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: E2E Tests, Use Cases, Spec Sync & User Documentation**
    - Source/Docs:
      - `docs/product/specs/dsn/DSN-INSPECTOR.md` (flip `F-DSN-INSPECTOR-003-C-004..006` to `IMPLEMENTED` / `true`)
      - `docs/product/specs/dsn/DSN-COMMAND-UNDO.md` (flip `F-DSN-COMMAND-UNDO-002-C-003..004` to `IMPLEMENTED` / `true`)
      - `docs/product/usecases/dsn/UC-DSN-003-property-inspector-editing-and-component-lifecycle.md` (document embedded Hotspot actions & metadata scenario)
      - `docs/product/usecases/dsn/UC-DSN-012-inspector-geometry-environment-player-and-parallax.md` (document standalone Hotspot actions & metadata scenario)
      - `docs/product/usecases/dsn/e2e_coverage.yaml` (register hash-verified mappings for `F-DSN-INSPECTOR-003-C-004..006` and `F-DSN-COMMAND-UNDO-002-C-003..004`)
      - `docs/user/designer/property-inspectors.md` (sync user documentation for Hotspot Inspector & Embedded Hotspot Section)
    - Tests:
      - `tests/functional/e2e/pacdesigner/support/inspector_hotspot_driver.py` (NEW — Hotspot actions/metadata E2E driver mixin)
      - `tests/functional/e2e/pacdesigner/support/designer_driver.py` (mix in `InspectorHotspotDriverMixin`)
      - `tests/functional/e2e/pacdesigner/test_e2e_inspector_drawables_and_components.py` (verify embedded Hotspot metadata + actions + Undo/Redo)
      - `tests/functional/e2e/pacdesigner/test_e2e_inspector_geometry_and_scene.py` (verify standalone Hotspot metadata + actions + Undo/Redo)
    - Gate: `poetry run pytest tests/functional/e2e/pacdesigner/test_e2e_inspector_drawables_and_components.py tests/functional/e2e/pacdesigner/test_e2e_inspector_geometry_and_scene.py` + `poetry run python -m tools.ase_compliance e2e-coverage --context dsn` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP4: Compliance, Independent Audit & Full Quality Gate**
    - Verification: `poetry run python run_qa.py` (Full monolithic QA gate) + independent read-only subagent audit against `DSN-INSPECTOR`, `DSN-COMMAND-UNDO`, and `CDE-QT6` guidelines -> final atomic commit

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/commands/hotspot_commands.py` | Source | 237 | +110 | Keep (~347 LOC, green zone) |
  | `src/pacdesigner/commands/__init__.py` | Source | 63 | +4 | Keep (~67 LOC, green zone) |
  | `src/pacdesigner/commands/cutscene_commands.py` | Source | 287 | +10 | Keep (~297 LOC, green zone) |
  | `src/pacdesigner/inspector/hotspot/action_suggestions.py` | Source (NEW) | 0 | +140 | Keep (~140 LOC, green zone) |
  | `src/pacdesigner/inspector/hotspot/hotspot_properties_widget.py` | Source (NEW) | 0 | +320 | Keep (~320 LOC, green zone) |
  | `src/pacdesigner/inspector/hotspot_inspector.py` | Source | 215 | -90 | Keep (~125 LOC, green zone; simplified via composition) |
  | `src/pacdesigner/inspector/hotspot/embedded_hotspot_section.py` | Source | 113 | -45 | Keep (~68 LOC, green zone; simplified via composition) |
  | `tests/functional/unit/pacdesigner/commands/test_hotspot_commands.py` | Test | 171 | +130 | Keep (~301 LOC, green zone) |
  | `tests/functional/unit/pacdesigner/inspector/hotspot/test_action_suggestions.py` | Test (NEW) | 0 | +120 | Keep (~120 LOC, green zone) |
  | `tests/functional/unit/pacdesigner/inspector/hotspot/test_hotspot_properties_widget.py` | Test (NEW) | 0 | +220 | Keep (~220 LOC, green zone) |
  | `tests/functional/unit/pacdesigner/inspector/test_hotspot_inspector.py` | Test | 61 | +60 | Keep (~121 LOC, green zone) |
  | `tests/functional/unit/pacdesigner/inspector/hotspot/test_embedded_hotspot_section.py` | Test | 105 | +70 | Keep (~175 LOC, green zone) |
  | `tests/functional/e2e/pacdesigner/support/inspector_hotspot_driver.py` | Test Support (NEW) | 0 | +95 | Keep (~95 LOC; avoids pushing `inspector_driver.py` over 800 LOC ceiling) |
  | `tests/functional/e2e/pacdesigner/support/designer_driver.py` | Test Support | 45 | +4 | Keep (~49 LOC, green zone) |
  | `tests/functional/e2e/pacdesigner/test_e2e_inspector_drawables_and_components.py` | Test (E2E) | 308 | +45 | Keep (~353 LOC, green zone) |
  | `tests/functional/e2e/pacdesigner/test_e2e_inspector_geometry_and_scene.py` | Test (E2E) | 283 | +45 | Keep (~328 LOC, green zone) |

- **ADR Reference:** None required (reuses established `QUndoCommand`, `QGroupBox` composition, and `ProjectResolver` patterns).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///path/to/guidelines).
*(If deviations were necessary, document them here explicitly with justification)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Hotspot Commands & Suggestions (WP1)**
  - [MODIFY] [hotspot_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/hotspot_commands.py) — Extended `UpdateHotspotPropertyCommand` with `_UNSET` sentinel for `None` clearing, `name_key`, `enabled`, `visible_if`, `old_walk_to`, and `drawing_changed` emission; added `AddHotspotActionCommand` and `RemoveHotspotActionCommand`.
  - [MODIFY] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/__init__.py) — Exported `AddHotspotActionCommand` and `RemoveHotspotActionCommand`.
  - [MODIFY] [cutscene_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/cutscene_commands.py) — Updated `UpdateHotspotActionCommand` to resolve targets via `SceneIO.find_hotspot_target` and emit `drawing_changed` on embedded targets.
  - [NEW] [action_suggestions.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/hotspot/action_suggestions.py) — Added `HotspotActionSuggestionProvider` for unused standard/`use_item_<id>` verbs and `cutscene:`/`change_scene:`/`audio:`/`ink:` payload completions.
- [x] **Component: Shared Hotspot Properties Widget & Inspectors (WP2)**
  - [NEW] [hotspot_properties_widget.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/hotspot/hotspot_properties_widget.py) — Added reusable `HotspotPropertiesWidget` supporting standalone and embedded Hotspot metadata, checkable `walk_to` with two-tier live preview, full Actions CRUD, `QCompleter` payloads, and `QUndoStack` commands.
  - [MODIFY] [hotspot_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/hotspot_inspector.py) — Refactored to compose `HotspotPropertiesWidget` above `CoordinateListWidget`.
  - [MODIFY] [embedded_hotspot_section.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/hotspot/embedded_hotspot_section.py) — Refactored to compose `HotspotPropertiesWidget` and route all edits through `QUndoStack`.
  - [MODIFY] [hotspot_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/hotspot_commands.py) & [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/__init__.py) — Removed superseded `UpdateDrawingEmbeddedHotspotCommand` (now unified onto `UpdateHotspotPropertyCommand`, satisfying `P-DES-ARC-005`).

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests (WP1)**
  - [MODIFY] [test_hotspot_commands.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/commands/test_hotspot_commands.py) — Added metadata/`None`-clearing and standalone/embedded action CRUD undo/redo tests (`F-DSN-COMMAND-UNDO-002-C-003..004`).
  - [NEW] [test_action_suggestions.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/hotspot/test_action_suggestions.py) — Added verb & payload suggestion unit tests (`F-DSN-INSPECTOR-003-C-006`).
- [x] **Unit Tests (WP2)**
  - [NEW] [test_hotspot_properties_widget.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/hotspot/test_hotspot_properties_widget.py) — Added unit tests covering metadata, walk_to toggle, actions CRUD, empty/duplicate rejection, in-place refresh, and embedded targets (`F-DSN-INSPECTOR-003-C-004..005`, `F-DSN-INSPECTOR-004-C-008`).
  - [MODIFY] [test_hotspot_inspector.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/test_hotspot_inspector.py) — Expanded with full metadata and actions CRUD test.
  - [MODIFY] [test_embedded_hotspot_section.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/hotspot/test_embedded_hotspot_section.py) — Expanded with full metadata, actions CRUD, and undo/redo test.
- [x] **E2E Tests, Specs & Docs (WP3)**
  - [NEW] [inspector_hotspot_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/support/inspector_hotspot_driver.py) — Added `InspectorHotspotDriverMixin` driving real Qt controls for standalone & embedded Hotspot metadata/actions.
  - [MODIFY] [designer_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/support/designer_driver.py) — Mixed in `InspectorHotspotDriverMixin`.
  - [MODIFY] [test_e2e_inspector_drawables_and_components.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/test_e2e_inspector_drawables_and_components.py) — Added `UC-DSN-003` embedded Hotspot actions/metadata/autocomplete/YAML/Undo E2E test.
  - [MODIFY] [test_e2e_inspector_geometry_and_scene.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/test_e2e_inspector_geometry_and_scene.py) — Added `UC-DSN-012` standalone Hotspot actions/metadata/autocomplete/Undo E2E test.
  - [MODIFY] [DSN-INSPECTOR.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-INSPECTOR.md), [DSN-COMMAND-UNDO.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-COMMAND-UNDO.md), [UC-DSN-003](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/dsn/UC-DSN-003-property-inspector-editing-and-component-lifecycle.md), [UC-DSN-012](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/dsn/UC-DSN-012-inspector-geometry-environment-player-and-parallax.md), [e2e_coverage.yaml](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/dsn/e2e_coverage.yaml), [property-inspectors.md](file:///c:/ieu/projects/pointAndClick/docs/user/designer/property-inspectors.md) — Synced spec statuses, E2E coverage hashes, use cases, and user guide.

### 3. Execution Log / Notes
- **WP1:** Completed atomic Hotspot property & action undo commands and `HotspotActionSuggestionProvider`. Targeted unit tests (11/11), Ruff format/lint, and Pyright passed cleanly. (`P-DES-ARC-005` on new commands will resolve in WP2 when wired into `HotspotPropertiesWidget`.)
- **WP2:** Implemented `HotspotPropertiesWidget`, refactored `HotspotInspector` and `EmbeddedHotspotSection` to compose it, removed superseded `UpdateDrawingEmbeddedHotspotCommand`, updated docstring audit cache. Targeted unit tests (29/29) and `run_qa.py --preflight` passed with 0 errors.
- **WP3:** Added `InspectorHotspotDriverMixin`, `UC-DSN-003` & `UC-DSN-012` E2E tests (12/12 passed), flipped spec constraint statuses (`DOC-SPC-002`: 0 drift), registered `e2e_coverage.yaml` hashes (`DSN-INSPECTOR` & `DSN-COMMAND-UNDO` 0 uncovered), updated `property-inspectors.md`, and passed `run_qa.py --preflight`.
- **WP4 (Independent Subagent Audit):** Independent read-only `research` subagent (`021d6269-6dec-4e3f-9737-500376e02d23`) audited all changed files against Section I, specs, `CDE-QT6`, and user docs. It identified 1 concrete defect: `UpdateHotspotPropertyCommand.__init__` used `context.get_hotspot(...)` which resolved inherited `drawing.visible_if` instead of raw `None` on embedded hotspots. Fixed `UpdateHotspotPropertyCommand.__init__`, `RemoveHotspotActionCommand.__init__`, and `UpdateHotspotActionCommand.__init__` to resolve raw models via `SceneIO.find_hotspot_target(...)`, added a regression test in `test_hotspot_commands.py`, and updated `test_cutscene_commands.py` to call `HotspotActionSuggestionProvider.build_payload_suggestions(...)`. All other audit checks passed.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** Targeted Hotspot commands, suggestions, inspector, and E2E suites + full suite -> `poetry run python run_qa.py`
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
  SUMMARY (106.50s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.35s)
  [PASS]  Ruff Lint Check (Framework) (0.37s)
  [PASS]  Pyright Type Check (Framework) (49.20s)
  [PASS]  ASE Static Compliance Check (51.44s)
  [PASS]  Pytest Functional (Framework) (63.22s)
  [PASS]  Pytest E2E (Scene Designer) (23.45s)
  [PASS]  Pytest E2E (Framework) (17.01s)
  [PASS]  Pytest Tools (52.41s)
  [PASS]  Pytest Repository Scripts (14.74s)
  [PASS]  Pytest Agent Skills (50.16s)
  [PASS]  Ruff Format Check (Demo Game) (0.31s)
  [PASS]  Ruff Lint Check (Demo Game) (0.30s)
  [PASS]  Pyright Type Check (Demo Game) (6.58s)
  [PASS]  Pytest Functional (Demo Game) (15.75s)
  [PASS]  Pytest Compliance (Demo Game) (13.13s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 4 user turns / 78 agent steps
- **Phases (Tools & Turns):** Prep: 15 tools (2 user turns) | Impl: 139 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 30 calls (before first code edit) | Prep Orient: 15 calls
- **Total Tool Invocations:** 154
- **Top Tools:** `edit_file`: 42 (27.3%), `read_file`: 33 (21.4%), `call_mcp_tool`: 29 (18.8%), `run_command`: 25 (16.2%), `update_focus`: 11 (7.1%)
- **Code Churn:** +2196 / -506 lines (Net: +1690, Total: 2702 across 25 files)
- **Read-to-Write Ratio:** 0.80 | **AST-to-View Ratio:** 0.88 | **Targeted Inspection Ratio:** 0.91

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (30 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 Multiple failed commands detected (4 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (8 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- When refactoring an inspector to compose a shared widget and removing helper methods (e.g. `HotspotInspector._build_action_suggestions`), check `ast_get_callers` across `tests/` (including E2E suites) upfront to catch test callers before running the full QA suite.
- For reversible `QUndoCommand` constructors targeting standalone or embedded Hotspots, resolve the raw mutable model via `SceneIO.find_hotspot_target(...)` instead of `context.get_hotspot(...)` (which converts `EmbeddedHotspotModel` via `to_hotspot_model` and can substitute parent `drawing.visible_if` for `None`).


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-342-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

