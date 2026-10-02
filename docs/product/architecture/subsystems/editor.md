---
id: ARC-EDITOR-SUBSYSTEM
title: Editor Subsystem
type: architecture
status: approved
description: Architecture specification for the PACFramework Authoring Tools and Visual Scene Editor subsystem.
tags: [architecture, subsystem, editor, scene-editor, arcade, tooling]
---

# Subsystem: PACFramework Authoring Tools & Visual Scene Editor

## 1. Overview & Purpose

The **PACFramework Editor Subsystem** (`pacframework.editor`) provides native visual tooling for point-and-click adventure game developers. It enables visual editing of scenes, walkbox navigation polygons, hotspots, entrances, and asset placement directly on top of the Arcade rendering canvas.

### Core Architectural Goals:
1. **Zero Runtime Footprint:** The editor is an authoring-time tool. Runtime engine components (`core`, `presentation`, `rendering`, `testing`) and standalone game projects (`demo_game`) must never depend on or import from `pacframework.editor`.
2. **Deterministic Data Serialization:** The editor reads and writes standard scene YAML files (`.scene.yaml`), maintaining formatting contracts (e.g. compact flow sequences `[<x>, <y>]` for 2D coordinates) without data loss or corruption.
3. **Decoupled Internal Architecture:** Internal editor layers strictly flow inward (`views -> canvas, ui, state`; `canvas -> state`; `ui -> state`; `state -> framework domain models`).

---

## 2. Package & Layer Architecture

The editor subsystem resides under `src/pacframework/editor/`.

```mermaid
graph TD
    CLI["pacframework.cli (pac editor scene)"] --> Views["pacframework.editor.views (SceneEditorView)"]

    subgraph Editor_Subsystem ["pacframework.editor"]
        Views --> Canvas["editor.canvas (EditorCamera, Overlays)"]
        Views --> Gizmos["editor.canvas.gizmos (WalkboxGizmo, HotspotGizmo)"]
        Views --> State["editor.state (EditorContext, YAMLSerializer)"]
        Canvas --> State
        Gizmos --> State
    end

    subgraph Engine_Core ["pacframework Engine Core & Rendering"]
        State --> SceneModels["core.models.scene (SceneModel, etc.)"]
        Canvas --> ArcadePrimitives["Arcade Graphics & Math Primitives"]
    end
```

### Module Responsibilities:
- **`pacframework.editor.views`:** Top-level Arcade `View` implementations hosting canvas rendering, event loops, toolbars, and status overlays.
- **`pacframework.editor.canvas`:** Viewport camera (`EditorCamera`), canvas grid overlays, coordinate transformation logic (world <-> screen), and hit-testing infrastructure.
- **`pacframework.editor.canvas.gizmos`:** Interactive visual manipulation handles for walkbox polygons, hotspot boundaries, entrance markers, and anchor points.
- **`pacframework.editor.state`:** Editor state management (`EditorContext`), undo/redo actions, selection models, and scene file serialization (`YAMLSerializer`).

---

## 3. Dependency Guardrails & Compliance

- **Rule ARC-LAY-015:** No package outside `pacframework.cli` is permitted to import `pacframework.editor`.
- **AST Compliance:** Enforced via `tests/compliance/architecture/test_layers_dependencies.py::test_editor_layer_isolation`.
