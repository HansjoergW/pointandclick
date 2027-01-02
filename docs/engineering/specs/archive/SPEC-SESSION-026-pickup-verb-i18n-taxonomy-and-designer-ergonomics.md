---
id: SPEC-SESSION-026
title: "Get Verb, Declarative Item Pickup, Canonical i18n Key Taxonomy & Designer Authoring Ergonomics"
type: general
status: completed
created: 2027-01-02
conversation_id: a399335f-f262-4cdc-810f-874c9047a616
target_specs:
  - SPEC-FW-ENGINE-BOOTSTRAP
  - SPEC-FW-INTERACTION-INVENTORY
  - SPEC-FW-UI-HUD
  - SPEC-FW-I18N
  - SPEC-FW-TESTING
  - SPEC-DSN-INSPECTOR
---

# SPEC-SESSION-026: Get Verb, Declarative Item Pickup, Canonical i18n Key Taxonomy & Designer Authoring Ergonomics

## 1. Session Goal
Introduce intuitive item pickup semantics (`get` verb + declarative `pickup:item.<id>[:<i18n_key>]` action prefix + `CursorState.GET`), codify a uniform type-first i18n key taxonomy (`DR-008`: `<type>.<scope>.<object>[.<field>]`) across framework validators and both demo projects (`demo_game/` and `../pac-demo-project/`), and significantly elevate `pacdesigner` authoring ergonomics via a centralized `ProjectSymbolIndex`, a Structured Action Editor (eliminating manual `change_scene:` / `pickup:` / `ink:` string syntax), shared `ConditionLineEdit` autocomplete (`visible_if` / `enabled_if`), pattern-based `name_key` auto-fill, and non-blocking inline validation badges.

## 2. Baseline Context (Current Limitations)
- **No Dedicated `get` Verb or Declarative `pickup:` Action (`SPEC-FW-INTERACTION-INVENTORY`, `SPEC-FW-UI-HUD`):**
  - Item pickups currently reuse `use` with boilerplate Ink knots (`~ has_item_<id> = true`, `# EVENT: ADD_ITEM(item.<id>)`). There is no distinct grab cursor icon or `Get` LMB verb hint, and simple collectibles cannot be validated statically for `DR-006` item/Ink-variable consistency.
- **Inconsistent i18n Key Taxonomy (`SPEC-FW-I18N`, `SPEC-FW-TESTING`):**
  - `ADV-I18N-002` checks `scenes/<scope>.yaml` (`scene.<scope>.*`) and `dialogues/<scope>.yaml` (`dialogue.<scope>.*`), but Scene Bundle `i18n/<lang>.yaml` files have no codified top-level `<type>.<scope>.*` rule, and `demo_game` mixes `scene.<short>.hotspot.<id>.name` with `dialogue.<short>.*`.
- **Error-Prone Raw String Editing in `pacdesigner` (`SPEC-DSN-INSPECTOR`):**
  - Authors must manually type prefixed payloads such as `change_scene:<scene_id>:<entrance_id>` (target entrances are not even discovered by `HotspotActionSuggestionProvider`).
  - `visible_if` / `enabled_if` and `name_key` are plain `QLineEdit` fields with zero autocomplete, no canonical key generator, and no live broken-reference warnings.
  - Project discovery is performed ad-hoc inside `HotspotActionSuggestionProvider` rather than via a cached project-wide symbol index.

## 3. Captured Requirements & Decisions
- **Decision 1 — `get` Verb & `CursorState.GET` (`SPEC-FW-INTERACTION-INVENTORY`, `SPEC-FW-UI-HUD`, `SPEC-FW-ENGINE-BOOTSTRAP`):**
  - Add `get` as a first-class standard interaction verb.
  - In `two_button` mode, Left-Click primary verb priority order is `talk` → `get` → `use` → `walk` (falling back to `look`, then first non-item action key). In `single_click` mode, priority order is `talk` → `get` → `use` → `look` → `walk`.
  - Add `CursorState.GET` (dedicated grab cursor icon + `Get` LMB verb hint in `DefaultCursorUI`) and optional `CursorConfig.get` custom cursor asset entry (`pivot_offset: tuple[int, int]`).
