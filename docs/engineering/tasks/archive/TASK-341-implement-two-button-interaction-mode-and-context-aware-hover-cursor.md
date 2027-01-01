---
id: TASK-341
title: Implement Two-Button Interaction Mode and Context-Aware Hover Cursor
type: task
status: validating
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-341: Implement Two-Button Interaction Mode and Context-Aware Hover Cursor."
tags: [task, feature_implementation]
---

# TASK-341: Implement Two-Button Interaction Mode and Context-Aware Hover Cursor

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Specification: [FW-ENGINE-BOOTSTRAP.md](../../../product/specs/fw/FW-ENGINE-BOOTSTRAP.md), [FW-INTERACTION-INVENTORY.md](../../../product/specs/fw/FW-INTERACTION-INVENTORY.md), [FW-UI-HUD.md](../../../product/specs/fw/FW-UI-HUD.md), [FW-TESTING.md](../../../product/specs/fw/FW-TESTING.md)
  - Spec Session: [SPEC-SESSION-024-two-button-interaction-and-context-cursor.md](../../specs/archive/SPEC-SESSION-024-two-button-interaction-and-context-cursor.md)
  - Domain Rules: [domain_rules.md](../../../domain/domain_rules.md) (`DR-002`, `DR-005`, `DR-007`)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (`CDE-PYT-018`, `CDE-PYT-021`, `CDE-TST-001`, `CDE-TST-002`, `CDE-TST-011`, `DOC-SPC-002`, `DOC-SPC-006`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `acbd5a64-9ba5-449e-a02f-b6709edec31a`
  - **Implementation Conversation ID:** `772ff839-cc57-41d6-a49c-13d4fd62a99c`
  - **Retrospective Conversation ID:** `772ff839-cc57-41d6-a49c-13d4fd62a99c`
  - **Design & Thought Log:** [TASK-341-thoughts.md](../../../scratch/TASK-341-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-341-preparation-logs.zip](./TASK-341-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-341-logs.zip](./TASK-341-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-341-retro-logs.zip](./TASK-341-retro-logs.zip) (Optional)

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
Implement the complete Two-Button Point & Click interaction mode and Context-Aware Hover Cursor specified in `SPEC-SESSION-024` across `pacframework` (core config/events/inventory, presentation interaction/coordinator/UI, content validators, E2E test suites, and user documentation). Players gain Left-Click primary Hotspot interactions, Right-Click `look` examination on Hotspots (bypassing `walk_to` by default per `DR-002`) and owned Inventory Items, explicit `HotspotClickedEvent.verb` dispatch, and a pluggable `DefaultCursorUI` (`CursorUIProtocol`) providing context-aware cursor icons, held item icons, and viewport-clamped hover tooltips with optional LMB/RMB verb hints.

### 2. Functional & Technical Acceptance Criteria
- [x] **AC-1 (`GameplayConfig` & `CursorConfig`):** `GameplayConfig` exposes `interaction_mode: Literal["single_click", "two_button"] = "two_button"`, `walk_to_on_look: bool = False`, and `fallback_look_payload: str | None = None`. `PACGameConfig` composes `cursor: CursorConfig` (`enabled: bool = True`, `show_hover_tooltip: bool = True`, `show_verb_hints: bool = True`, and optional per-verb custom cursor assets under `assets_dir` for `default`, `walk`, `look`, `use`, `talk`, `exit` with integer `pivot_offset: tuple[int, int]`). (`F-FW-ENGINE-BOOTSTRAP-001-C-006`)
- [x] **AC-2 (Explicit Verb Dispatch & Two-Button / Single-Click Routing):** `HotspotClickedEvent` carries optional `verb: str | None = None`. In `two_button` mode, LMB resolves primary verb (`talk` → `use` → `walk` → `look` fallback / first non-item key) or applies selected Inventory Item; RMB deselects active Inventory Item when selected, or dispatches `verb="look"` immediately without walking when `walk_to_on_look=False` (or walks first when `True`). Missing `look` actions fall back to `GameplayConfig.fallback_look_payload` (or no-op if `None`). `single_click` mode preserves legacy priority auto-resolution (`verb=None`) on LMB and RMB deselect-only. (`F-FW-INTERACTION-INVENTORY-008-C-001..C-004`)
- [x] **AC-3 (Inventory Item Right-Click Examine):** Right-clicking an Inventory Item in `DefaultInventoryUI` when no item is selected publishes `ItemExaminedEvent(item_id=...)`. `InteractionCoordinator` handles `ItemExaminedEvent` by dispatching optional `ItemModel.look_action` via `HotspotActionRegistry` (`speaker_name=None`) or publishing `TriggerDialogRequestedEvent` with localized `ItemModel.description` (falling back to `fallback_look_payload` when empty). (`F-FW-INTERACTION-INVENTORY-008-C-005`)
- [x] **AC-4 (Context-Aware Hover Cursor & World Tooltip):** `PACGameplayView` / `SceneSection` resolves the topmost active `HotspotModel` on mouse motion (suppressing hover updates and resetting to `default` during modals, dialogue, or active cutscenes) and derives cursor state (`item`, `exit` for `change_scene:` primary payload, `talk`, `use`, `walk`, `look`, `default`). `DefaultCursorUI` (`CursorUIProtocol`, top visual priority in `PriorityUIManager`, active in `Scene Debug View`) renders custom `CursorConfig` textures with `pivot_offset` or programmatic vector fallbacks, held item icons, OS cursor hide/restore, and viewport-clamped hover tooltips (`name_key` → `name`, or `"Use <Item> on <Hotspot>"`) with optional LMB/RMB verb hints, and is replaceable via `UIContainer` / `GameUIBuilder`. (`F-FW-UI-HUD-008-C-001..C-004`)
- [x] **AC-5 (Ink Knot Content Validators):** `validate_ink_knots` (`CDE-INK-003-C-01`) and `check_unreferenced_ink_knots` (`ADV-INK-001`) include `ink:<knot>` payloads from `ItemModel.look_action` and `GameplayConfig.fallback_look_payload`. (`F-FW-TESTING-002-C-009`)
- [x] **AC-6 (Specs, E2E Coverage, Architecture & User Docs Sync):** All 13 new spec items (`F-FW-ENGINE-BOOTSTRAP-001-C-006`, `F-FW-INTERACTION-INVENTORY-008` + `C-001..C-005`, `F-FW-UI-HUD-008` + `C-001..C-004`, `F-FW-TESTING-002-C-009`) are updated to `IMPLEMENTED` / `tested: true` with synchronized hashes, covered by unit + E2E tests (`UC-FW-003`, `UC-FW-007`, `UC-FW-009`, `e2e_coverage.yaml`), affected subsystem architecture docs (`docs/product/architecture/subsystems/`) and user guides (`docs/user/framework/`) are updated, and `poetry run python run_qa.py` passes with ≥90% coverage.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `F-FW-ENGINE-BOOTSTRAP-001-C-006` | Constraint | `GameplayConfig` (`interaction_mode`, `walk_to_on_look`, `fallback_look_payload`) & `PACGameConfig.cursor` (`CursorConfig`) | [x] | [x] | [x] |
| `F-FW-INTERACTION-INVENTORY-008` | Feature | Two-Button Interaction Mode, Explicit Verb Dispatch & Inventory Item Examine | [x] | [x] | [x] |
| `F-FW-INTERACTION-INVENTORY-008-C-001` | Constraint | `HotspotClickedEvent.verb` direct resolution & `fallback_look_payload` fallback | [x] | [x] | [x] |
| `F-FW-INTERACTION-INVENTORY-008-C-002` | Constraint | `two_button` LMB primary verb resolution (`talk` → `use` → `walk` → `look` fallback) & item application | [x] | [x] | [x] |
| `F-FW-INTERACTION-INVENTORY-008-C-003` | Constraint | `two_button` RMB item deselect or Hotspot `verb="look"` respecting `walk_to_on_look` | [x] | [x] | [x] |
| `F-FW-INTERACTION-INVENTORY-008-C-004` | Constraint | `single_click` legacy LMB auto-resolution (`verb=None`) & RMB deselect-only | [x] | [x] | [x] |
| `F-FW-INTERACTION-INVENTORY-008-C-005` | Constraint | `DefaultInventoryUI` RMB `ItemExaminedEvent` & `ItemModel.look_action` / `description` dispatch | [x] | [x] | [x] |
| `F-FW-UI-HUD-008` | Feature | Context-Aware Hover Cursor & World Hotspot Tooltip | [x] | [x] | [x] |
| `F-FW-UI-HUD-008-C-001` | Constraint | Mouse-motion Hotspot hover resolution, modal/dialogue/cutscene suppression, cursor state derivation (`exit` via `change_scene:`) | [x] | [x] | [x] |
| `F-FW-UI-HUD-008-C-002` | Constraint | `DefaultCursorUI` (`CursorUIProtocol`), custom texture + `pivot_offset` or vector fallback, held item icon, OS cursor hide/restore, active in `Scene Debug View` | [x] | [x] | [x] |
| `F-FW-UI-HUD-008-C-003` | Constraint | Viewport-clamped hover tooltip (`name_key` → `name` / `"Use <Item> on <Hotspot>"`) & optional LMB/RMB verb hints | [x] | [x] | [x] |
| `F-FW-UI-HUD-008-C-004` | Constraint | Custom `CursorUIProtocol` substitution via `UIContainer` and `GameUIBuilder` | [x] | [x] | [x] |
| `F-FW-TESTING-002-C-009` | Constraint | `validate_ink_knots` & `check_unreferenced_ink_knots` include `ItemModel.look_action` and `GameplayConfig.fallback_look_payload` | [x] | [x] | [x] |

- **Data Model Changes:**
  - **NEW `src/pacframework/core/engine/cursor_config.py`:**
    - `CursorAssetConfig(BaseModel)`: `image: str` (relative path under `assets_dir`), `pivot_offset: tuple[int, int] = (0, 0)` (integer pixel coordinates per `DR-007`).
    - `CursorConfig(BaseModel)`: `enabled: bool = True`, `show_hover_tooltip: bool = True`, `show_verb_hints: bool = True`, `assets: dict[Literal["default", "walk", "look", "use", "talk", "exit"], CursorAssetConfig] = Field(default_factory=dict)`.
  - **`src/pacframework/core/engine/game_config.py`:**
    - `GameplayConfig`: add `interaction_mode: Literal["single_click", "two_button"] = "two_button"`, `walk_to_on_look: bool = False`, `fallback_look_payload: str | None = None`.
    - `PACGameConfig`: compose `cursor: CursorConfig = Field(default_factory=CursorConfig)` and expose read-only convenience property `fallback_look_payload` mirroring `fallback_use_item_payload`.
  - **`src/pacframework/core/events/interaction.py`:**
    - `HotspotClickedEvent(frozen=True, kw_only=True)`: add `verb: str | None = None`.
  - **`src/pacframework/core/events/inventory.py`:**
    - Add `ItemExaminedEvent(frozen=True, kw_only=True)` with `item_id: str`.
  - **`src/pacframework/core/inventory/models.py`:**
    - `ItemModel`: add `look_action: str | None = None`.

- **Interface & API Changes:**
  - **`src/pacframework/presentation/interactions/scene_interaction_handler.py`:**
    - Extend `handle_click(..., *, button: int = arcade.MOUSE_BUTTON_LEFT)` (keyword-only) to handle `two_button` vs. `single_click` LMB/RMB semantics, `walk_to_on_look`, and RMB deselect (`ClearSelectedItemRequestedEvent`) when an item is active.
    - Add pure helper `resolve_primary_verb(*, hotspot: HotspotModel) -> str | None` (excludes `use_item_*` / `use_<item>` keys; priority `talk` → `use` → `walk` → `look` → first remaining non-item verb) shared by click dispatch and hover cursor state derivation.
  - **`src/pacframework/presentation/coordinators/interaction_coordinator.py`:**
    - Update `resolve_hotspot_action_payload(*, hotspot: HotspotModel, selected_item_id: str | None = None, verb: str | None = None)` to resolve explicit `verb` directly and handle `verb == "look"` fallback (`fallback_look_payload`).
    - Subscribe to `ItemExaminedEvent` and implement `_handle_item_examined(*, event: ItemExaminedEvent)`.
  - **`src/pacframework/presentation/ui/protocols.py`:**
    - Define `CursorState` (`Literal["default", "walk", "look", "use", "talk", "exit", "item"]`), `HoverContext` frozen dataclass (`hotspot_name: str | None`, `primary_verb: str | None`, `has_look: bool`, `selected_item_name: str | None`, `selected_item_icon: str | None`), and `CursorUIProtocol(UIElementProtocol)` (`set_cursor_state(*, state: CursorState, hover: HoverContext | None = None)`, `set_pointer_position(*, x: float, y: float)`, `set_pointer_in_window(*, in_window: bool)`).
  - **NEW `src/pacframework/presentation/ui/cursor_ui.py`:**
    - `DefaultCursorUI` implementing `CursorUIProtocol` with decomposed private drawing helpers (`_draw_cursor_icon`, `_draw_vector_cursor`, `_draw_held_item`, `_draw_hover_tooltip`, `_format_tooltip_lines`, `_clamp_tooltip_rect` per `CDE-PYT-021`). Registered at highest visual priority (e.g. `priority=1000`) in `PriorityUIManager` with `on_mouse_press`/`on_mouse_motion` always returning `False` (never blocks input).
  - **`src/pacframework/presentation/ui/container.py` & `src/pacframework/builder/ui_builder.py`:**
    - Register optional `cursor_ui: CursorUIProtocol | None = None` in `UIContainer` (`container.py`) and add `with_cursor_ui(cursor_ui=...)` on `GameUIBuilder` (instantiating `DefaultCursorUI` by default).
  - **`src/pacframework/presentation/views/gameplay_view.py`:**
    - Forward `on_mouse_motion` hover resolution (suppressed during modals, active dialogue, or active cutscenes) and `on_mouse_leave` (`set_pointer_in_window(in_window=False)`) to `cursor_ui`, restoring OS cursor visibility cleanly on exit or when `CursorConfig.enabled` is `False`.

- **Design Decisions & Patterns:**
  - **Proactive Submodule Decomposition (`CDE-PYT-018`):** `CursorConfig` / `CursorAssetConfig` are placed in `src/pacframework/core/engine/cursor_config.py` rather than appending to `game_config.py` (already 446 LOC), keeping `game_config.py` comfortably under 500 LOC.
  - **Single Shared Verb Resolver:** Both `SceneInteractionHandler` (on click) and `SceneSection` / `PACGameplayView` (on hover) call the same `resolve_primary_verb(hotspot=...)` helper so the cursor icon shown on hover is guaranteed to match the verb executed on LMB click.
  - **Non-Blocking Top-Priority Overlay:** `DefaultCursorUI` sits at top visual priority in `PriorityUIManager` so the cursor and tooltip draw above HUD bars and modals, while always returning `False` from input handlers so clicks route normally.
  - **Declarative Overrides & Behavior Suppression:** All new behaviors are strictly declarative (`GameplayConfig.interaction_mode`, `GameplayConfig.walk_to_on_look`, `GameplayConfig.fallback_look_payload`, `CursorConfig.enabled`, `CursorConfig.show_hover_tooltip`, `CursorConfig.show_verb_hints`). No runtime monkey-patching or event mutation. `Scene Debug View` suppresses menu/inventory bars (`DR-005`) while keeping `DefaultCursorUI` active.

- **Target Files & Work Packages:**
  - [x] **WP1: Core Config, Events & Inventory Model (`F-FW-ENGINE-BOOTSTRAP-001-C-006`)**
    - Source:
      - `[NEW]` `src/pacframework/core/engine/cursor_config.py`
      - `[MODIFY]` `src/pacframework/core/engine/game_config.py`, `src/pacframework/core/engine/__init__.py`
      - `[MODIFY]` `src/pacframework/core/events/interaction.py`, `src/pacframework/core/events/inventory.py`, `src/pacframework/core/events/__init__.py`
      - `[MODIFY]` `src/pacframework/core/inventory/models.py`
    - Tests:
      - `[NEW]` `tests/functional/unit/pacframework/core/engine/test_cursor_config.py`
      - `[MODIFY]` `tests/functional/unit/pacframework/core/engine/test_game_config.py`
      - `[MODIFY]` `tests/functional/unit/pacframework/core/events/test_interaction.py`
      - `[MODIFY]` `tests/functional/unit/pacframework/core/events/test_inventory.py`
      - `[MODIFY]` `tests/functional/unit/pacframework/core/inventory/test_models.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`

  - [x] **WP2: Two-Button Click Routing, Explicit Verb Dispatch & Inventory Item Examine (`F-FW-INTERACTION-INVENTORY-008-C-001..C-005`)**
    - Source:
      - `[MODIFY]` `src/pacframework/presentation/interactions/scene_interaction_handler.py`
      - `[MODIFY]` `src/pacframework/presentation/ui/scene_section.py`
      - `[MODIFY]` `src/pacframework/presentation/coordinators/interaction_coordinator.py`
      - `[MODIFY]` `src/pacframework/presentation/ui/inventory_ui.py`
    - Tests:
      - `[MODIFY]` `tests/functional/unit/pacframework/presentation/interactions/test_scene_interaction_handler.py`
      - `[MODIFY]` `tests/functional/unit/pacframework/presentation/ui/test_scene_section.py`
      - `[MODIFY]` `tests/functional/unit/pacframework/presentation/coordinators/test_interaction_coordinator.py`
      - `[MODIFY]` `tests/functional/unit/pacframework/presentation/ui/test_inventory_ui.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`

  - [x] **WP3: Context-Aware Hover Cursor, World Tooltip & Builder Wiring (`F-FW-UI-HUD-008-C-001..C-004`)**
    - Source:
      - `[NEW]` `src/pacframework/presentation/ui/cursor_ui.py`
      - `[MODIFY]` `src/pacframework/presentation/ui/protocols.py`
      - `[MODIFY]` `src/pacframework/presentation/ui/container.py`
      - `[MODIFY]` `src/pacframework/presentation/ui/__init__.py`
      - `[MODIFY]` `src/pacframework/presentation/views/gameplay_view.py`
      - `[MODIFY]` `src/pacframework/builder/ui_builder.py`
      - `[MODIFY]` `src/pacframework/builder/environment_builder.py`
    - Tests:
      - `[NEW]` `tests/functional/unit/pacframework/presentation/ui/test_cursor_ui.py`
      - `[MODIFY]` `tests/functional/unit/pacframework/presentation/ui/test_protocols.py`
      - `[MODIFY]` `tests/functional/unit/pacframework/presentation/ui/test_container.py`
      - `[MODIFY]` `tests/functional/unit/pacframework/presentation/views/test_gameplay_view.py`
      - `[MODIFY]` `tests/functional/unit/pacframework/builder/test_ui_builder.py`
      - `[MODIFY]` `tests/functional/unit/pacframework/builder/test_environment_builder.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`

  - [x] **WP4: Ink Content Validators (`F-FW-TESTING-002-C-009`)**
    - Source:
      - `[MODIFY]` `src/pacframework/testing/validators_story.py`
      - `[MODIFY]` `src/pacframework/testing/validators_advisories.py`
    - Tests:
      - `[MODIFY]` `tests/functional/unit/pacframework/testing/test_validators_story.py`
      - `[MODIFY]` `tests/functional/unit/pacframework/testing/test_validators_advisories.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`

  - [x] **WP5: E2E Tests, Use Cases, Spec Sync, Architecture Docs & User Documentation (`DOC-SPC-002`, `DOC-SPC-006`)**
    - E2E Tests & Drivers:
      - `[MODIFY]` `tests/functional/e2e/pacframework/support/gameplay_driver.py` & `ui_driver.py` (add RMB / hover-motion / cursor-state helper methods if needed)
      - `[MODIFY]` `tests/functional/e2e/pacframework/test_e2e_fw_bootstrap_and_registry.py` (`F-FW-ENGINE-BOOTSTRAP-001-C-006`)
      - `[MODIFY]` `tests/functional/e2e/pacframework/test_e2e_fw_interaction_and_inventory.py` (`F-FW-INTERACTION-INVENTORY-008` + `C-001..C-005`)
      - `[MODIFY]` `tests/functional/e2e/pacframework/test_e2e_fw_ui_and_hud.py` (`F-FW-UI-HUD-008` + `C-001..C-004`)
    - Use Cases & Coverage:
      - `[MODIFY]` `docs/product/usecases/fw/UC-FW-003-declarative-config-conventions-and-registry.md`
      - `[MODIFY]` `docs/product/usecases/fw/UC-FW-007-hotspots-inventory-and-commands.md`
      - `[MODIFY]` `docs/product/usecases/fw/UC-FW-009-ui-hud-modals-and-custom-hooks.md`
      - `[MODIFY]` `docs/product/usecases/fw/e2e_coverage.yaml` (register new E2E links + mark `F-FW-TESTING-002-C-009` as `skip` with reason matching existing `F-FW-TESTING-002` unit-validator entries)
    - Spec Status Sync (`IMPLEMENTED` / `tested: true`):
      - `[MODIFY]` `docs/product/specs/fw/FW-ENGINE-BOOTSTRAP.md`, `FW-INTERACTION-INVENTORY.md`, `FW-UI-HUD.md`, `FW-TESTING.md`
    - Architecture Documentation (`docs/product/architecture/subsystems/`):
      - `[MODIFY]` `docs/product/architecture/subsystems/engine_config_and_assets.md` (`CursorConfig`, `CursorAssetConfig`, `GameplayConfig` interaction fields)
      - `[MODIFY]` `docs/product/architecture/subsystems/interactions_and_hotspots.md` (`two_button` vs. `single_click`, explicit `verb`, `walk_to_on_look`, `ItemExaminedEvent`)
      - `[MODIFY]` `docs/product/architecture/subsystems/ui_and_inventory.md` & `docs/product/architecture/subsystems/gui.md` (`DefaultCursorUI`, `CursorUIProtocol`, hover tooltip, `DefaultInventoryUI` RMB examine)
      - `[MODIFY]` `docs/product/architecture/subsystems/event_bus.md` (`HotspotClickedEvent.verb`, `ItemExaminedEvent`)
    - User Documentation (`docs/user/framework/`):
      - `[MODIFY]` `docs/user/framework/content-author/project-and-config.md` (`interaction_mode`, `walk_to_on_look`, `fallback_look_payload`, `cursor` config)
      - `[MODIFY]` `docs/user/framework/content-author/hotspots-and-inventory.md` (Two-Button LMB/RMB rules, `ItemModel.look_action`)
      - `[MODIFY]` `docs/user/framework/game-developer/ui-and-hud.md` (`CursorUIProtocol`, `DefaultCursorUI`, `GameUIBuilder.with_cursor_ui`)
      - `[MODIFY]` `docs/user/framework/game-developer/bootstrap-and-extensibility.md` (`HotspotClickedEvent.verb`, `ItemExaminedEvent`, `with_cursor_ui`)
      - `[MODIFY]` `docs/user/framework/qa-engineer/content-validation-and-testing.md` (`look_action` & `fallback_look_payload` Ink validation)
    - Gate: Targeted E2E pytest + `poetry run python -m tools.ase_compliance e2e-coverage --context fw` + `poetry run python run_qa.py --preflight` -> `git commit`

  - [x] **WP6: Compliance, Independent Audit & Full Quality Gate (Standalone Final WP)**
    - Verification:
      - Synchronize indices (`poetry run python -m tools.indexing` to refresh `module_map.md`, `code_index.json`, `test_index.json`).
      - Run `poetry run python run_qa.py` (Full monolithic QA gate: Ruff, Pyright, Compliance, Pytest ≥90% coverage).
      - Execute independent read-only subagent audit verifying all spec constraints, guardrails, and tests.
      - Final atomic commit and update Section III (QA).

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :---: | :---: | :--- |
  | `src/pacframework/core/engine/cursor_config.py` | Source | 0 (NEW) | ~55 | Keep (proactive split from `game_config.py`) |
  | `src/pacframework/core/engine/game_config.py` | Source | 446 | ~25 | Keep (~471 LOC, stays < 500 LOC via `cursor_config.py` split) |
  | `src/pacframework/core/events/interaction.py` | Source | 21 | ~5 | Keep |
  | `src/pacframework/core/events/inventory.py` | Source | 23 | ~10 | Keep |
  | `src/pacframework/core/inventory/models.py` | Source | 79 | ~6 | Keep |
  | `src/pacframework/presentation/interactions/scene_interaction_handler.py` | Source | 103 | ~65 | Keep (~168 LOC) |
  | `src/pacframework/presentation/ui/scene_section.py` | Source | 334 | ~35 | Keep (~369 LOC) |
  | `src/pacframework/presentation/coordinators/interaction_coordinator.py` | Source | 176 | ~60 | Keep (~236 LOC) |
  | `src/pacframework/presentation/ui/inventory_ui.py` | Source | 404 | ~15 | Keep (~419 LOC) |
  | `src/pacframework/presentation/ui/protocols.py` | Source | 248 | ~40 | Keep (~288 LOC) |
  | `src/pacframework/presentation/ui/container.py` | Source | 18 | ~5 | Keep (~23 LOC) |
  | `src/pacframework/presentation/ui/cursor_ui.py` | Source | 0 (NEW) | ~240 | Keep (decomposed private render helpers per `CDE-PYT-021`) |
  | `src/pacframework/presentation/views/gameplay_view.py` | Source | 394 | ~40 | Keep (~434 LOC) |
  | `src/pacframework/builder/ui_builder.py` | Source | 137 | ~25 | Keep (~162 LOC) |
  | `src/pacframework/builder/environment_builder.py` | Source | 489 | ~8 | Keep (~497 LOC; delegate cursor assembly to `GameUIBuilder`) |
  | `src/pacframework/testing/validators_story.py` | Source | 334 | ~15 | Keep (~349 LOC) |
  | `src/pacframework/testing/validators_advisories.py` | Source | 334 | ~15 | Keep (~349 LOC) |
  | `tests/functional/unit/pacframework/core/engine/test_cursor_config.py` | Test | 0 (NEW) | ~90 | Keep |
  | `tests/functional/unit/pacframework/core/engine/test_game_config.py` | Test | 404 | ~45 | Keep (~449 LOC) |
  | `tests/functional/unit/pacframework/core/events/test_interaction.py` | Test | 21 | ~15 | Keep |
  | `tests/functional/unit/pacframework/core/events/test_inventory.py` | Test | 13 | ~15 | Keep |
  | `tests/functional/unit/pacframework/core/inventory/test_models.py` | Test | 85 | ~15 | Keep |
  | `tests/functional/unit/pacframework/presentation/interactions/test_scene_interaction_handler.py` | Test | 84 | ~120 | Keep (~204 LOC) |
  | `tests/functional/unit/pacframework/presentation/ui/test_scene_section.py` | Test | 308 | ~45 | Keep (~353 LOC) |
  | `tests/functional/unit/pacframework/presentation/coordinators/test_interaction_coordinator.py` | Test | 178 | ~100 | Keep (~278 LOC) |
  | `tests/functional/unit/pacframework/presentation/ui/test_inventory_ui.py` | Test | 147 | ~40 | Keep (~187 LOC) |
  | `tests/functional/unit/pacframework/presentation/ui/test_protocols.py` | Test | 64 | ~20 | Keep |
  | `tests/functional/unit/pacframework/presentation/ui/test_container.py` | Test | 23 | ~15 | Keep |
  | `tests/functional/unit/pacframework/presentation/ui/test_cursor_ui.py` | Test | 0 (NEW) | ~220 | Keep |
  | `tests/functional/unit/pacframework/presentation/views/test_gameplay_view.py` | Test | 395 | ~55 | Keep (~450 LOC) |
  | `tests/functional/unit/pacframework/builder/test_ui_builder.py` | Test | 95 | ~30 | Keep |
  | `tests/functional/unit/pacframework/builder/test_environment_builder.py` | Test | 168 | ~20 | Keep |
  | `tests/functional/unit/pacframework/testing/test_validators_story.py` | Test | 249 | ~45 | Keep (~294 LOC) |
  | `tests/functional/unit/pacframework/testing/test_validators_advisories.py` | Test | 184 | ~45 | Keep (~229 LOC) |
  | `tests/functional/e2e/pacframework/test_e2e_fw_bootstrap_and_registry.py` | E2E Test | 88 | ~40 | Keep (~128 LOC) |
  | `tests/functional/e2e/pacframework/test_e2e_fw_interaction_and_inventory.py` | E2E Test | 234 | ~110 | Keep (~344 LOC) |
  | `tests/functional/e2e/pacframework/test_e2e_fw_ui_and_hud.py` | E2E Test | 142 | ~100 | Keep (~242 LOC) |

- **ADR Reference:** None required (extends existing EventBus, `HotspotActionRegistry`, `PriorityUIManager`, and `UIElementProtocol` patterns without architectural breaks).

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
- [x] **WP1: Core Config, Events & Inventory Model**
  - [NEW] [cursor_config.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/engine/cursor_config.py)
  - [MODIFY] [game_config.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/engine/game_config.py), [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/engine/__init__.py)
  - [MODIFY] [interaction.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/events/interaction.py), [inventory.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/events/inventory.py), [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/events/__init__.py)
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/inventory/models.py)
  - [MODIFY] [python_rules.py](file:///c:/ieu/projects/pointAndClick/tools/ase_compliance/builtin_rules/code/python_rules.py) (whitelisted spec-mandated config flag `walk_to_on_look` in `CDE-PYT-016` `ESTABLISHED_FLAGS`)
- [x] **WP2: Two-Button Click Routing, Explicit Verb Dispatch & Inventory Item Examine**
  - [MODIFY] [scene_interaction_handler.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/interactions/scene_interaction_handler.py)
  - [MODIFY] [scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/ui/scene_section.py)
  - [MODIFY] [interaction_coordinator.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/coordinators/interaction_coordinator.py)
  - [MODIFY] [inventory_ui.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/ui/inventory_ui.py)
  - [MODIFY] [inventory_manager.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/inventory/inventory_manager.py)
  - [MODIFY] [gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/views/gameplay_view.py)
- [x] **WP3: Context-Aware Hover Cursor, World Tooltip & Builder Wiring**
  - [NEW] [cursor_ui.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/ui/cursor_ui.py)
  - [MODIFY] [protocols.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/ui/protocols.py), [container.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/ui/container.py), [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/ui/__init__.py)
  - [MODIFY] [ui_builder.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/builder/ui_builder.py), [environment_builder.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/builder/environment_builder.py)
  - [MODIFY] [gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/views/gameplay_view.py)
  - [MODIFY] [pyproject.toml](file:///c:/ieu/projects/pointAndClick/pyproject.toml) (added Arcade View callback `on_mouse_leave` to `[tool.compliance.parameter_encapsulation]`)
- [x] **WP4: Ink Content Validators**
  - [MODIFY] [validators_story.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/testing/validators_story.py)
  - [MODIFY] [validators_advisories.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/testing/validators_advisories.py)
  - [MODIFY] [pytest_plugin.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/testing/pytest_plugin.py)

#### Test Code Changes (New & Modified Tests)
- [x] **WP1 Unit Tests**
  - [NEW] [test_cursor_config.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/engine/test_cursor_config.py)
  - [MODIFY] [test_game_config.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/engine/test_game_config.py)
  - [MODIFY] [test_interaction.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/events/test_interaction.py)
  - [MODIFY] [test_inventory.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/events/test_inventory.py)
  - [MODIFY] [test_models.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/inventory/test_models.py)
- [x] **WP2 Unit Tests**
  - [MODIFY] [test_scene_interaction_handler.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/interactions/test_scene_interaction_handler.py)
  - [MODIFY] [test_scene_section.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/ui/test_scene_section.py)
  - [MODIFY] [test_interaction_coordinator.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/coordinators/test_interaction_coordinator.py)
  - [MODIFY] [test_inventory_ui.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/ui/test_inventory_ui.py)
- [x] **WP3 Unit Tests**
  - [NEW] [test_cursor_ui.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/ui/test_cursor_ui.py)
  - [MODIFY] [test_protocols.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/ui/test_protocols.py), [test_container.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/ui/test_container.py)
  - [MODIFY] [test_ui_builder.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/builder/test_ui_builder.py), [test_environment_builder.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/builder/test_environment_builder.py)
  - [MODIFY] [test_gameplay_view.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/views/test_gameplay_view.py)
- [x] **WP4 Unit Tests**
  - [MODIFY] [test_validators_story.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/testing/test_validators_story.py)
  - [MODIFY] [test_validators_advisories.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/testing/test_validators_advisories.py)
- [x] **WP5 E2E Tests, Specs & Documentation**
  - [MODIFY] [gameplay_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacframework/support/gameplay_driver.py), [ui_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacframework/support/ui_driver.py), [bootstrap_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacframework/support/bootstrap_driver.py), [conftest.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacframework/conftest.py)
  - [MODIFY] [test_e2e_fw_bootstrap_and_registry.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacframework/test_e2e_fw_bootstrap_and_registry.py), [test_e2e_fw_interaction_and_inventory.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacframework/test_e2e_fw_interaction_and_inventory.py), [test_e2e_fw_ui_and_hud.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacframework/test_e2e_fw_ui_and_hud.py)
  - [MODIFY] [UC-FW-003](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/fw/UC-FW-003-declarative-config-conventions-and-registry.md), [UC-FW-007](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/fw/UC-FW-007-hotspots-inventory-and-commands.md), [UC-FW-009](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/fw/UC-FW-009-ui-hud-modals-and-custom-hooks.md), [e2e_coverage.yaml](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/fw/e2e_coverage.yaml)
  - [MODIFY] [FW-ENGINE-BOOTSTRAP.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/fw/FW-ENGINE-BOOTSTRAP.md), [FW-INTERACTION-INVENTORY.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/fw/FW-INTERACTION-INVENTORY.md), [FW-UI-HUD.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/fw/FW-UI-HUD.md), [FW-TESTING.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/fw/FW-TESTING.md)
  - [MODIFY] Subsystem architecture docs (`engine_config_and_assets.md`, `interactions_and_hotspots.md`, `ui_and_inventory.md`, `gui.md`, `event_bus.md`) & user guides (`project-and-config.md`, `hotspots-and-inventory.md`, `ui-and-hud.md`, `bootstrap-and-extensibility.md`, `content-validation-and-testing.md`)

### 3. Execution Log / Notes
- **WP1:** Implemented `CursorAssetConfig`, `CursorConfig`, `GameplayConfig` (`interaction_mode`, `walk_to_on_look`, `fallback_look_payload`), `PACGameConfig.cursor` + `fallback_look_payload`, `HotspotClickedEvent.verb`, `ItemExaminedEvent`, and `ItemModel.look_action`. Whitelisted spec-mandated `walk_to_on_look` in `BooleanPredicateNamingRule.ESTABLISHED_FLAGS` (`CDE-PYT-016`). 24 targeted unit tests passing.
- **WP2:** Implemented `resolve_primary_verb`, `two_button` vs `single_click` LMB/RMB routing with `walk_to_on_look`, explicit `verb` resolution and `fallback_look_payload` in `InteractionCoordinator`, and `DefaultInventoryUI` RMB `ItemExaminedEvent` + `handle_item_examined`. 34 targeted unit tests passing and preflight static checks clean after syncing docstring cache.
- **WP3:** Implemented `CursorState`, `HoverContext`, `CursorUIProtocol` (with `Point`-encapsulated `set_pointer_position`), `DefaultCursorUI` (custom texture + `pivot_offset`, programmatic vector fallbacks, held item icon, viewport-clamped hover tooltip with optional LMB/RMB verb hints), `UIContainer.cursor_ui`, `GameUIBuilder` / `GameEnvironmentBuilder.with_cursor_ui`, and `PACGameplayView` hover resolution / modal-dialogue-cutscene suppression / OS cursor hide-restore. 27 targeted unit tests passing and preflight static checks clean.
- **WP4:** Extended `validate_ink_knots`, `check_unreferenced_ink_knots`, and `PACComplianceFile` (`pytest_plugin.py`) to include `ink:`/`ink_knot:` payloads from `ItemModel.look_action` and `GameplayConfig.fallback_look_payload`. Targeted validator tests passing and preflight static checks clean.
- **WP5:** Added E2E scenarios for `UC-FW-003`, `UC-FW-007`, and `UC-FW-009` (all 4 new E2E tests passing), synced all 13 spec items to `IMPLEMENTED`/`tested: true`, registered `e2e_coverage.yaml` (0 uncovered items), and updated 5 subsystem architecture docs and 5 user guides.
- **WP6 (Independent Audit):** Independent read-only `research` subagent (`404949b5-68be-4abb-897b-a45b2356b09b`) audited `main...HEAD` against Section I (WHAT), all 13 Spec Traceability Matrix items, guardrails, and user docs -> **PASS** (13/13 verified, 0 guardrail violations, 0 uncovered FW E2E items).

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** Targeted WP1–WP5 unit & E2E suites + full `poetry run python run_qa.py`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (118.16s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.42s)
  [PASS]  Ruff Lint Check (Framework) (0.54s)
  [PASS]  Pyright Type Check (Framework) (49.59s)
  [PASS]  ASE Static Compliance Check (53.53s)
  [PASS]  Pytest Functional (Framework) (70.34s)
  [PASS]  Pytest E2E (Scene Designer) (27.04s)
  [PASS]  Pytest E2E (Framework) (17.99s)
  [PASS]  Pytest Tools (65.76s)
  [PASS]  Pytest Repository Scripts (18.18s)
  [PASS]  Pytest Agent Skills (83.06s)
  [PASS]  Ruff Format Check (Demo Game) (0.33s)
  [PASS]  Ruff Lint Check (Demo Game) (0.25s)
  [PASS]  Pyright Type Check (Demo Game) (7.57s)
  [PASS]  Pytest Functional (Demo Game) (19.73s)
  [PASS]  Pytest Compliance (Demo Game) (15.90s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 4 user turns / 100 agent steps
- **Phases (Tools & Turns):** Prep: 16 tools (2 user turns) | Impl: 262 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 20 calls (before first code edit) | Prep Orient: 16 calls
- **Total Tool Invocations:** 278
- **Top Tools:** `edit_file`: 87 (31.3%), `read_file`: 84 (30.2%), `run_command`: 39 (14.0%), `call_mcp_tool`: 27 (9.7%), `update_focus`: 24 (8.6%)
- **Code Churn:** +3469 / -1090 lines (Net: +2379, Total: 4559 across 67 files)
- **Read-to-Write Ratio:** 1.30 | **AST-to-View Ratio:** 0.32 | **Targeted Inspection Ratio:** 0.33

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `game_config.py` (4 views): `c:/ieu/projects/pointAndClick/src/pacframework/core/engine/game_config.py`
  - `gameplay_view.py` (4 views): `c:/ieu/projects/pointAndClick/src/pacframework/presentation/views/gameplay_view.py`
  - `environment_builder.py` (4 views): `c:/ieu/projects/pointAndClick/src/pacframework/builder/environment_builder.py`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (4x on 'game_config.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'gameplay_view.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'environment_builder.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (20 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 Frequent file re-editing detected (16 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- Audited `docs/engineering/lessons_learned.md` for `TASK-341` (no recurring active pitfalls triggered; 15/15 full QA gate passed on first run).
- When introducing new Arcade `View` callbacks (e.g. `on_mouse_leave`) or spec-mandated non-prefixed YAML config booleans (e.g. `walk_to_on_look`), check `pyproject.toml` (`[tool.compliance.parameter_encapsulation]`) and `CDE-PYT-016` `ESTABLISHED_FLAGS` upfront during preflight.
- Annotate `arcade.types.LRBT(...)` return types as `arcade.types.Rect` (since `LRBT` is a factory function in Arcade 3.3.3, not a class).


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-341-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

