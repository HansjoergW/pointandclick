---
id: TASK-346
title: Implement Get Verb, Pickup Action, i18n Taxonomy, and Designer Ergonomics
type: task
status: ready_to_implement
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-346: Implement Get Verb, Declarative Pickup Action, Canonical Type-First i18n Taxonomy (DR-008), Demo Migrations, and Scene Designer Authoring Ergonomics."
tags: [task, feature_implementation]
---

# TASK-346: Implement Get Verb, Pickup Action, i18n Taxonomy, and Designer Ergonomics

## metadata
- **Status:** READY_TO_IMPLEMENT
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Specification:
    - [FW-ENGINE-BOOTSTRAP.md](../../../product/specs/fw/FW-ENGINE-BOOTSTRAP.md) (`F-FW-ENGINE-BOOTSTRAP-001-C-007`)
    - [FW-INTERACTION-INVENTORY.md](../../../product/specs/fw/FW-INTERACTION-INVENTORY.md) (`F-FW-INTERACTION-INVENTORY-003-C-004`, `F-FW-INTERACTION-INVENTORY-008-C-006`)
    - [FW-UI-HUD.md](../../../product/specs/fw/FW-UI-HUD.md) (`F-FW-UI-HUD-008-C-005`)
    - [FW-I18N.md](../../../product/specs/fw/FW-I18N.md) (`F-FW-I18N-001-C-005`)
    - [FW-TESTING.md](../../../product/specs/fw/FW-TESTING.md) (`F-FW-TESTING-002-C-010`, `F-FW-TESTING-004-C-005`)
    - [DSN-INSPECTOR.md](../../../product/specs/dsn/DSN-INSPECTOR.md) (`F-DSN-INSPECTOR-003-C-007`, `F-DSN-INSPECTOR-003-C-008`, `F-DSN-INSPECTOR-008-C-001..003`)
  - Spec Session: [SPEC-SESSION-026-pickup-verb-i18n-taxonomy-and-designer-ergonomics.md](../../specs/archive/SPEC-SESSION-026-pickup-verb-i18n-taxonomy-and-designer-ergonomics.md)
  - Domain Rules: [domain_rules.md](../../../domain/domain_rules.md) (`DR-002`, `DR-003`, `DR-006`, `DR-008`)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (`CDE-PYT-018`, `CDE-PYT-021`, `CDE-TST-001`, `CDE-TST-002`, `CDE-TST-011`, `DOC-SPC-002`, `DOC-SPC-006`, `P-CDE-PYT-007`, `P-CDE-QT6-001`, `P-CDE-QT6-013`, `P-CDE-QT6-014`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `a399335f-f262-4cdc-810f-874c9047a616`
  - **Implementation Conversation ID:** `None`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-346-thoughts.md](../../../scratch/TASK-346-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-346-preparation-logs.zip](./TASK-346-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-346-logs.zip](./TASK-346-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-346-retro-logs.zip](./TASK-346-retro-logs.zip) (Optional)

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
Deliver the complete `SPEC-SESSION-026` feature set end-to-end across `pacframework`, `pacdesigner`, `demo_game/`, sibling repository `../pac-demo-project/`, and project documentation:
1. Introduce the first-class `get` interaction verb (`CursorState.GET`, `CursorConfig.get`, `Get` LMB verb hint) and the built-in declarative `pickup:item.<id>[:<i18n_key>]` action prefix (with `DR-003` idempotency, `DR-006` Ink variable sync, optional `AudioConfig.item_pickup_sound`, and `CDE-PCK-001` content validation).
2. Enforce the canonical type-first i18n key taxonomy (`DR-008`: `hotspot.<scene_id>.*`, `dialogue.<scene_id>.*`, `scene.<scene_id>.*`, `item.<id>.*`, `ui.<section>.*`) via `ADV-I18N-002` on Scene Bundles, migrating `demo_game/` and auditing/migrating `../pac-demo-project/`.
3. Elevate `pacdesigner` authoring ergonomics via a cached `ProjectSymbolIndex`, a dynamic Structured Action Editor (type-switched target pickers for `Change Scene` [Scene + Entrance], `Pickup Item`, `Ink Knot`, `Cutscene`, `Audio`, `Custom / Text` + `+ Add Scene Exit` preset), a reusable `ConditionLineEdit` (`visible_if` / `enabled_if` with `!` toggle + autocomplete), pattern-based `name_key` `⚡` auto-fill, and non-blocking inline `⚠️` validation badges.

