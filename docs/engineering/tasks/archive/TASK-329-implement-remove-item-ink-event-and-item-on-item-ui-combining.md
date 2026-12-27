---
id: TASK-329
title: Implement REMOVE_ITEM Ink Event and Item-on-Item UI Combining
type: task
status: validating
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-329: Implement REMOVE_ITEM Ink Event and Item-on-Item UI Combining."
tags: [task, feature_implementation]
---

# TASK-329: Implement REMOVE_ITEM Ink Event and Item-on-Item UI Combining

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - SpecSession: [SPEC-SESSION-023](../../specs/archive/SPEC-SESSION-023-inventory-remove-and-item-combining.md)
  - Specifications: [FW-NARRATIVE-CUTSCENES.md](../../../product/specs/fw/FW-NARRATIVE-CUTSCENES.md) (`F-FW-NARRATIVE-CUTSCENES-003-C-003`), [FW-INTERACTION-INVENTORY.md](../../../product/specs/fw/FW-INTERACTION-INVENTORY.md) (`F-FW-INTERACTION-INVENTORY-004-C-005`, `F-FW-INTERACTION-INVENTORY-007`), [FW-UI-HUD.md](../../../product/specs/fw/FW-UI-HUD.md) (`F-FW-UI-HUD-004-C-004`), [FW-TESTING.md](../../../product/specs/fw/FW-TESTING.md) (`F-FW-TESTING-002-C-005`)
  - Domain Rules: [domain_rules.md](../../../domain/domain_rules.md) (`DR-003`, `DR-006`)
  - Use Cases: [UC-FW-007](../../../product/usecases/fw/UC-FW-007-hotspots-inventory-and-commands.md), [UC-FW-008](../../../product/usecases/fw/UC-FW-008-ink-narrative-and-cutscene-actionlists.md), [UC-FW-009](../../../product/usecases/fw/UC-FW-009-ui-hud-modals-and-custom-hooks.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (`CDE-PYT-018`, `CDE-TST-001`, `CDE-TST-011`, `DOC-SPC-002`, `DOC-SPC-006`, `P-CDE-PYT-007`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `c91837aa-6637-49ba-8157-8423414c438e`
  - **Implementation Conversation ID:** `3354d178-78e1-4893-8fa6-05d638767bf8`
  - **Retrospective Conversation ID:** `3354d178-78e1-4893-8fa6-05d638767bf8`
  - **Design & Thought Log:** [TASK-329-thoughts.md](../../../scratch/TASK-329-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-329-preparation-logs.zip](./TASK-329-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-329-logs.zip](./TASK-329-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-329-retro-logs.zip](./TASK-329-retro-logs.zip) (Optional)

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
Implement the built-in `REMOVE_ITEM` Ink event handler and end-to-end runtime Inventory Item-on-Item UI combining as specified in `SPEC-SESSION-023`. This enables one-line Ink item consumption/trades (keeping `DR-006` narrative variables synchronized) and classic point-and-click declarative item combining directly inside the inventory bar, with full content validation and E2E test coverage.

### 2. Functional & Technical Acceptance Criteria
- [x] `# EVENT: REMOVE_ITEM(<item_id>)` invokes `InventoryManager.remove_item(item_id=...)`, sets `has_item_<id> = False` in `InkRunner` (if declared), and publishes `ClearSelectedItemRequestedEvent`; removing an unowned item is an idempotent no-op that still synchronizes `has_item_<id> = False`.
- [x] `InventoryDatabaseModel` supports declarative top-level `combinations: list[ItemCombinationModel]` (`items: tuple[str, str]`, non-empty `action: str`), validating two distinct known item IDs and rejecting duplicate unordered pairs; unused `ItemModel.combinable_with` is removed cleanly.
- [x] `InventoryManager.get_combination_action(item_a=..., item_b=...)` resolves combinations order-independently (`(a, b)` matches `(b, a)`), returning the action payload string or `None`.
- [x] When Item `A` is selected in `DefaultInventoryUI` and the player left-clicks Item `B != A`, `DefaultInventoryUI` publishes `ItemCombinedEvent(source_item_id=A, target_item_id=B)` instead of switching selection; clicking `A` again, right-clicking, or clicking empty bar space deselects `A`.
- [x] `InteractionCoordinator` subscribes to `ItemCombinedEvent`, dispatches matched payloads through `HotspotActionRegistry` (`speaker_name=None`), and publishes `ClearSelectedItemRequestedEvent` on every attempt (matched or unmatched).
- [x] Unmatched item-on-item combinations play `AudioConfig.action_failed_sound` (if configured) and publish `TriggerDialogRequestedEvent(speaker_name=None)` using `PACGameConfig.fallback_combine_item_payload` (falling back to `PACGameConfig.fallback_use_item_payload` when `None`).
- [x] `validate_ink_knots` (`CDE-INK-003-C-01`) and `check_unreferenced_ink_knots` (`ADV-INK-001`) collect `ink:<knot>` payloads from `InventoryDatabaseModel.combinations[*].action`.
- [x] Unit tests, E2E tests, Use Cases (`UC-FW-007`, `UC-FW-008`, `UC-FW-009`), `e2e_coverage.yaml`, and target specifications (`IMPLEMENTED`, `tested: true`, hashes synced) are updated, and `poetry run python run_qa.py` passes with >90% coverage.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `F-FW-NARRATIVE-CUTSCENES-003-C-003` | Constraint | Built-in `REMOVE_ITEM` Ink event handler removes item, syncs `has_item_<id> = False`, clears selection | [x] | [x] | [x] |
| `F-FW-INTERACTION-INVENTORY-004-C-005` | Constraint | Update in lockstep with removal of unused `ItemModel.combinable_with` | [x] | [x] | [x] |
| `F-FW-INTERACTION-INVENTORY-007` | Feature | Item-on-Item Combination Resolution & Fallback Feedback | [x] | [x] | [x] |
| `F-FW-INTERACTION-INVENTORY-007-C-001` | Constraint | `InventoryDatabaseModel.combinations: list[ItemCombinationModel]` validation, replacing `combinable_with` | [x] | [x] | [x] |
| `F-FW-INTERACTION-INVENTORY-007-C-002` | Constraint | `InventoryManager.get_combination_action(item_a, item_b)` order-independent lookup | [x] | [x] | [x] |
| `F-FW-INTERACTION-INVENTORY-007-C-003` | Constraint | `InteractionCoordinator` handles `ItemCombinedEvent`, dispatches via `HotspotActionRegistry`, clears selection | [x] | [x] | [x] |
| `F-FW-INTERACTION-INVENTORY-007-C-004` | Constraint | Unmatched combine plays `action_failed_sound` and triggers `fallback_combine_item_payload` / `fallback_use_item_payload` | [x] | [x] | [x] |
| `F-FW-UI-HUD-004-C-004` | Constraint | `DefaultInventoryUI` publishes `ItemCombinedEvent` when clicking second item while one is selected | [x] | [x] | [x] |
| `F-FW-TESTING-002-C-005` | Constraint | `validate_ink_knots` and `check_unreferenced_ink_knots` include `combinations[*].action` `ink:` knots | [x] | [x] | [x] |

- **Data Model Changes:**
  - `src/pacframework/core/inventory/models.py`:
    - Remove `combinable_with: list[str]` from `ItemModel`.
    - Add `ItemCombinationModel(BaseModel)` with `items: tuple[str, str]` and `action: str` (`min_length=1`, stripped non-empty validator, and distinct-items validator `items[0] != items[1]`).
    - Extend `InventoryDatabaseModel` with `combinations: list[ItemCombinationModel] = Field(default_factory=list)` and a `@model_validator(mode="after")` ensuring every ID in `combinations[*].items` exists in `self.items` and no duplicate unordered pair `frozenset(combo.items)` exists.
  - `src/pacframework/core/events/inventory.py` & `src/pacframework/core/events/__init__.py`:
    - Add `@dataclass(frozen=True, kw_only=True) class ItemCombinedEvent: source_item_id: str; target_item_id: str` and export it in `__all__`.
  - `src/pacframework/core/engine/game_config.py`:
    - Add `fallback_combine_item_payload: str | None = Field(default=None, description=...)` to `GameplayConfig` and expose `@property def fallback_combine_item_payload(self) -> str | None: return self.gameplay.fallback_combine_item_payload` on `PACGameConfig` (matching `fallback_use_item_payload`).

- **Interface & API Changes:**
  - `src/pacframework/core/registries/ink_event.py`:
    - Add `_handle_remove_item(*, event_arg: str, context: InkEventContext, **kwargs: Any) -> None` and register it under `"REMOVE_ITEM"` in `ink_event_registry`. Calls `context.inventory.remove_item(item_id=event_arg)`, sets `item_id_to_var_name(item_id=event_arg)` to `False` in `context.ink_runner` (suppressing missing variable), and publishes `ClearSelectedItemRequestedEvent()` on `context.event_bus`.
  - `src/pacframework/core/inventory/inventory_manager.py`:
    - Store `self._combinations: dict[frozenset[str], str]` populated in `load_items_database`.
    - Add `get_combination_action(self, *, item_a: str, item_b: str) -> str | None` returning `None` if `item_a == item_b`, else `self._combinations.get(frozenset((item_a, item_b)))`.
  - `src/pacframework/presentation/ui/inventory_ui.py`:
    - In `DefaultInventoryUI.on_mouse_press`: when `clicked_item` is hit and `self.selected_item_id is not None`:
      - If `clicked_item == self.selected_item_id`: deselect (`self.select_item(item_id=None)`).
      - Else: publish `ItemCombinedEvent(source_item_id=self.selected_item_id, target_item_id=clicked_item)` via `self.event_bus` (without calling `select_item(clicked_item)`).
  - `src/pacframework/presentation/coordinators/interaction_coordinator.py`:
    - Subscribe `self._handle_item_combined` to `ItemCombinedEvent` in `__init__`.
    - Add `handle_item_combination(self, *, source_item_id: str, target_item_id: str) -> None`: resolves `action = self.context.inventory.get_combination_action(item_a=source_item_id, item_b=target_item_id)`, publishes `ClearSelectedItemRequestedEvent()`, and either dispatches via `self.execute_hotspot_action(action_payload=action, speaker_name=None)` or plays `AudioConfig.action_failed_sound` and publishes `TriggerDialogRequestedEvent(dialog_payload=payload, speaker_name=None)` where `payload = config.fallback_combine_item_payload or config.fallback_use_item_payload`.
  - `src/pacframework/testing/validators_story.py`, `src/pacframework/testing/validators_advisories.py` & `src/pacframework/testing/pytest_plugin.py`:
    - Add helper to extract `ink:<knot>` / `ink_knot:<knot>` targets from `items.yaml` `combinations[*].action` and include them in `validate_ink_knots` and `check_unreferenced_ink_knots` (passing `items_file` and `config.gameplay.fallback_combine_item_payload` from `pytest_plugin.py`).

- **Design Decisions & Patterns:**
  - **Order-Independent Lookup:** Keying combinations by `frozenset({item_a, item_b})` guarantees symmetric O(1) lookup without duplicating entries in `items.yaml`.
  - **Reuse of `HotspotActionRegistry`:** Combination actions reuse the exact prefix-based dispatch mechanism (`ink:`, `cutscene:`, `change_scene:`, `audio:`, or literal/localized dialog) so authors learn one uniform payload language.
  - **Decoupled Event Flow:** `DefaultInventoryUI` publishes `ItemCombinedEvent` without referencing `InteractionCoordinator` or `HotspotActionRegistry`; `InteractionCoordinator` owns resolution, dispatch, failure audio, and `ClearSelectedItemRequestedEvent`.
  - **No Legacy Shims:** `ItemModel.combinable_with` has zero runtime callers and is removed cleanly rather than deprecated.

- **Declarative Overrides & Behavior Suppression:**
  - `PACGameConfig.fallback_combine_item_payload: str | None = None` provides a declarative override for failed item-on-item combine dialog; when `None`, it falls back to `PACGameConfig.fallback_use_item_payload`.

- **Target Files & Work Packages:**
  - [x] **WP1: Core Models, Events, Config & `REMOVE_ITEM` Ink Event**
    - Source: `src/pacframework/core/inventory/models.py`, `src/pacframework/core/inventory/inventory_manager.py`, `src/pacframework/core/events/inventory.py`, `src/pacframework/core/events/__init__.py`, `src/pacframework/core/engine/game_config.py`, `src/pacframework/core/registries/ink_event.py`
    - Demo Data: `demo_game/assets/shared/inventory/items.yaml` (remove stale `combinable_with: []` keys)
    - Tests: `tests/functional/unit/pacframework/core/inventory/test_models.py`, `tests/functional/unit/pacframework/core/inventory/test_inventory_manager.py`, `tests/functional/unit/pacframework/core/engine/test_game_config.py`, `tests/functional/unit/pacframework/core/registries/test_ink_event.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: Inventory UI & InteractionCoordinator Combine Wiring**
    - Source: `src/pacframework/presentation/ui/inventory_ui.py`, `src/pacframework/presentation/coordinators/interaction_coordinator.py`
    - Tests: `tests/functional/unit/pacframework/presentation/ui/test_inventory_ui.py`, `tests/functional/unit/pacframework/presentation/coordinators/test_interaction_coordinator.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: Content Validators (`FW-TESTING`) & User Documentation (`docs/user/`)**
    - Source: `src/pacframework/testing/validators_story.py`, `src/pacframework/testing/validators_advisories.py`, `src/pacframework/testing/pytest_plugin.py`
    - Docs: `docs/user/framework/content-author/hotspots-and-inventory.md` (replace `combinable_with` with `combinations:`, document Item-on-Item UI combining & `fallback_combine_item_payload`), `docs/user/framework/content-author/narrative-and-cutscenes.md` (document `REMOVE_ITEM` Ink event), `docs/user/gamedev/story-and-puzzles.md` (note `REMOVE_ITEM` & `combinations:` in puzzle authoring)
    - Tests: `tests/functional/unit/pacframework/testing/test_validators_story.py`, `tests/functional/unit/pacframework/testing/test_validators_advisories.py`, `tests/functional/unit/pacframework/testing/test_pytest_plugin.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP4: E2E Scenarios, Use Cases, Spec Promotion & Coverage Sync**
    - Tests (E2E): `tests/functional/e2e/pacframework/test_e2e_fw_interaction_and_inventory.py`, `tests/functional/e2e/pacframework/test_e2e_fw_narrative_and_cutscenes.py`
    - Docs & Specs: `docs/product/usecases/fw/UC-FW-007-hotspots-inventory-and-commands.md`, `docs/product/usecases/fw/UC-FW-008-ink-narrative-and-cutscene-actionlists.md`, `docs/product/usecases/fw/UC-FW-009-ui-hud-modals-and-custom-hooks.md`, `docs/product/usecases/fw/e2e_coverage.yaml`, `docs/product/specs/fw/FW-NARRATIVE-CUTSCENES.md`, `docs/product/specs/fw/FW-INTERACTION-INVENTORY.md` (including `F-FW-INTERACTION-INVENTORY-004-C-005` lockstep update), `docs/product/specs/fw/FW-UI-HUD.md`, `docs/product/specs/fw/FW-TESTING.md`
    - Gate: Targeted E2E pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP5: Compliance, Independent Audit & Full Quality Gate**
    - Verification: `poetry run python run_qa.py` (Full monolithic QA gate) + independent read-only subagent audit -> final atomic commit

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacframework/core/inventory/models.py` | Source | 32 | +45 | Keep (green zone) |
  | `src/pacframework/core/inventory/inventory_manager.py` | Source | 114 | +25 | Keep (green zone) |
  | `src/pacframework/core/events/inventory.py` | Source | 15 | +10 | Keep (green zone) |
  | `src/pacframework/core/events/__init__.py` | Source | 50 | +2 | Keep (green zone) |
  | `src/pacframework/core/engine/game_config.py` | Source | 421 | +8 | Keep (green zone) |
  | `src/pacframework/core/registries/ink_event.py` | Source | 305 | +15 | Keep (green zone) |
  | `src/pacframework/presentation/ui/inventory_ui.py` | Source | 396 | +15 | Keep (green zone) |
  | `src/pacframework/presentation/coordinators/interaction_coordinator.py` | Source | 135 | +45 | Keep (green zone) |
  | `src/pacframework/testing/validators_story.py` | Source | 301 | +25 | Keep (green zone) |
  | `src/pacframework/testing/validators_advisories.py` | Source | 309 | +25 | Keep (green zone) |
  | `src/pacframework/testing/pytest_plugin.py` | Source | 490 | +8 | Keep (~498 LOC, cohesive plugin collector) |
  | `tests/functional/unit/pacframework/core/inventory/test_models.py` | Test | 33 | +60 | Keep (green zone) |
  | `tests/functional/unit/pacframework/core/inventory/test_inventory_manager.py` | Test | 59 | +45 | Keep (green zone) |
  | `tests/functional/unit/pacframework/core/engine/test_game_config.py` | Test | 359 | +20 | Keep (green zone) |
  | `tests/functional/unit/pacframework/core/registries/test_ink_event.py` | Test | 135 | +40 | Keep (green zone) |
  | `tests/functional/unit/pacframework/presentation/ui/test_inventory_ui.py` | Test | 116 | +35 | Keep (green zone) |
  | `tests/functional/unit/pacframework/presentation/coordinators/test_interaction_coordinator.py` | Test | 110 | +60 | Keep (green zone) |
  | `tests/functional/unit/pacframework/testing/test_validators_story.py` | Test | 206 | +40 | Keep (green zone) |
  | `tests/functional/unit/pacframework/testing/test_validators_advisories.py` | Test | 165 | +40 | Keep (green zone) |
  | `tests/functional/unit/pacframework/testing/test_pytest_plugin.py` | Test | 493 | +15 | Keep (~508 LOC, soft advisory zone, cohesive) |
  | `tests/functional/e2e/pacframework/test_e2e_fw_interaction_and_inventory.py` | Test (E2E) | 190 | +80 | Keep (green zone) |
  | `tests/functional/e2e/pacframework/test_e2e_fw_narrative_and_cutscenes.py` | Test (E2E) | 231 | +45 | Keep (green zone) |
- **ADR Reference:** None required (extends existing `InkEventRegistry`, `EventBus`, `HotspotActionRegistry`, and Pydantic `InventoryDatabaseModel` patterns).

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
- [x] **WP1: Core Inventory Models, Events, Config & `REMOVE_ITEM` Handler**
  - [MODIFY] `src/pacframework/core/inventory/models.py` (Removed `ItemModel.combinable_with`; added `ItemCombinationModel` and `InventoryDatabaseModel.combinations` with distinct/known-ID and duplicate-pair validators)
  - [MODIFY] `src/pacframework/core/inventory/inventory_manager.py` (Added `_combinations` map and `get_combination_action(item_a, item_b)`)
  - [MODIFY] `src/pacframework/core/events/inventory.py` & `src/pacframework/core/events/__init__.py` (Added & exported `ItemCombinedEvent`)
  - [MODIFY] `src/pacframework/core/engine/game_config.py` (Added `fallback_combine_item_payload` on `GameplayConfig` and `PACGameConfig`)
  - [MODIFY] `src/pacframework/core/registries/ink_event.py` (Registered built-in `REMOVE_ITEM` handler)
  - [MODIFY] `demo_game/assets/shared/inventory/items.yaml` (Removed stale `combinable_with: []` keys)
- [x] **WP2: Inventory UI & InteractionCoordinator Combine Wiring**
  - [MODIFY] `src/pacframework/presentation/ui/inventory_ui.py` (Published `ItemCombinedEvent` when clicking second item while one is selected)
  - [MODIFY] `src/pacframework/presentation/coordinators/interaction_coordinator.py` (Subscribed to `ItemCombinedEvent`, added `handle_item_combination` with `HotspotActionRegistry` dispatch, `action_failed_sound`, and `fallback_combine_item_payload` fallback)
- [x] **WP3: Content Validators & User Documentation**
  - [MODIFY] `src/pacframework/testing/validators_story.py` (Extended `validate_ink_knots` with optional `items_file` to validate `combinations[*].action` Ink knots)
  - [MODIFY] `src/pacframework/testing/validators_advisories.py` (Extended `check_unreferenced_ink_knots` with optional `items_path` to include `combinations[*].action` Ink knots)
  - [MODIFY] `src/pacframework/testing/pytest_plugin.py` (Passed `items_file`/`items_path` and `fallback_combine_item_payload` into Ink knot compliance & advisory checks)
  - [MODIFY] `docs/user/framework/content-author/hotspots-and-inventory.md`, `docs/user/framework/content-author/narrative-and-cutscenes.md`, `docs/user/gamedev/story-and-puzzles.md`
- [x] **WP4: E2E Scenarios, Use Cases, Spec Promotion & Coverage Sync**
  - [MODIFY] `docs/product/specs/fw/FW-NARRATIVE-CUTSCENES.md`, `docs/product/specs/fw/FW-INTERACTION-INVENTORY.md`, `docs/product/specs/fw/FW-UI-HUD.md`, `docs/product/specs/fw/FW-TESTING.md`
  - [MODIFY] `docs/product/usecases/fw/UC-FW-007-hotspots-inventory-and-commands.md`, `docs/product/usecases/fw/UC-FW-008-ink-narrative-and-cutscene-actionlists.md`, `docs/product/usecases/fw/UC-FW-009-ui-hud-modals-and-custom-hooks.md`, `docs/product/usecases/fw/e2e_coverage.yaml`
  - [MODIFY] `docs/user/framework/content-author/hotspots-and-inventory.md` (Added `F-FW-INTERACTION-INVENTORY-007` traceability row)

#### Test Code Changes (New & Modified Tests)
- [x] **WP1 Unit Tests**
  - [MODIFY] `tests/functional/unit/pacframework/core/inventory/test_models.py`
  - [MODIFY] `tests/functional/unit/pacframework/core/inventory/test_inventory_manager.py`
  - [MODIFY] `tests/functional/unit/pacframework/core/engine/test_game_config.py`
  - [MODIFY] `tests/functional/unit/pacframework/core/registries/test_ink_event.py`
- [x] **WP2 Unit Tests**
  - [MODIFY] `tests/functional/unit/pacframework/presentation/ui/test_inventory_ui.py`
  - [MODIFY] `tests/functional/unit/pacframework/presentation/coordinators/test_interaction_coordinator.py`
- [x] **WP3 Unit Tests**
  - [MODIFY] `tests/functional/unit/pacframework/testing/test_validators_story.py`
  - [MODIFY] `tests/functional/unit/pacframework/testing/test_validators_advisories.py`
  - [MODIFY] `tests/functional/unit/pacframework/testing/test_pytest_plugin.py`
- [x] **WP4 E2E Tests**
  - [MODIFY] `tests/functional/e2e/pacframework/test_e2e_fw_interaction_and_inventory.py`
  - [MODIFY] `tests/functional/e2e/pacframework/test_e2e_fw_narrative_and_cutscenes.py`

### 3. Execution Log / Notes
- **WP1 Completed:** Implemented core inventory combination models/lookup, `ItemCombinedEvent`, `fallback_combine_item_payload`, and `REMOVE_ITEM` Ink event handler; synced `docstring_audit_cache.json`. Targeted unit tests (`34 passed`) and `run_qa.py --preflight` passed.
- **WP2 Completed:** Wired `ItemCombinedEvent` publishing in `DefaultInventoryUI` and `handle_item_combination` in `InteractionCoordinator`; synced `docstring_audit_cache.json`. Targeted unit tests (`14 passed`) and `run_qa.py --preflight` passed.
- **WP3 Completed:** Extended `validate_ink_knots`, `check_unreferenced_ink_knots`, and `pytest_plugin.py` for item combination Ink knots and `fallback_combine_item_payload`; updated author/gamedev user docs; synced `docstring_audit_cache.json`. Targeted unit tests (`27 passed`) and `run_qa.py --preflight` passed.
- **WP4 Completed:** Added E2E scenarios for item-on-item UI combining and `REMOVE_ITEM` Ink event, updated `UC-FW-007`/`008`/`009` and `e2e_coverage.yaml`, promoted all 9 tracked spec items to `IMPLEMENTED` / `tested: true`, synced `F-FW-INTERACTION-INVENTORY-004-C-005` hash (`76f69`), and added `@pytest.mark.feature`/`@pytest.mark.constraint` markers. Targeted E2E tests (`5 passed`) and `run_qa.py --preflight` passed.
- **WP5 Independent Audit:** Read-only `research` subagent (`Spec Compliance Auditor`, `a061ad6d-b70c-480b-b2a0-58b2cffb2cd1`) audited all 22 changed source/test files against the 9 Spec Traceability Matrix items and guardrails -> **Verdict: PASS** (zero defects).

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit & E2E Tests:** Targeted unit tests (WP1: 34 passed, WP2: 14 passed, WP3: 27 passed), targeted E2E tests (WP4: 5 passed), and full Pytest suites via `run_qa.py` -> PASS
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py` -> PASS (15/15 checks passed)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================
  SUMMARY (93.10s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.32s)
  [PASS]  Ruff Lint Check (Framework) (0.32s)
  [PASS]  Pyright Type Check (Framework) (45.26s)
  [PASS]  ASE Static Compliance Check (46.43s)
  [PASS]  Pytest Functional (Framework) (58.29s)
  [PASS]  Pytest E2E (Scene Designer) (18.35s)
  [PASS]  Pytest E2E (Framework) (13.91s)
  [PASS]  Pytest Tools (53.69s)
  [PASS]  Pytest Repository Scripts (14.85s)
  [PASS]  Pytest Agent Skills (48.30s)
  [PASS]  Ruff Format Check (Demo Game) (0.21s)
  [PASS]  Ruff Lint Check (Demo Game) (0.22s)
  [PASS]  Pyright Type Check (Demo Game) (6.74s)
  [PASS]  Pytest Functional (Demo Game) (15.19s)
  [PASS]  Pytest Compliance (Demo Game) (11.97s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 4 user turns / 65 agent steps
- **Phases (Tools & Turns):** Prep: 15 tools (2 user turns) | Impl: 155 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 26 calls (before first code edit) | Prep Orient: 15 calls
- **Total Tool Invocations:** 170
- **Top Tools:** `edit_file`: 57 (33.5%), `read_file`: 56 (32.9%), `run_command`: 19 (11.2%), `call_mcp_tool`: 19 (11.2%), `update_focus`: 10 (5.9%)
- **Code Churn:** +1384 / -638 lines (Net: +746, Total: 2022 across 35 files)
- **Read-to-Write Ratio:** 1.90 | **AST-to-View Ratio:** 0.34 | **Targeted Inspection Ratio:** 0.36

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `game_config.py` (4 views): `c:/ieu/projects/pointAndClick/src/pacframework/core/engine/game_config.py`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (4x on 'game_config.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (26 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 Multiple failed commands detected (3 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (9 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- **Pydantic v2 Zero-Positional-Arg Compliance:** Prefer `@model_validator(mode="after")` over `@field_validator` when validating Pydantic v2 models under the repository's zero-positional-argument rule (`PLR0917` / `too-many-positional-arguments`).
- **Synthetic Ink v21 JSON Fixtures (`bink`):** Omit empty `"global decl": []` arrays in synthetic Ink v21 JSON test fixtures (use `[["done", {"#n": "g-0"}], None]`), as an empty `global decl` list triggers a `bladeink` C FFI panic.
- **User-Doc Spec Traceability Ordering (`P-DOC-SPC-008-C-02`):** Add `F-*` traceability rows to `docs/user/` only in or after the WP that promotes the referenced feature to `IMPLEMENTED`.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-329-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