- **Decision 2 — Declarative `pickup:item.<id>[:<i18n_key>]` Prefix (`SPEC-FW-INTERACTION-INVENTORY`, `SPEC-FW-ENGINE-BOOTSTRAP`, `SPEC-FW-TESTING`):**
  - Register a built-in `pickup:` handler in `HotspotActionRegistry` accepting `pickup:item.<id>` or `pickup:item.<id>:<i18n_key>`.
  - Execution adds `item.<id>` via `InventoryManager.add_item`, synchronizes `has_item_<id> = true` in the active Ink story (if loaded), plays optional `AudioConfig.item_pickup_sound` (if configured), and when `:<i18n_key>` is provided, publishes `TriggerDialogRequestedEvent` with the localized string resolved via `LocalizationManager.t(key=...)`.
  - Hard validator `validate_pickup_actions` (`CDE-PCK-001` in `pacframework.testing`) validates every `pickup:item.<id>[:<i18n_key>]` payload across all Scene Bundles (standalone & embedded Hotspots): `item.<id>` must exist in the inventory database, `has_item_<id>` must exist in the compiled Ink story (`DR-006`), and any optional `<i18n_key>` must be included in `collect_referenced_i18n_keys` (`I18N-REF-001`).
- **Decision 3 — Canonical Type-First i18n Key Taxonomy `DR-008` (`domain_rules.md`, `SPEC-FW-I18N`, `SPEC-FW-TESTING`):**
  - Codify `DR-008`: All i18n keys follow `<type>.<scope>.<object>[.<field>]` with `<type>` always first:
    - `hotspot.<scene_id>.<hotspot_id>.<field>` (e.g. `hotspot.room_street.door.name`, `hotspot.room_street.door.look`)
    - `dialogue.<scene_id>.<knot_id>.<line_id>` (or `dialogue.common.<id>` for shared fallbacks)
    - `item.<item_id>.<field>` (e.g. `item.key.name`, `item.key.description`)
    - `scene.<scene_id>.<field>` (e.g. `scene.room_street.title`)
    - `ui.<section>.<key>` (e.g. `ui.inventory.title`)
  - Extend `check_i18n_key_namespace_alignment` (`ADV-I18N-002`) to validate Scene Bundle `i18n/<lang>.yaml` files against allowed `<type>.<scene_id>.*` prefixes (`hotspot.<scene_id>.`, `dialogue.<scene_id>.`, `scene.<scene_id>.`) alongside shared `dialogues/<scope>.yaml` / `scenes/<scope>.yaml`.
  - Migrate all Scene Bundle `i18n/*.yaml`, `scene.yaml`, and `story.ink` references in both `demo_game/` and sibling repository `../pac-demo-project/` to `DR-008`.
- **Decision 4 — `pacdesigner` Authoring Ergonomics — All 5 Pillars (`SPEC-DSN-INSPECTOR`):**
  - **Pillar 1 (`ProjectSymbolIndex`):** Cached project-wide index in `pacdesigner.state` (invalidated on scene save and `DiskChangeWatcher` notifications) discovering Scene Bundles and their `entrances` keys, Inventory Items (`item.<id>`), Ink Knots (`=== knot ===`), Ink `VAR` declarations (`VAR name = ...`) + `has_item_<id>`, Audio asset paths, and i18n keys from scene-local and shared `i18n/` YAML catalogs.
  - **Pillar 2 (Structured Action Editor):** Replace raw payload `QLineEdit` rows in `HotspotPropertiesWidget` with a structured row: **Verb** (including `get` and `use_item_<id>`) + **Action Type** dropdown (`Change Scene`, `Pickup Item`, `Ink Knot`, `Cutscene`, `Audio`, `Custom / Text`) + **Context-Aware Target Controls** (`Change Scene`: Target Scene dropdown + Target Entrance dropdown; `Pickup Item`: Item ID dropdown + optional i18n key field; `Ink Knot`: filterable knot dropdown; `Cutscene`: scene cutscene dropdown; `Audio`: filterable audio dropdown/picker; `Custom / Text`: text/i18n input) serializing transparently to canonical `scene.yaml` strings, plus a 1-click **"+ Add Scene Exit"** preset (`walk` + `Change Scene`).
  - **Pillar 3 (Shared `ConditionLineEdit`):** Reusable condition widget with **`!` (Negate) toggle** + case-insensitive `MatchContains` `QCompleter` populated from `ProjectSymbolIndex` (`VAR` names, `has_item_<id>`, and variables referenced in the active scene), mounted for `visible_if` / `enabled_if` across `HotspotPropertiesWidget`, `DrawingInspector` / `DrawingVisualSection`, `WalkboxInspector`, and cutscene condition fields.
  - **Pillar 4 (Pattern-Based `name_key` Auto-Fill & i18n Completer):** Add a 1-click **Auto-Fill (`⚡`)** button next to `name_key` in `HotspotPropertiesWidget` generating `hotspot.<scene_id>.<hotspot_id>.name` (per `DR-008`), paired with a `QCompleter` backed by `ProjectSymbolIndex` i18n keys.
  - **Pillar 5 (Non-Blocking Inline Validation Badges):** Display inline `⚠️` warning badges with descriptive tooltips next to fields whose referenced target is missing from `ProjectSymbolIndex` (unknown scene/entrance in `change_scene:`, unknown item/i18n key in `pickup:`, unknown Ink knot in `ink:`, undeclared Ink `VAR` in `visible_if`/`enabled_if`, missing i18n key in `name_key`) without blocking editing or saving.