### 2. Functional & Technical Acceptance Criteria
- [ ] **AC-1 (`get` Verb & `CursorState.GET`):** `get` is a first-class standard Hotspot verb following `DR-002` walk-to-interact semantics; LMB primary resolution order is `talk` → `get` → `use` → `walk` → `look` in `two_button` mode (`talk` → `get` → `use` → `look` → `walk` in `single_click` mode); hovering a Hotspot whose primary verb is `get` (non-`change_scene:`) resolves `CursorState.GET`, renders `CursorConfig.get` or a built-in grab vector icon, and displays the `Get` LMB verb hint. (`F-FW-ENGINE-BOOTSTRAP-001-C-007`, `F-FW-INTERACTION-INVENTORY-008-C-006`, `F-FW-UI-HUD-008-C-005`)
- [ ] **AC-2 (Declarative `pickup:item.<id>[:<i18n_key>]` Handler):** `HotspotActionRegistry` registers a built-in `pickup:` handler that adds `item.<id>` via `InventoryManager.add_item`; only when newly added (`DR-003` idempotency) does it set `has_item_<id> = true` in the loaded Ink story (`DR-006`), play `AudioConfig.item_pickup_sound` if configured, and publish `TriggerDialogRequestedEvent` with `LocalizationManager.t(key=...)` when `:<i18n_key>` is provided. (`F-FW-ENGINE-BOOTSTRAP-001-C-007`, `F-FW-INTERACTION-INVENTORY-003-C-004`)
- [ ] **AC-3 (Content Validators — `CDE-PCK-001` & `ADV-I18N-002`):** `validate_pickup_actions` (`CDE-PCK-001`, registered in `pytest_plugin.py`) validates canonical `pickup:item.<id>[:<i18n_key>]` syntax, `items.yaml` membership, compiled Ink `has_item_<id>` presence (`DR-006`), and `collect_referenced_i18n_keys` inclusion (`I18N-REF-001`). `check_i18n_key_namespace_alignment` (`ADV-I18N-002`) validates Scene Bundle `i18n/<lang>.yaml` files against `DR-008` prefixes (`hotspot.<scene_id>.`, `dialogue.<scene_id>.`, `scene.<scene_id>.`) alongside shared `dialogues/` and `scenes/` catalogs. (`F-FW-I18N-001-C-005`, `F-FW-TESTING-002-C-010`, `F-FW-TESTING-004-C-005`)
- [ ] **AC-4 (`ProjectSymbolIndex` in `pacdesigner.state`):** `ProjectSymbolIndex` caches Scene Bundles with their `entrances` keys, Inventory Items (`item.<id>`), Ink Knots, Ink `VAR` declarations + `has_item_<id>`, Audio relative paths, and scene-local/shared i18n keys, invalidating automatically on scene save and `DiskChangeWatcher` notifications. (`F-DSN-INSPECTOR-008-C-001`)
- [ ] **AC-5 (Structured Action Editor in `HotspotPropertiesWidget`):** Each action row dynamically switches controls by Action Type (`Change Scene`: Target Scene + Target Entrance dropdowns; `Pickup Item`: Item dropdown + optional `:i18n_key` with i18n completer; `Ink Knot`: filterable knot dropdown; `Cutscene`: scene cutscene dropdown; `Audio`: filterable audio dropdown/picker; `Custom / Text`: text/i18n field with i18n completer + `⚡` auto-fill `hotspot.<scene_id>.<hotspot_id>.<verb>`), defaults new rows by verb (`get` → `Pickup Item`, `talk` → `Ink Knot`, `look` → `Custom / Text`), preserves unknown/in-progress targets non-destructively, commits via atomic `QUndoCommand`s, and exposes a 1-click `+ Add Scene Exit` preset (`walk` + `Change Scene`). (`F-DSN-INSPECTOR-003-C-007`)
- [ ] **AC-6 (`name_key` Auto-Fill & Shared `ConditionLineEdit`):** `HotspotPropertiesWidget` exposes a 1-click `⚡` auto-fill button next to `name_key` generating `hotspot.<scene_id>.<hotspot_id>.name` (`DR-008`) with an i18n `QCompleter`. Reusable `ConditionLineEdit` (`!` negate toggle + `MatchContains` `QCompleter` fed by `ProjectSymbolIndex`, trimming empty input to `None`) is mounted for `visible_if` / `enabled_if` across `HotspotPropertiesWidget`, `DrawingInspector` / `DrawingVisualSection`, `WalkboxInspector`, and cutscene condition fields. (`F-DSN-INSPECTOR-003-C-008`, `F-DSN-INSPECTOR-008-C-002`)
- [ ] **AC-7 (Non-Blocking Inline Validation Badges):** Inspector fields referencing project symbols display non-blocking `⚠️` badges with descriptive tooltips when the referenced target is missing from `ProjectSymbolIndex` (`change_scene:` scene/entrance, `pickup:` item/i18n key, `ink:` knot, `visible_if`/`enabled_if` Ink `VAR`, `name_key` i18n key) without blocking editing or saving. (`F-DSN-INSPECTOR-008-C-003`)
- [ ] **AC-8 (`demo_game/` & `../pac-demo-project/` Migration & Audit):** All `demo_game/` Scene Bundle `i18n/*.yaml`, `scene.yaml`, and `story.ink` keys are migrated to `DR-008` (with `room_street` demonstrating `get: pickup:item.gem_ring:...`), passing all `demo_game` pytest & `PACCompliance` checks with 0 `ADV-I18N-002` advisories. Sibling repository `../pac-demo-project/` (all 7 Scene Bundles + shared assets/config/tests) is audited and migrated where applicable, with its test/compliance suite verified clean.
- [ ] **AC-9 (E2E Tests, Use Cases & `e2e_coverage.yaml`):** New E2E suites verify all `FW-*` and `DSN-INSPECTOR` constraints end-to-end (`test_e2e_fw_pickup_and_get_verb.py`, `test_e2e_structured_action_editor_and_ergonomics.py`), Use Case docs and `e2e_coverage.yaml` (`fw` and `dsn`) are updated with verified hashes, and all 12 spec constraints + `F-DSN-INSPECTOR-008` are updated to `IMPLEMENTED` / `tested: true` with synchronized hashes.
- [ ] **AC-10 (Architecture & User Documentation Sync):** Architecture docs (`interactions_and_hotspots.md`, `ui_and_inventory.md`, `module_map.md`) and user guides (`docs/user/framework/`, `docs/user/designer/`, `docs/user/gamedev/`) are synchronized with `get`, `pickup:`, `DR-008`, `CDE-PCK-001`, `ADV-I18N-002`, and the new `pacdesigner` inspector ergonomics.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `F-FW-ENGINE-BOOTSTRAP-001-C-007` | Constraint | `CursorConfig.get` custom asset + `AudioConfig.item_pickup_sound` | [ ] | [ ] | [ ] |
| `F-FW-INTERACTION-INVENTORY-003-C-004` | Constraint | Built-in `pickup:item.<id>[:<i18n_key>]` handler (`DR-003`, `DR-006`, SFX, optional dialog) | [ ] | [ ] | [ ] |
| `F-FW-INTERACTION-INVENTORY-008-C-006` | Constraint | First-class `get` verb (`DR-002` walk-to, LMB priority `talk > get > use > walk > look`) | [ ] | [ ] | [ ] |
| `F-FW-UI-HUD-008-C-005` | Constraint | `CursorState.GET` grab icon & `Get` LMB verb hint | [ ] | [ ] | [ ] |
| `F-FW-I18N-001-C-005` | Constraint | Canonical `DR-008` type-first dot-separated i18n taxonomy | [ ] | [ ] | [ ] |
| `F-FW-TESTING-002-C-010` | Constraint | `validate_pickup_actions` (`CDE-PCK-001`) + `collect_referenced_i18n_keys` | [ ] | [ ] | [ ] |
| `F-FW-TESTING-004-C-005` | Constraint | `ADV-I18N-002` Scene Bundle `i18n/<lang>.yaml` `DR-008` prefix check | [ ] | [ ] | [ ] |
| `F-DSN-INSPECTOR-003-C-007` | Constraint | Structured Action Editor (`get`, dynamic target pickers, smart defaults, `+ Add Scene Exit`) | [ ] | [ ] | [ ] |
| `F-DSN-INSPECTOR-003-C-008` | Constraint | `name_key` `⚡` auto-fill (`hotspot.<scene_id>.<id>.name`) + i18n `QCompleter` | [ ] | [ ] | [ ] |
| `F-DSN-INSPECTOR-008` | Feature | Project Symbol Index, Condition Autocomplete & Inline Reference Validation | [ ] | [ ] | [ ] |
| `F-DSN-INSPECTOR-008-C-001` | Constraint | Cached `ProjectSymbolIndex` in `pacdesigner.state` with save/watcher invalidation | [ ] | [ ] | [ ] |
| `F-DSN-INSPECTOR-008-C-002` | Constraint | Reusable `ConditionLineEdit` (`!` toggle + `QCompleter`) across all condition fields | [ ] | [ ] | [ ] |
| `F-DSN-INSPECTOR-008-C-003` | Constraint | Non-blocking inline `⚠️` validation badges with tooltips across inspector fields | [ ] | [ ] | [ ] |

