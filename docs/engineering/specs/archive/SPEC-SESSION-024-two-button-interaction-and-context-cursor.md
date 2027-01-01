---
id: SPEC-SESSION-024
title: "Two-Button Interaction Mode & Context-Aware Hover Cursor"
type: general
status: completed
created: 2027-01-01
conversation_id: acbd5a64-9ba5-449e-a02f-b6709edec31a
target_specs:
  - SPEC-FW-ENGINE-BOOTSTRAP
  - SPEC-FW-INTERACTION-INVENTORY
  - SPEC-FW-UI-HUD
  - SPEC-FW-TESTING
---

# SPEC-SESSION-024: Two-Button Interaction Mode & Context-Aware Hover Cursor

## 1. Session Goal
Specify Two-Button Point & Click interaction mode (Left-Click primary action / Right-Click examine `look`), explicit verb dispatch on `HotspotClickedEvent`, context-aware hover cursor and hotspot tooltip feedback, and related configuration across `SPEC-FW-ENGINE-BOOTSTRAP`, `SPEC-FW-INTERACTION-INVENTORY`, and `SPEC-FW-UI-HUD`.

## 2. Baseline Context (Current Limitations)
- **Hotspot Action Resolution (`SPEC-FW-INTERACTION-INVENTORY`, `F-FW-INTERACTION-INVENTORY-003-C-001`):**
  - `HotspotModel.actions` already maps verb keys (`talk`, `use`, `look`, `walk`, plus `use_item_*`) to action payloads, and serves as the unified interaction contract for static polygons, entity-attached hotspots, and embedded scenery hotspots.
  - However, `InteractionCoordinator.resolve_hotspot_action_payload` always auto-selects the first present verb in fixed priority order (`talk`, `use`, `look`, `walk`), making secondary verbs (e.g., `look` on an object that also has `use` or `talk`) unreachable by players.
- **Click & Hover Handling (`SceneSection`, `SceneInteractionHandler`):**
  - `SceneSection.on_mouse_press` currently routes clicks without distinguishing left vs. right mouse button verbs, and `HotspotClickedEvent` carries no explicit `verb` field.
  - No hover hotspot detection, context-aware cursor rendering, or world hotspot hover tooltip exists in `PACGameplayView` / `PriorityUIManager`.
- **Configuration (`PACGameConfig` / `GameplayConfig`):**
  - No `interaction_mode`, `walk_to_on_look`, `fallback_look_payload`, or cursor appearance configuration exists.

## 3. Captured Requirements & Decisions
- **Configuration (`SPEC-FW-ENGINE-BOOTSTRAP`, `F-FW-ENGINE-BOOTSTRAP-001-C-006`):**
  - `GameplayConfig` adds:
    - `interaction_mode: Literal["single_click", "two_button"] = "two_button"` (future-proof enum for optional `verb_coin` later).
    - `walk_to_on_look: bool = False` (Right-Click `look` executes immediately without walking by default).
    - `fallback_look_payload: str | None = None` (optional fallback narrative payload when a Hotspot has no `look` action).
  - `PACGameConfig` composes an optional `cursor` (`CursorConfig`) sub-configuration:
    - `enabled: bool = True`, `show_hover_tooltip: bool = True`, `show_verb_hints: bool = True`.
    - Optional per-verb custom cursor image paths under `assets_dir` (`default`, `walk`, `look`, `use`, `talk`, `exit`) with hotspot offset coordinates.
- **Two-Button Mode & Explicit Verb Dispatch (`SPEC-FW-INTERACTION-INVENTORY`, `F-FW-INTERACTION-INVENTORY-008`):**
  - `HotspotClickedEvent` gains optional `verb: str | None = None`; when provided (and no Inventory Item is selected), `InteractionCoordinator` resolves `hotspot.actions.get(verb)` directly, falling back to `GameplayConfig.fallback_look_payload` (or no-op if `None`) when `verb == "look"` is absent.
  - **LMB in `two_button` mode:** Resolves primary verb (`talk` → `use` → `walk`, falling back to `look` only if no higher-priority verb is declared, or first non-item action key) when no item is selected; applies the selected Inventory Item when active.
  - **RMB in `two_button` mode:** Deselects active Inventory Item if one is selected (`ClearSelectedItemRequestedEvent`, no hotspot action); otherwise dispatches `verb="look"` on the clicked Hotspot (respecting `GameplayConfig.walk_to_on_look`, default `False`).
  - **`single_click` mode:** Preserves legacy priority auto-resolution (`verb=None`) on LMB and RMB deselect-only behavior.
  - **Inventory Item Examine (RMB):** Right-clicking an owned Inventory Item in `DefaultInventoryUI` while no item is selected publishes `ItemExaminedEvent(item_id=...)`; `InteractionCoordinator` dispatches optional `ItemModel.look_action` via `HotspotActionRegistry` (`speaker_name=None`) or shows localized `ItemModel.description` via `TriggerDialogRequestedEvent` (falling back to `fallback_look_payload` if empty).