## 4. Planned Implementation Split (Follow-Up Tasks)
- **Task A (Framework & Content Migration):** `get` verb, `CursorState.GET`, `AudioConfig.item_pickup_sound`, `pickup:item.<id>[:<i18n_key>]` handler, `validate_pickup_actions` (`CDE-PCK-001`), `ADV-I18N-002` Scene Bundle alignment, and `DR-008` migration of `demo_game/` and `../pac-demo-project/`.
- **Task B (`pacdesigner` Authoring Ergonomics):** `ProjectSymbolIndex`, Structured Action Editor (with `get`, `Pickup Item`, `Change Scene` Scene+Entrance dropdowns, and "+ Add Scene Exit" preset), shared `ConditionLineEdit`, `name_key` auto-fill (`⚡`) + i18n completer, and non-blocking inline validation badges.

## 5. Progress Log
- **2027-01-02:** Initialized `SPEC-SESSION-026` on branch `docs/spec-session-026-pickup-verb-i18n-taxonomy-and-designer-ergonomics`.
- **2027-01-02:** Locked all 4 core design decisions (`get` verb + `CursorState.GET`, `pickup:item.<id>[:<i18n_key>]` + `item_pickup_sound`, `DR-008` type-first i18n taxonomy across `demo_game` + `../pac-demo-project`, and all 5 `pacdesigner` ergonomics pillars) with user.
- **2027-01-02:** Added `DR-008` to `docs/domain/domain_rules.md` and added 12 `DEFINED` constraints + `F-DSN-INSPECTOR-008` across `FW-ENGINE-BOOTSTRAP.md`, `FW-INTERACTION-INVENTORY.md`, `FW-UI-HUD.md`, `FW-I18N.md`, `FW-TESTING.md`, and `DSN-INSPECTOR.md`.
- **2027-01-02:** Synchronized all 13 SHA-256 hashes via `ase-compliance sync-spec-hashes` and verified `ase-compliance check docs/` with **0 errors**.
- **2027-01-02:** Completed `/review-spec`: refined `pickup:` `DR-003` idempotency (`F-FW-INTERACTION-INVENTORY-003-C-004`), explicit `DR-002` walk-to semantics for `get` (`F-FW-INTERACTION-INVENTORY-008-C-006`), strict `pickup:` syntax checks in `CDE-PCK-001` (`F-FW-TESTING-002-C-010`), smart verb-to-default-type mapping (`get` → `Pickup Item`, `talk` → `Ink Knot`, `look` → `Custom / Text` with `⚡` key auto-fill) and non-destructive preservation of work-in-progress targets (`F-DSN-INSPECTOR-003-C-007`), and `!` negation / `None` trimming semantics in `ConditionLineEdit` (`F-DSN-INSPECTOR-008-C-002`).
- **Next:** Await user confirmation to run `/finalize-spec-session SPEC-SESSION-026` and scaffold follow-up implementation Tasks A and B.