- **Data Model Changes:**
  - `CursorConfig` (`src/pacframework/core/engine/game_config.py`): add `get: CursorAssetConfig | None = None`.
  - `AudioConfig` (`src/pacframework/core/engine/game_config.py`): add `item_pickup_sound: str | None = None`.
  - `CursorState` (`src/pacframework/presentation/ui/cursor_ui.py` / `protocols.py`): add `GET = "get"`.
  - `ProjectSymbols` frozen dataclass (`src/pacdesigner/state/project_symbol_index.py`): holds `scene_entrances: dict[str, tuple[str, ...]]`, `item_ids: tuple[str, ...]`, `ink_knots: tuple[str, ...]`, `ink_vars: tuple[str, ...]`, `audio_paths: tuple[str, ...]`, `i18n_keys: tuple[str, ...]`.
- **Interface & API Changes:**
  - `HotspotActionContext` (`src/pacframework/core/registries/hotspot_action.py`): extend protocol with `@property def inventory(self) -> InventoryManager`, `@property def ink_runner(self) -> InkRunner`, and `@property def loc(self) -> LocalizationManager | None` (already satisfied by `GameContext` in `src/pacframework/core/context.py`; update mock contexts in `test_hotspot_action.py` accordingly).
  - `HotspotActionRegistry` (`src/pacframework/core/registries/hotspot_action.py`): register built-in `"pickup:"` prefix handler (`_handle_pickup_action`). Parse `pickup:item.<id>` or `pickup:item.<id>:<i18n_key>` cleanly (splitting only on the first `:` after `pickup:`).
  - `parse_pickup_payload(*, payload: str) -> tuple[str, str | None]` helper (shared between `hotspot_action.py` and `validators_pickup.py` so runtime and validator share one SSOT parser!).
  - `validate_pickup_actions(*, scenes_dir: Path, items_file: Path | None, ink_story_file: Path | None)` in `src/pacframework/testing/validators_pickup.py`, exported from `pacframework.testing` and registered in `pytest_plugin.py`.
  - `DocumentContext.symbol_index` property (`src/pacdesigner/state/document_context.py`) returning a `ProjectSymbolIndex` instance, calling `invalidate()` on scene load/save and `DiskChangeWatcher` events.
  - `StructuredActionRow(QWidget)` (`src/pacdesigner/inspector/hotspot/structured_action_row.py`) with explicit `parse_action_payload(*, payload: str)` and `format_action_payload(...)` pure helpers, `action_committed = Signal(str, str)` (verb, payload), `remove_requested = Signal(str)`.
  - `ConditionLineEdit(QWidget)` (`src/pacdesigner/inspector/widgets/condition_line_edit.py`) with `condition_committed = Signal(object)` (`str | None`), `set_condition(*, value: str | None)`, `set_available_vars(*, vars_list: Sequence[str])`.