- **Context-Aware Hover Cursor & World Tooltip (`SPEC-FW-UI-HUD`, `F-FW-UI-HUD-008`):**
  - `PACGameplayView` / `SceneSection` resolves the topmost active `HotspotModel` on mouse motion (paused during modals/dialogue) and derives cursor state (`default`, `walk`, `look`, `use`, `talk`, `exit`, `item`).
  - `DefaultCursorUI` (`CursorUIProtocol`, top visual priority in `PriorityUIManager`) renders custom `CursorConfig` textures (with hotspot offset) or built-in programmatic vector fallback icons, plus the selected Inventory Item icon attached to the pointer, hiding the OS cursor over the gameplay canvas while active.
  - When `show_hover_tooltip` is `True`, renders a viewport-clamped hover tooltip showing localized Hotspot `name` (`name_key` → `name`) or `"Use <Item> on <Hotspot>"`, with optional compact LMB/RMB verb hints when `show_verb_hints` is `True` in `two_button` mode.
  - Replaceable via `CursorUIProtocol` in `UIContainer` / `GameUIBuilder`.

## 4. Architecture & Documentation Impact Checklist (For Follow-Up Implementation Task)
- `src/pacframework/core/engine/game_config.py` — add `CursorConfig` (`PACGameConfig.cursor`) and `GameplayConfig.interaction_mode`, `walk_to_on_look`, `fallback_look_payload`.
- `src/pacframework/core/events/interaction.py` & `inventory.py` — add `verb: str | None = None` to `HotspotClickedEvent` and new `ItemExaminedEvent(item_id=...)`.
- `src/pacframework/core/inventory/models.py` — add optional `ItemModel.look_action: str | None = None`.
- `src/pacframework/presentation/interactions/scene_interaction_handler.py` & `src/pacframework/presentation/ui/scene_section.py` — handle LMB/RMB button routing, `walk_to_on_look`, and hover hotspot tracking on `on_mouse_motion`.
- `src/pacframework/presentation/coordinators/interaction_coordinator.py` — explicit `verb` resolution, `fallback_look_payload`, and `ItemExaminedEvent` handler.
- `src/pacframework/presentation/ui/inventory_ui.py` — emit `ItemExaminedEvent` on RMB over an item when no item is selected.
- `src/pacframework/presentation/ui/protocols.py` & new `cursor_ui.py` — `CursorUIProtocol` + `DefaultCursorUI` (custom texture / vector fallback cursor, held item icon, viewport-clamped hover tooltip + LMB/RMB hints), wired via `GameUIBuilder` / `UIContainer` / `PACGameplayView`.
- `docs/user/framework/` — document `interaction_mode`, `walk_to_on_look`, `fallback_look_payload`, `cursor` config, and `ItemModel.look_action`.
- `src/pacframework/testing/validators_story.py` & `validators_advisories.py` — include `ink:<knot>` payloads from `ItemModel.look_action` and `GameplayConfig.fallback_look_payload` (`F-FW-TESTING-002-C-009`).

## 5. Progress Log
- **2027-01-01:** Initialized `SPEC-SESSION-024` on branch `docs/spec-session-024-two-button-interaction-and-context-cursor`.
- **2027-01-01:** Locked Two-Button interaction semantics, `walk_to_on_look`, context-aware cursor + hover tooltip, and Inventory RMB examine decisions with user.
- **2027-01-01:** Updated `FW-ENGINE-BOOTSTRAP.md` (`F-FW-ENGINE-BOOTSTRAP-001-C-006`), `FW-INTERACTION-INVENTORY.md` (`F-FW-INTERACTION-INVENTORY-008`), and `FW-UI-HUD.md` (`F-FW-UI-HUD-008`), synchronized SHA-256 hashes, and verified via `pytest -m spec_compliance`.
- **2027-01-01:** Completed `/review-spec`: aligned `DR-002` in `docs/domain/domain_rules.md`, renamed cursor offset to integer `pivot_offset` (`DR-007`), defined deterministic `exit` vs. `walk` cursor mapping and cutscene hover/tooltip suppression (`cutscene_runner.is_active()`), clarified `Scene Debug View` (`DR-005`) cursor persistence, updated `In Scope` headers, added `F-FW-TESTING-002-C-009` to `FW-TESTING.md`, and re-synced hashes with 0 compliance errors.
- **Next:** Finalize and archive via `/finalize-spec-session SPEC-SESSION-024`.
