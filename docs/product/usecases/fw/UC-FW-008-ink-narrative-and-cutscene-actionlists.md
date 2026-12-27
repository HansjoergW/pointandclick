---
id: UC-FW-008
title: Ink Narrative Branching, Choices, Tag Events & Cutscene ActionLists
type: usecase
status: approved
description: "Player triggers an Ink story knot with branching choices and tag events, selects a choice to mutate story state, and plays a declarative Cutscene ActionList while gameplay input is locked."
subsystem: pacframework
category: NARRATIVE_AND_CUTSCENES
actor: Player
tags: [usecase, pacframework, e2e, player, ink, narrative, cutscenes]
traceability:
  test_file: tests/functional/e2e/pacframework/test_e2e_fw_narrative_and_cutscenes.py
  test_marker: UC-FW-008
---

# UC-FW-008: Ink Narrative Branching, Choices, Tag Events & Cutscene ActionLists

## Metadata
- **Category:** `NARRATIVE_AND_CUTSCENES`
- **Subsystem:** `pacframework`
- **Actor:** `Player`
- **Status:** `APPROVED`
- **Spec Coverage SSOT:** Mapped with verified 5-char Spec hashes in `docs/product/usecases/fw/e2e_coverage.yaml`.

---

## 1. Context & Preconditions
- **Initial State / Fixture:** Isolated synthetic sandbox with `scene_primary` cutscenes (`talk_to_npc`, `pickup_item`) and an overlaid synthetic Ink story JSON containing a branching choice knot and `#` tag event if not already present in `main_story.json`.
- **Active Runtime Mode:** Headless `arcade.Window(visible=False)` with `HeadlessAudioDriver`.

---

## 2. Declarative Workflow Steps (Action-State DSL)

### Scenario A: Declarative Cutscene ActionList & Input Locking

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `click_hotspot` | `hotspot_id=npc_character` | Player walks to NPC and triggers `cutscene:talk_to_npc`. |
| 2 | `advance_until` | `is_dialog_active` | Cutscene runner steps through sequential actions while blocking stray walkbox clicks. |
| 3 | `advance_dialog` | Until dialogue completes | Cutscene completes and normal gameplay input unlocks. |

### Scenario B: Ink Branching Choices & Tag Event Dispatch

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `trigger_ink_knot` | Branching choice knot | `DefaultDialogUI` displays dialogue text and selectable choice options. |
| 2 | `choose_dialog_option` | `index=0` | Selected branch executes, `#` tag event dispatches through `InkEventRegistry`, and Ink story state updates. |
| 3 | `trigger_ink_knot` | `remove_collectible_knot` (`REMOVE_ITEM`) | Built-in `REMOVE_ITEM` handler removes `item_collectible`, synchronizes `has_item_collectible = False`, and publishes `ClearSelectedItemRequestedEvent`. |

---

## 3. Boundary & Error Scenarios
- Clicking the walkbox while a Cutscene ActionList or modal Ink dialogue is active does not initiate player movement.
- Selecting an invalid choice index is rejected cleanly without crashing the Ink runner.
