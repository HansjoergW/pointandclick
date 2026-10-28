---
id: ARC-NARRATIVE-AND-CUTSCENES
title: Narrative And Cutscenes
type: architecture
status: approved
description: Architecture specification for Narrative And Cutscenes.
tags: [architecture, subsystem, narrative, and, cutscenes]
---

# Subsystem: Narrative, Story Runner & Cutscene Sequencer

## 1. Overview & Motivation

> [!NOTE]
> For the declarative structure of scene-bound cutscene definitions, step models, and action catalogs, see Section 6 of the [Scene Data Model Specification](../scene_data_model.md).

Story is the cornerstone of point-and-click adventures. The Narrative Subsystem integrates **branching dialogue trees** (via **Ink / bink**) with **scripted cutscenes**:
- **Story Logic & Flags:** Puzzle progress, inventory prerequisites, and narrative branching are authored in declarative Ink files (`dialogue/*.ink`).
- **Cutscene Sequencer:** Orchestrates cinematic sequences (Character A navigates to B, camera zooms in, dialogue knot begins, camera resets).
- **Decoupled Core:** Narrative execution and cutscene state machines are **100% headless** without any dependencies on concrete graphics frameworks.

```mermaid
graph TD
    subgraph NarrativeSources ["1. Story & Cutscene Data Sources"]
        InkFile["Ink Script (*.ink / *.json)"]
        CutsceneJSON["Cutscene Definition (*Model)"]
    end

    subgraph HeadlessRunners ["2. Headless Story Runner (core/narrative/)"]
        InkRunner["InkRunner (bink Wrapper, State, Choices)"]
        CutsceneRunner["CutsceneRunner (Step-by-Step State Machine)"]
    end

    subgraph PresentationSection ["3. Presentation & View (presentation/ui/)"]
        DialogUI["DefaultDialogUI (Arcade Section, Choices, Text)"]
        View["PACGameplayView (Camera Zoom & Interface)"]
    end

    InkFile --> InkRunner
    CutsceneJSON --> CutsceneRunner
    InkRunner --> DialogUI
    CutsceneRunner --> InkRunner
    CutsceneRunner --> View
```

---

## 2. Cutscene Steps & State Machine (`CutsceneRunner`)

Cutscenes are defined as an ordered list of declarative steps (`CutsceneStep*Model`):

```mermaid
sequenceDiagram
    autonumber
    participant CR as CutsceneRunner
    participant Cam as CameraController
    participant Char as Player / NPC Entity
    participant Ink as InkRunner
    participant UI as DialogUI

    Note over CR: Start cutscene sequence
    CR->>Cam: CutsceneStepCameraZoom(target="npc_guard", zoom=1.5, duration=1.0)
    Note over Cam: Camera smoothly zooms toward NPC...
    CR->>Char: CutsceneStepWalkTo(entity_id="player", target=(200, 100))
    Note over Char: Player moves toward NPC...
    CR->>Char: CutsceneStepFaceEntity(direction="right")
    CR->>Ink: CutsceneStepStartDialog(knot="ink:guard_interrogation")
    Ink->>UI: Render dialogue text & response choices
    Note over UI: Player selects dialogue choice...
    UI-->>Ink: Choice confirmed
    Ink-->>CR: Dialogue completed
    CR->>Cam: CutsceneStepCameraReset(duration=0.8)
    Note over CR: Cutscene finished -> Return control to player
```

### Supported Cutscene Step Types:

| Step Model | Parameters | Action |
| :--- | :--- | :--- |
| **`CutsceneStepWalkTo`** | `entity_id`, `position`, `target_entity_id`, `offset` | Directs an entity to an absolute coordinate or relative offset from another entity. |
| **`CutsceneStepFaceEntity`** | `entity_id`, `direction` | Rotates an entity toward a cardinal direction (`left`, `right`, `up`, `down`). |
| **`CutsceneStepPauseEntity`** | `entity_id` | Pauses autonomous movement or background patrols for an NPC. |
| **`CutsceneStepResumeEntity`** | `entity_id` | Resumes paused entity movement. |
| **`CutsceneStepCameraZoom`** | `zoom`, `duration`, `target_entity_id` | Executes smooth camera tracking and zoom toward a target. |
| **`CutsceneStepCameraReset`** | `duration` | Smoothly resets camera zoom to default framing. |
| **`CutsceneStepStartDialog`** | `dialog`, `speaker` | Initiates dialogue lines or evaluates an Ink knot (`ink:knot_name`). |

---

## 3. Layer Mapping

| Layer | Module | Class | Responsibility |
| :--- | :--- | :--- | :--- |
| **Core** | `core/narrative/ink_runner.py` | `InkRunner` | Encapsulates the Ink narrative story engine, state variables, and branching. |
| **Core** | `core/narrative/cutscenes/models.py` | `CutsceneModel`, `CutsceneStep*Model` | Pydantic schemas for cutscene actions and sequences. |
| **Core** | `core/narrative/cutscene_runner.py` | `CutsceneRunner` | State machine orchestrating synchronous and asynchronous step execution. |
| **Presentation** | `presentation/coordinators/narrative_coordinator.py` | `NarrativeCoordinator` | Orchestrates dialogue evaluation, event splitting (immediate vs. deferred scene changes), and localization. |
| **Presentation** | `presentation/ui/dialog_ui.py` | `DefaultDialogUI` | UI overlay for dialogue textboxes, word-wrapping, and choice buttons. |
| **Editor** | `editor/timeline/` | `CutsceneTimelineView` | (Future) Visual timeline editor for cutscene sequencing. |
