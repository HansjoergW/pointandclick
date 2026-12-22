---
id: ARC-SCENE-DESIGNER-INSPECTOR
title: Scene Designer Property Inspector Architecture
type: architecture
status: approved
description: Architectural specification for the pacdesigner context-sensitive property inspector, extensible component section registry, and metadata-driven attribute rendering.
tags: [architecture, subsystem, designer, pacdesigner, inspector, components, registry, metadata]
---

# Scene Designer Property Inspector Architecture

## 1. Overview & Core Principles

The Scene Designer Property Inspector provides a context-sensitive editing surface for all elements within a scene definition. Its primary architectural goals are:
- **Clean Separation of Concerns:** Core engine data models under `src/pacframework/` remain 100% agnostic of Qt6, UI widgets, and presentation layouts.
- **Extensible & Pluggable Registry:** Inspecting an entity is not a hardcoded monolith with branching `isinstance` checks; it is assembled dynamically via an extensible section registry.
- **Single Source of Truth & Zero Context Loss:** Selecting a composite entity (or any of its component subnodes in the scene tree) mounts the full unified inspector for that entity, using focus anchors to scroll to the target section.
- **Atomic Undo Integration:** All property mutations dispatch discrete, atomic commands (`QUndoCommand`) via `DocumentContext.undo_stack`.

```
+-----------------------------------------------------------------------------------+
|                              DocumentContext Selection                            |
|             (e.g. Scenery Drawing, Hotspot, Walkbox, Environment, Player)         |
+-----------------------------------------------------------------------------------+
                                         │
                                         ▼
+-----------------------------------------------------------------------------------+
|                                  InspectorPanel                                   |
|                        (Context-Sensitive Form Container)                         |
+-----------------------------------------------------------------------------------+
        │                      │                     │                    │
        ▼                      ▼                     ▼                    ▼
+----------------+    +------------------+    +----------------+    +----------------+
| Environment-   |    | Player & Nav-    |    | Walkbox / Area |    | Unified        |
| Inspector      |    | Inspector        |    | Inspector      |    | DrawingInspector|
+----------------+    +------------------+    +----------------+    +----------------+
| Background/FG  |    | Start position   |    | Polygon table  |    | (Composite     |
| Audio channels |    | Scaling planes   |    | Vertex spinbox |    | Entity Cards)  |
| Asset pickers  |    | Entrances table  |    | In-place sync  |    +----------------+
+----------------+    +------------------+    +----------------+            │
                                                                            ▼
                                                +-----------------------------------+
                                                |  EntityInspectorSectionRegistry   |
                                                |  - Identity Section               |
                                                |  - Visual Section (Asset/Drawbox) |
                                                |  - Movement Section (Patrol, etc.)|
                                                |  - Hotspot Section (Verbs/Name)   |
                                                |  - Obstacle Section (Depth/Width) |
                                                |  - Sibling UI / Schema Fallback   |
                                                +-----------------------------------+
```

---

## 2. The Generic Component Inspector Pattern

### 2.1 The Component Section Protocol
Every collapsible card inside the composite entity inspector implements `EntityComponentInspectorProtocol`:

```python
class EntityComponentInspectorProtocol(Protocol):
    """Protocol for component inspector sub-widgets in the entity inspector."""

    def refresh(self, entity_model: Any) -> None:
        """Synchronize inputs with active entity model state."""
        ...

    def get_aspect_name(self) -> str:
        """Return the unique aspect name (e.g. 'identity', 'visual', 'movement', 'hotspot', 'obstacle')."""
        ...

    def is_applicable(self, entity_model: Any) -> bool:
        """Determine whether this section is valid for the given entity model."""
        ...
```

### 2.2 Sibling UI Metadata & Inspector Attribute Types
When an entity or component model contains attributes whose UI presentation cannot be inferred from standard Python types (for example, differentiating a generic `str` from an asset path restricted to `assets/audio/`), the presentation is guided by UI metadata:

1. **Approach A (Pydantic Schema Extra):**
   ```python
   image_path: str = Field(
       ...,
       json_schema_extra={"inspector_type": "asset_picker", "scope": "backgrounds"}
   )
   ```
2. **Approach B (Sibling UI Descriptor Class):**
   ```python
   class AudioConfigUIMeta:
       volume = InspectorAttributeType.Slider(min_val=0.0, max_val=1.0, step=0.05)
       file = InspectorAttributeType.AssetPicker(scope="assets/audio/", preview="audio")
   ```
3. **Automated Generic Schema Fallback:**
   For custom or third-party components without dedicated hand-crafted Qt sections, the `GenericSchemaSection` dynamically queries the model's fields and sibling metadata to build standard Qt inputs (spinboxes, toggles, asset pickers) automatically.

---

## 3. High-Priority Architecture Questions for Task Definition

Before and during task implementation, the following architectural details must be addressed:

| Item | Question / Decision Area | Options / Recommended Approach |
| :--- | :--- | :--- |
| **Q1** | **Sibling UI Metadata vs. Model Schema Extra** | Should UI hints reside in `pacdesigner` as sibling descriptor classes (`DrawingUIMeta`) or in `pacframework` Pydantic models via `json_schema_extra`? *(Recommended: Sibling classes in `pacdesigner` to maintain 100% decoupling of engine models from GUI).* |
| **Q2** | **Audio Auditioning Technology** | How is audio pre-played inside Qt6? *(Options: `QMediaPlayer` / `QAudioOutput` vs. Python `arcade.Sound` vs. lightweight `wave`/native backend. Recommended: `QMediaPlayer` in PySide6 to avoid display/window loop requirements of Arcade).* |
| **Q3** | **Asset Thumbnail Caching** | How are thumbnails cached for the asset picker grid? *(Recommended: Dedicated `ThumbnailCache` producing `QPixmap` scaled asynchronously or lazily on viewport reveal).* |
| **Q4** | **Focus Anchor Scroll Animation** | How does tree selection trigger subnode focus? *(Recommended: `InspectorPanel.focus_section(aspect_name)` scrolls the `QScrollArea` to ensure widget visibility and triggers a 300ms CSS border-glow animation).* |
| **Q5** | **Dynamic Component Attachment Lifecycle** | What command is dispatched when clicking `[+ Add Movement]`? *(Recommended: `AttachEntityComponentCommand(drawing_id, component_type, default_data)` executed on `QUndoCommand` stack).* |

---

## 4. Object-Sheet Manifest Integration (`ScopedAssetPicker` & `DrawingVisualSection`)

- **`ScopedAssetPicker` (`assets/objects/`):** Scans both standalone image files and `Object-Sheet Manifest` YAML files (`*.yaml`/`*.yml`), expanding valid manifests inline into cropped object tiles searchable by `object_id` and `sheet_id`, suppressing backing sheet PNGs from standalone tiles, skipping malformed YAMLs with a logged warning, pre-selecting `(asset_path, object_id)`, and returning a typed `AssetSelection(asset_path, object_id)`.
- **`DrawingVisualSection` & `UpdateDrawingAssetCommand`:** Displays both `image` and optional `object_id`, computes aspect ratio from the cropped region dimensions via `resolve_object_sheet_region`, and commits `(image, object_id)` transitions (including clearing `object_id` when switching to a standalone image) atomically via `UpdateDrawingAssetCommand` on the `QUndoStack`.
