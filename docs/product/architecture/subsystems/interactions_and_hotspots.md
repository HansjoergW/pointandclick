---
id: ARC-INTERACTIONS-AND-HOTSPOTS
title: Interactions And Hotspots
type: architecture
status: approved
description: Architecture specification for Interactions And Hotspots.
tags: [architecture, subsystem, interactions, and, hotspots]
---

# Subsystem: Interactions, Hotspots & Action Dispatching

## 1. Overview & Motivation

> [!NOTE]
> For the declarative structure of `HotspotModel`, embedded entity hotspots, and the 3-pillar taxonomy, see the canonical [Scene Data Model Specification](../scene_data_model.md) and [ADR-013](../adr/ADR-013-embedded-hotspots-on-scenery-drawings.md).

The **Interactions & Hotspots Subsystem** forms the core of point-and-click gameplay feel:
- **Hotspots:** Interactive screen regions (e.g. doors, chests, characters) highlighted by mouse hover (`HotspotModel`).
- **Entrances:** Explicit entry points for scene transitions specifying target coordinates and facing direction (`EntranceModel`).
- **Action Dispatching:** Coordinated action pipeline: clicking a hotspot causes the character to navigate to the `walk_to_point`, turn to the designated `facing_direction`, and execute the target action (dialogue, cutscene, item pickup, or room change).
- **Item-on-Hotspot:** Combining inventory items with world objects (e.g. using a key on a locked door).

```mermaid
graph TD
    subgraph CoreModels ["1. Declarative Pydantic Models (core/interactions/models.py)"]
        Hotspot["HotspotModel (Polygon, Actions, Cursor, WalkToPoint)"]
        Entrance["EntranceModel (ID, Position, Direction)"]
    end

    subgraph CoreLogic ["2. Headless Interaction Logic (core/scene/ & core/interactions/)"]
        Detector["Point-In-Polygon Detection"]
        Dispatcher["Action Dispatcher & State Evaluator"]
        Condition["Condition Evaluator (visible_if / active_if)"]
    end

    subgraph PresentationLayer ["3. UI & Feedback (presentation/)"]
        Cursor["Context Cursor (Look, Talk, Use, Exit)"]
        Tooltip["Tooltip / Hover Name Banner"]
        SceneSection["SceneSection Input Handler"]
    end

    Hotspot --> Detector
    Entrance --> Dispatcher
    Detector --> Dispatcher
    Condition --> Dispatcher
    Dispatcher --> Cursor
    Dispatcher --> Tooltip
    SceneSection --> Dispatcher
```

---

## 2. Interaction Pipeline (Walk-To & Trigger Flow)

```mermaid
sequenceDiagram
    autonumber
    actor Player as Player
    participant UI as SceneSection (Input)
    participant SM as SceneManager
    participant PF as Pathfinder
    participant Char as PlayerCharacterEntity
    participant EB as EventBus
    participant NC as NarrativeCoordinator

    Player->>UI: Mouse click on hotspot "old_chest"
    UI->>SM: on_hotspot_clicked(hotspot_id)
    SM->>SM: Check preconditions (visible_if, enabled)
    alt Hotspot defines walk_to_point
        SM->>PF: Find path from player to hotspot.walk_to_point
        PF-->>Char: Navigate along path
        Note over Char: Character walks to destination...
        Char-->>SM: Destination reached (on_destination_reached)
    end
    SM->>Char: Turn character to hotspot.facing_direction
    SM->>EB: Publish TriggerDialogRequestedEvent / SceneChangeRequestedEvent
    EB-->>NC: NarrativeCoordinator evaluates Ink dialogue
    NC-->>UI: Display dialogue / run story knot
```

---

## 3. Dynamic Hotspot States (`visible_if` & `actions`)

Hotspots react dynamically to narrative state flags:
- **`visible_if`:** The hotspot is visible and interactive only when its expression evaluates to true (e.g. `has_torch == true`).
- **Context Actions (`actions`):**
  - `look_at`: Descriptive dialogue or inspection text (publishes `TriggerDialogRequestedEvent`).
  - `interact` / `use`: Direct interaction (e.g. opening a container).
  - `use_item_<item_id>`: Specific reaction when dragging an inventory item onto the hotspot.
  - `talk_to`: Initiates a dialogue knot (publishes `TriggerDialogRequestedEvent`).
  - `change_scene`: Executes a room transition via an entrance (publishes `SceneChangeRequestedEvent`).

---

## 4. Layer Mapping

| Layer | Module | Class | Responsibility |
| :--- | :--- | :--- | :--- |
| **Core** | `core/interactions/models.py` | `HotspotModel`, `EntranceModel` | Pydantic data schemas for hotspot geometry, actions, and entrance targets. |
| **Core** | `core/scene/scene_manager.py` | `SceneManager`, `evaluate_condition` | Evaluates click events, conditions, and action dispatching. |
| **Presentation** | `presentation/ui/scene_section.py` | `SceneSection` | Detects mouse hover over hotspots and dispatches to the SceneManager. |
| **Presentation** | `presentation/views/gameplay_view.py` | `PACGameplayView` | Updates contextual mouse cursor icons and tooltip banners. |
| **Debug** | `debug/hotspot_overlay.py` | `HotspotDebugOverlay` | Diagnostic rendering of hotspot polygons and walk-to points. |
| **Editor** | `editor/gizmos/hotspot_gizmo.py` | `HotspotPolygonGizmo` | Interactive dragging and polygon editing for hotspots in scene editors. |

---

## 5. Two-Button Interaction Mode & Inventory Item Examine

- **`two_button` Mode (Default):**
  - **Left-Click (LMB):** Resolves the primary non-item verb via `resolve_primary_verb(hotspot=...)` (`talk` → `use` → `walk` → `look` fallback → first remaining non-item key) when no Inventory Item is active, or applies the active Inventory Item (`verb=None`).
  - **Right-Click (RMB):** Clears an active Inventory Item (`ClearSelectedItemRequestedEvent`) without triggering any Hotspot action; when no item is selected, dispatches `HotspotClickedEvent(verb="look")` immediately without walking when `walk_to_on_look=False` (or walks first when `True`).
- **`single_click` Mode:** Preserves legacy priority auto-resolution (`verb=None`) on LMB and RMB deselect-only behavior.
- **Explicit Verb Resolution:** `InteractionCoordinator.resolve_hotspot_action_payload(..., verb=...)` looks up `hotspot.actions.get(verb)` directly, falling back to `GameplayConfig.fallback_look_payload` when `verb == "look"` is absent.
- **Inventory Item Examine:** Right-clicking an Inventory Item in `DefaultInventoryUI` with no active selection publishes `ItemExaminedEvent(item_id=...)`; `InteractionCoordinator.handle_item_examined` dispatches `ItemModel.look_action`, localized `ItemModel.description`, or `fallback_look_payload`.