- **Design Decisions & Patterns:**
  - **Proactive Decomposition (`CDE-PYT-018` / `CDE-PYT-021`):** Keep `hotspot_properties_widget.py` (418 LOC), `document_context.py` (497 LOC), `drawing_visual_section.py` (482 LOC), and `inspector_driver.py` (704 LOC) strictly below ceilings by isolating `StructuredActionRow`, `ConditionLineEdit`, `ProjectSymbolIndex`, `validators_pickup.py`, and `structured_action_driver_mixin.py` as cohesive new modules.
  - **PySide6 Signal Lifecycle & Two-Tier Rules (`P-CDE-QT6-001`, `P-CDE-QT6-013`, `P-CDE-QT6-014`):** All widget refresh methods guard programmatic updates with `QSignalBlocker` / `_is_refreshing` flags and `shiboken6.isValid(self)`; all commits dispatch atomic `QUndoCommand`s.
  - **PySide6 C++ Binding Whitelist (`P-CDE-PYT-007`, `LL-IMP-014`):** Verify any newly used Qt C++ methods (e.g. `QStackedWidget.setCurrentIndex`, `QCompleter.setFilterMode`, `QCompleter.setCaseSensitivity`) against `[tool.compliance.keyword_only_calls]` `pyside6_qt` in `pyproject.toml` during WP3/WP4.
  - **Pure Validation Helpers:** Validation badge computation (`validate_action_payload`, `validate_condition_var`, `validate_i18n_key`) implemented as pure functions taking `ProjectSymbols`, enabling fast, deterministic unit tests without Qt event-loop flakiness.
- **Declarative Overrides & Behavior Suppression:**
  - `AudioConfig.item_pickup_sound` defaults to `None` (no sound unless configured). Optional `:<i18n_key>` dialog feedback is purely declarative in `scene.yaml`. No runtime monkey-patching or event mutation.
- **Target Files & Work Packages:**
  - [ ] **WP1: Framework Core & Presentation (`get` Verb, `CursorState.GET`, `pickup:` Action)**
    - Source:
      - `src/pacframework/core/engine/game_config.py` (`CursorConfig.get`, `AudioConfig.item_pickup_sound`)
      - `src/pacframework/core/registries/hotspot_action.py` (`parse_pickup_payload`, built-in `pickup:` handler)
      - `src/pacframework/presentation/interactions/scene_interaction_handler.py` (`get` in LMB primary priority)
      - `src/pacframework/presentation/coordinators/interaction_coordinator.py` (`get` in verb priority + `pickup:` context wiring)
      - `src/pacframework/presentation/ui/cursor_ui.py` & `protocols.py` (`CursorState.GET`, grab vector icon, `Get` LMB verb hint)
      - `src/pacframework/presentation/views/gameplay_view.py` (hover cursor resolution for `get`)
    - Tests:
      - `tests/functional/unit/pacframework/core/engine/test_game_config.py`
      - `tests/functional/unit/pacframework/core/registries/test_hotspot_action.py`
      - `tests/functional/unit/pacframework/presentation/interactions/test_scene_interaction_handler.py`
      - `tests/functional/unit/pacframework/presentation/coordinators/test_interaction_coordinator.py`
      - `tests/functional/unit/pacframework/presentation/ui/test_cursor_ui.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [ ] **WP2: Framework Content Validators (`CDE-PCK-001` & `ADV-I18N-002` `DR-008`)**
    - Source:
      - `src/pacframework/testing/validators_pickup.py` (**NEW** — `validate_pickup_actions`)
      - `src/pacframework/testing/validators_i18n.py` (include `pickup:item.<id>:<i18n_key>` in `collect_referenced_i18n_keys`)
      - `src/pacframework/testing/validators_advisories.py` (extend `check_i18n_key_namespace_alignment` for Scene Bundle `i18n/<lang>.yaml` `DR-008` prefixes)
      - `src/pacframework/testing/pytest_plugin.py` & `src/pacframework/testing/__init__.py` (register `CDE-PCK-001`)
    - Tests:
      - `tests/functional/unit/pacframework/testing/test_validators_pickup.py` (**NEW**)
      - `tests/functional/unit/pacframework/testing/test_validators_i18n.py`
      - `tests/functional/unit/pacframework/testing/test_validators_advisories.py`
      - `tests/functional/unit/pacframework/testing/test_pytest_plugin.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [ ] **WP3: `pacdesigner` `ProjectSymbolIndex`, `ConditionLineEdit` & Reference Validators**
    - Source:
      - `src/pacdesigner/state/project_symbol_index.py` (**NEW** — `ProjectSymbolIndex`, `ProjectSymbols`, pure reference validation helpers)
      - `src/pacdesigner/state/document_context.py` (expose cached `symbol_index`, invalidate on save/load/disk change)
      - `src/pacdesigner/inspector/widgets/condition_line_edit.py` (**NEW** — `ConditionLineEdit` with `!` toggle, `MatchContains` `QCompleter`, inline `⚠️` badge)
      - `src/pacdesigner/inspector/walkbox_inspector.py`, `src/pacdesigner/inspector/drawing_visual_section.py` / `drawing_inspector.py`, `src/pacdesigner/cutscene/` (mount `ConditionLineEdit` for `visible_if` / `enabled_if`)
      - `pyproject.toml` (whitelist any new PySide6 C++ methods under `pyside6_qt` if needed)
    - Tests:
      - `tests/functional/unit/pacdesigner/state/test_project_symbol_index.py` (**NEW**)
      - `tests/functional/unit/pacdesigner/inspector/widgets/test_condition_line_edit.py` (**NEW**)
      - `tests/functional/unit/pacdesigner/inspector/test_walkbox_inspector.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [ ] **WP4: `pacdesigner` Structured Action Editor, `name_key` `⚡` Auto-Fill & Inline Badges**
    - Source:
      - `src/pacdesigner/inspector/hotspot/structured_action_row.py` (**NEW** — `StructuredActionRow` with `QStackedWidget` per Action Type, smart verb defaults, `Change Scene` Scene+Entrance dropdowns, `Pickup Item` Item+Key, `Ink Knot`, `Cutscene`, `Audio`, `Custom / Text` + `⚡` auto-fill, non-destructive preservation, inline `⚠️` badge)
      - `src/pacdesigner/inspector/hotspot/action_suggestions.py` (add `get` to `STANDARD_VERBS`, delegate discovery to `ProjectSymbolIndex`)
      - `src/pacdesigner/inspector/hotspot/hotspot_properties_widget.py` (mount `StructuredActionRow`, `+ Add Scene Exit` preset, `name_key` `⚡` auto-fill + i18n `QCompleter` + inline `⚠️` badge, `ConditionLineEdit` for `visible_if`)
    - Tests:
      - `tests/functional/unit/pacdesigner/inspector/hotspot/test_structured_action_row.py` (**NEW**)
      - `tests/functional/unit/pacdesigner/inspector/hotspot/test_action_suggestions.py`
      - `tests/functional/unit/pacdesigner/inspector/hotspot/test_hotspot_properties_widget.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [ ] **WP5: Content Migration & Audit (`demo_game/` & `../pac-demo-project/`)**
    - Targets:
      - `demo_game/assets/scenes/noir/*/i18n/*.yaml`, `scene.yaml`, `story.ink` — migrate all scene-scoped i18n keys to `DR-008` (`hotspot.<scene_id>.*`, `dialogue.<scene_id>.*`, `scene.<scene_id>.*`); showcase `get: pickup:item.gem_ring:dialogue.room_street.pickup_ring.success` in `room_street/scene.yaml`; verify `demo_game` tests & `PACCompliance` pass with 0 `ADV-I18N-002` advisories.
      - `../pac-demo-project/` — audit all 7 Scene Bundles (`inca_jungle/*`, `space_station/*`, `wild_west/*`), `assets/shared/`, `game_config.yaml`, and tests; migrate any i18n keys / pickup hotspots to `DR-008` / `get` + `pickup:` where applicable and verify `../pac-demo-project` tests pass cleanly.
    - Gate: `poetry run pytest demo_game/tests/` + `../pac-demo-project` pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [ ] **WP6: E2E Tests, Use Cases, `e2e_coverage.yaml`, Specs & Full Documentation Sync**
    - E2E Tests & Use Cases:
      - `tests/functional/e2e/pacframework/test_e2e_fw_pickup_and_get_verb.py` (**NEW** — covers `F-FW-ENGINE-BOOTSTRAP-001-C-007`, `F-FW-INTERACTION-INVENTORY-003-C-004`, `F-FW-INTERACTION-INVENTORY-008-C-006`, `F-FW-UI-HUD-008-C-005`, `F-FW-I18N-001-C-005`, `F-FW-TESTING-002-C-010`, `F-FW-TESTING-004-C-005`)
      - `tests/functional/e2e/pacdesigner/support/structured_action_driver_mixin.py` (**NEW** — keeps `inspector_driver.py` <800 LOC)
      - `tests/functional/e2e/pacdesigner/test_e2e_structured_action_editor_and_ergonomics.py` (**NEW** — covers `F-DSN-INSPECTOR-003-C-007`, `F-DSN-INSPECTOR-003-C-008`, `F-DSN-INSPECTOR-008-C-001..003`)
      - Update Use Case docs (`docs/product/usecases/fw/`, `docs/product/usecases/dsn/`) and register hash-verified entries in `docs/product/usecases/fw/e2e_coverage.yaml` & `docs/product/usecases/dsn/e2e_coverage.yaml`.
    - Specs & Architecture/User Docs Sync:
      - Mark all 12 constraints + `F-DSN-INSPECTOR-008` in the 6 target specs as `IMPLEMENTED` / `tested: true` and run `ase-compliance sync-spec-hashes`.
      - Architecture docs: `docs/product/architecture/subsystems/interactions_and_hotspots.md`, `docs/product/architecture/subsystems/ui_and_inventory.md`, regenerate `module_map.md` / indices via `poetry run python -m tools.indexing`.
      - User docs: `docs/user/framework/content-author/hotspots-and-inventory.md`, `docs/user/framework/content-author/audio-and-localization.md`, `docs/user/framework/qa-engineer/content-validation-and-testing.md`, `docs/user/designer/property-inspectors.md`, `docs/user/gamedev/story-and-puzzles.md`, `docs/user/gamedev/narrative-assembly-and-qa.md`.
    - Gate: Targeted E2E pytest + `poetry run python -m tools.ase_compliance e2e-coverage --context fw --only-uncovered` + `--context dsn --only-uncovered` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [ ] **WP7: Compliance, Independent Audit & Full Quality Gate**
    - Verification: `poetry run python run_qa.py` (Full monolithic QA gate) + independent read-only subagent audit against `SPEC-SESSION-026` / `DR-008` / active guidelines -> final atomic commit.

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacframework/core/engine/game_config.py` | Source | 381 | +15 | Keep (~396 LOC, green) |
  | `src/pacframework/core/registries/hotspot_action.py` | Source | 215 | +55 | Keep (~270 LOC, green) |
  | `src/pacframework/presentation/coordinators/interaction_coordinator.py` | Source | 211 | +20 | Keep (~231 LOC, green) |
  | `src/pacframework/presentation/interactions/scene_interaction_handler.py` | Source | 157 | +10 | Keep (~167 LOC, green) |
  | `src/pacframework/presentation/ui/cursor_ui.py` | Source | 360 | +35 | Keep (~395 LOC, green) |
  | `src/pacframework/presentation/views/gameplay_view.py` | Source | 418 | +10 | Keep (~428 LOC, green) |
  | `src/pacframework/testing/validators_pickup.py` | Source | 0 (NEW) | +120 | New cohesive module (green) |
  | `src/pacframework/testing/validators_i18n.py` | Source | 388 | +20 | Keep (~408 LOC, green) |
  | `src/pacframework/testing/validators_advisories.py` | Source | 289 | +45 | Keep (~334 LOC, green) |
  | `src/pacframework/testing/pytest_plugin.py` | Source | 475 | +15 | Keep (~490 LOC, green) |
  | `src/pacdesigner/state/project_symbol_index.py` | Source | 0 (NEW) | +220 | New cohesive module (green) |
  | `src/pacdesigner/state/document_context.py` | Source | 497 | +20 | Keep (~517 LOC, minimal wiring only; logic in `project_symbol_index.py`) |
  | `src/pacdesigner/inspector/widgets/condition_line_edit.py` | Source | 0 (NEW) | +120 | New cohesive widget (green) |
  | `src/pacdesigner/inspector/hotspot/structured_action_row.py` | Source | 0 (NEW) | +240 | New cohesive widget (proactively split from `hotspot_properties_widget.py`) |
  | `src/pacdesigner/inspector/hotspot/hotspot_properties_widget.py` | Source | 418 | +45 | Keep (~463 LOC, green via `StructuredActionRow` + `ConditionLineEdit` extraction) |
  | `src/pacdesigner/inspector/hotspot/action_suggestions.py` | Source | 128 | -40 | Slimmed (~88 LOC, delegates to `ProjectSymbolIndex`) |
  | `src/pacdesigner/inspector/walkbox_inspector.py` | Source | 157 | +15 | Keep (~172 LOC, green) |
  | `src/pacdesigner/inspector/drawing_visual_section.py` | Source | 482 | +10 | Keep (~492 LOC, green) |
  | `src/pacdesigner/inspector/drawing_inspector.py` | Source | 428 | +10 | Keep (~438 LOC, green) |
  | `tests/functional/unit/pacframework/core/engine/test_game_config.py` | Test | 384 | +25 | Keep (~409 LOC, green) |
  | `tests/functional/unit/pacframework/core/registries/test_hotspot_action.py` | Test | 163 | +70 | Keep (~233 LOC, green) |
  | `tests/functional/unit/pacframework/presentation/interactions/test_scene_interaction_handler.py` | Test | 195 | +35 | Keep (~230 LOC, green) |
  | `tests/functional/unit/pacframework/presentation/coordinators/test_interaction_coordinator.py` | Test | 213 | +40 | Keep (~253 LOC, green) |
  | `tests/functional/unit/pacframework/presentation/ui/test_cursor_ui.py` | Test | 125 | +35 | Keep (~160 LOC, green) |
  | `tests/functional/unit/pacframework/testing/test_validators_pickup.py` | Test | 0 (NEW) | +140 | New mirrored unit test (green) |
  | `tests/functional/unit/pacframework/testing/test_validators_i18n.py` | Test | 178 | +25 | Keep (~203 LOC, green) |
  | `tests/functional/unit/pacframework/testing/test_validators_advisories.py` | Test | 187 | +50 | Keep (~237 LOC, green) |
  | `tests/functional/unit/pacframework/testing/test_pytest_plugin.py` | Test | 467 | +25 | Keep (~492 LOC, green) |
  | `tests/functional/unit/pacdesigner/state/test_project_symbol_index.py` | Test | 0 (NEW) | +180 | New mirrored unit test (green) |
  | `tests/functional/unit/pacdesigner/inspector/widgets/test_condition_line_edit.py` | Test | 0 (NEW) | +120 | New mirrored unit test (green) |
  | `tests/functional/unit/pacdesigner/inspector/hotspot/test_structured_action_row.py` | Test | 0 (NEW) | +200 | New mirrored unit test (green) |
  | `tests/functional/unit/pacdesigner/inspector/hotspot/test_action_suggestions.py` | Test | 79 | +20 | Keep (~99 LOC, green) |
  | `tests/functional/unit/pacdesigner/inspector/hotspot/test_hotspot_properties_widget.py` | Test | 150 | +70 | Keep (~220 LOC, green) |
  | `tests/functional/unit/pacdesigner/inspector/test_walkbox_inspector.py` | Test | 95 | +25 | Keep (~120 LOC, green) |
  | `tests/functional/e2e/pacdesigner/support/inspector_driver.py` | Test | 704 | +0 | Untouched; new E2E helpers go in `structured_action_driver_mixin.py` |
  | `tests/functional/e2e/pacdesigner/support/structured_action_driver_mixin.py` | Test | 0 (NEW) | +120 | New E2E mixin (green) |
  | `tests/functional/e2e/pacframework/test_e2e_fw_pickup_and_get_verb.py` | Test | 0 (NEW) | +180 | New E2E scenario file (green) |
  | `tests/functional/e2e/pacdesigner/test_e2e_structured_action_editor_and_ergonomics.py` | Test | 0 (NEW) | +220 | New E2E scenario file (green) |
- **ADR Reference:** N/A (all decisions captured in `SPEC-SESSION-026` and `DR-008`).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](../../guidelines/).
*(If deviations were necessary, document them here explicitly with justification)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Framework Core & Presentation (`WP1`)**
  - [MODIFY] `src/pacframework/core/engine/game_config.py`
  - [MODIFY] `src/pacframework/core/registries/hotspot_action.py`
  - [MODIFY] `src/pacframework/presentation/interactions/scene_interaction_handler.py`
  - [MODIFY] `src/pacframework/presentation/coordinators/interaction_coordinator.py`
  - [MODIFY] `src/pacframework/presentation/ui/cursor_ui.py`
  - [MODIFY] `src/pacframework/presentation/views/gameplay_view.py`
- [ ] **Component: Content Validators (`WP2`)**
  - [NEW] `src/pacframework/testing/validators_pickup.py`
  - [MODIFY] `src/pacframework/testing/validators_i18n.py`
  - [MODIFY] `src/pacframework/testing/validators_advisories.py`
  - [MODIFY] `src/pacframework/testing/pytest_plugin.py`
- [ ] **Component: `pacdesigner` Authoring Ergonomics (`WP3`–`WP4`)**
  - [NEW] `src/pacdesigner/state/project_symbol_index.py`
  - [MODIFY] `src/pacdesigner/state/document_context.py`
  - [NEW] `src/pacdesigner/inspector/widgets/condition_line_edit.py`
  - [NEW] `src/pacdesigner/inspector/hotspot/structured_action_row.py`
  - [MODIFY] `src/pacdesigner/inspector/hotspot/hotspot_properties_widget.py`
  - [MODIFY] `src/pacdesigner/inspector/hotspot/action_suggestions.py`
  - [MODIFY] `src/pacdesigner/inspector/walkbox_inspector.py`
  - [MODIFY] `src/pacdesigner/inspector/drawing_visual_section.py`
  - [MODIFY] `src/pacdesigner/inspector/drawing_inspector.py`
- [ ] **Component: Content Migrations & Documentation (`WP5`–`WP6`)**
  - [MODIFY] `demo_game/assets/scenes/noir/**/{i18n/*.yaml,scene.yaml,story.ink}`
  - [AUDIT/MODIFY] `../pac-demo-project/assets/**`
  - [MODIFY] `docs/product/specs/**`, `docs/product/architecture/**`, `docs/user/**`

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [NEW] `tests/functional/unit/pacframework/testing/test_validators_pickup.py`
  - [NEW] `tests/functional/unit/pacdesigner/state/test_project_symbol_index.py`
  - [NEW] `tests/functional/unit/pacdesigner/inspector/widgets/test_condition_line_edit.py`
  - [NEW] `tests/functional/unit/pacdesigner/inspector/hotspot/test_structured_action_row.py`
  - [MODIFY] Mirrored unit tests for `game_config`, `hotspot_action`, `scene_interaction_handler`, `interaction_coordinator`, `cursor_ui`, `validators_i18n`, `validators_advisories`, `pytest_plugin`, `hotspot_properties_widget`, `action_suggestions`, `walkbox_inspector`
- [ ] **E2E & Integration Tests**
  - [NEW] `tests/functional/e2e/pacframework/test_e2e_fw_pickup_and_get_verb.py`
  - [NEW] `tests/functional/e2e/pacdesigner/support/structured_action_driver_mixin.py`
  - [NEW] `tests/functional/e2e/pacdesigner/test_e2e_structured_action_editor_and_ergonomics.py`

### 3. Execution Log / Notes
*(To be populated during implementation)*

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [ ] **Unit & E2E Tests:** Targeted suites -> `poetry run pytest tests/`
- [ ] **Demo & Sibling Project Verification:** `poetry run pytest demo_game/tests/` and `../pac-demo-project` test/compliance suite
- [ ] **Static Code Analysis (Linting/Formatting/Types/Compliance):** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets the framework's threshold requirements (90%+).
- [ ] Independent read-only subagent audit completed against target spec/invariants/guidelines.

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
- **Turns & Steps:** [Turns / Tool Calls]
- **Tool Distribution:** [Tool Percentages]
- **Code Churn:** [Lines added/deleted/net]

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:** [Files inspected >= 4 times]
- **Inspection Loops:** [Repeated identical view ranges or redundant AST queries]

### 3. Detected Recurrences & Lessons Evaluated
- [Known operational friction patterns cross-referenced against docs/engineering/lessons_learned.md]

### 4. Actionable Lessons Learned for Repository
- None

---

## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-346-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
