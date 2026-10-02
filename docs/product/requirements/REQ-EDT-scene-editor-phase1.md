---
id: REQ-SCENE-EDITOR-PHASE1
title: "Technical Requirements: Visual Scene Editor (Phase 1 MVP)"
type: requirement
status: approved
description: Technical requirements specification for the Visual Scene Editor Phase 1 MVP, covering CLI launcher, package isolation, viewport canvas, walkbox and hotspot gizmos, and YAML serialization.
tags: [requirement, technical, editor, scene-editor, arcade, gizmos, walkbox, hotspots, cli]
prefix: REQ-EDT
---

# Technical Requirements: Visual Scene Editor (Phase 1 MVP)

## Metadata
- **Status:** APPROVED
- **Category:** TECHNICAL & FUNCTIONAL
- **References:**
  - Concept & Roadmap: [docs/IdeasGathering/scene_editor_and_sprite_creator_concept.md](../../IdeasGathering/scene_editor_and_sprite_creator_concept.md)
  - Domain Glossary: [docs/domain/glossary.md](../../domain/glossary.md)
  - Domain Rules: [docs/domain/domain_rules.md](../../domain/domain_rules.md) (`DR-004`, `DR-005`)
  - Subsystem Specification: [docs/product/architecture/subsystems/editor.md](../architecture/subsystems/editor.md)

---

## REQ-EDT-001: CLI Launcher and Dedicated Editor Window
* **Status:** Approved
* **Type:** Functional
* **References:** `DOC-SCENE-EDITOR-ECOSYSTEM`, `DR-004`
* **Technical Description:**
  The PACFramework CLI (`pac`) must provide a command group `pac editor` with the subcommand `scene <path>`. Executing `pac editor scene [SCENE_PATH]` must launch a dedicated Arcade window (`PAC Scene Editor - <Scene ID>`) with a standard desktop resolution (default 1280x720) and host the `SceneEditorView`. If `<path>` is provided, the editor loads and parses the target YAML scene file; if omitted or pointing to a new file, an empty default scene structure is initialized.
* **Technical Acceptance Criteria:**
  * [x] AC-1: CLI command `pac editor scene <scene_path>` is registered and executable via both `pac` console script and `python -m pacframework.cli`.
  * [x] AC-2: Command initializes a dedicated `arcade.Window` with title `PAC Scene Editor - <scene_id>` and sets `SceneEditorView` as the active view.
  * [x] AC-3: Loading a valid scene YAML loads the background image, foreground image, walkbox polygon, entrances, and hotspots into the editor context.
  * [x] AC-4: Non-existent files prompt creating a new scene template with valid default metadata.

---

## REQ-EDT-002: Architectural Layer Isolation & AST Compliance Gate
* **Status:** Approved
* **Type:** Technical / Compliance
* **References:** `DOC-SCENE-EDITOR-ECOSYSTEM`, `DR-004`
* **Technical Description:**
  All editor components must reside in the dedicated top-level package `src/pacframework/editor/`. To guarantee zero runtime footprint or coupling for production games, no existing framework layer (`core`, `presentation`, `rendering`, `testing`) and no game implementation (`demo_game`) is permitted to import from `pacframework.editor`. The only permitted consumer is `pacframework.cli`. This boundary must be enforced by an automated static AST compliance test.
* **Technical Acceptance Criteria:**
  * [x] AC-1: All editor code resides strictly inside `src/pacframework/editor/` subpackages (`views/`, `canvas/`, `canvas/gizmos/`, `canvas/overlays/`, `canvas/interaction/`, `ui/`, `state/`).
  * [x] AC-2: AST compliance test `test_editor_layer_isolation` in `tests/compliance/architecture/test_layers_dependencies.py` asserts that zero files under `src/pacframework/core/`, `src/pacframework/presentation/`, `src/pacframework/rendering/`, `src/pacframework/testing/`, or `demo_game/` contain imports starting with `pacframework.editor`.
  * [x] AC-3: Inside `src/pacframework/editor/`, subpackage dependencies strictly flow inward: `views -> canvas, ui, state`; `canvas -> state`; `ui -> state`; `state` has zero imports of `views`, `canvas`, or `ui`.

---

## REQ-EDT-003: Interactive Viewport Canvas & Camera Navigation
* **Status:** Approved
* **Type:** Functional
* **References:** `DOC-SCENE-EDITOR-ECOSYSTEM`
* **Technical Description:**
  The editor viewport must render the scene graphics (background and parallax layers) using Arcade drawing primitives. The `EditorCamera` component must manage world-to-screen and screen-to-world coordinate transformations, allowing panning (via middle mouse drag or Space + left click) and zooming (via mouse scroll wheel centered on cursor position).
* **Technical Acceptance Criteria:**
  * [x] AC-1: Viewport accurately displays the background texture at scene coordinates `(0, 0)`.
  * [x] AC-2: Panning translates the canvas position smoothly without distortion.
  * [x] AC-3: Zooming with the mouse wheel scales the viewport between `0.25x` and `4.0x` centered on the current mouse position.
  * [x] AC-4: The status bar displays both the current screen coordinate `(x, y)` and transformed scene/world coordinate `(world_x, world_y)` in real-time.

---

## REQ-EDT-004: Interactive Walkbox Gizmo
* **Status:** Approved
* **Type:** Functional
* **References:** `DOC-SCENE-EDITOR-ECOSYSTEM`, `DR-001`
* **Technical Description:**
  The `WalkboxGizmo` renders the scene's walkable area polygon (`player.walkbox`) as an outlined polygon with distinct circular vertex handles. Developers can click and drag vertex handles to reshape the walkbox, click along polygon edges to insert new vertices, and delete selected vertices via keyboard shortcut (`Delete` or `Backspace`).
* **Technical Acceptance Criteria:**
  * [x] AC-1: Walkbox polygon is rendered with a semi-transparent fill and clear perimeter line.
  * [x] AC-2: Vertices are rendered as interactive handles that highlight on mouse hover.
  * [x] AC-3: Dragging a vertex handle updates the walkbox coordinate in real-time and marks the editor state dirty (`*`).
  * [x] AC-4: Double-clicking an edge inserts a new vertex at the click position.
  * [x] AC-5: Pressing `Delete` removes the currently selected vertex (preserving a minimum of 3 vertices for a valid polygon).

---

## REQ-EDT-005: Interactive Hotspot Gizmo & Selection
* **Status:** Approved
* **Type:** Functional
* **References:** `DOC-SCENE-EDITOR-ECOSYSTEM`, `DR-002`
* **Technical Description:**
  The `HotspotGizmo` visualizes all hotspots defined in the scene. Each hotspot is rendered as an outline polygon or bounding box with its identifier label (`id`). Clicking a hotspot selects it, highlighting its boundary with bounding-box handles and updating the selection state in `EditorContext`.
* **Technical Acceptance Criteria:**
  * [x] AC-1: All scene hotspots render with distinct color outlines and readable ID labels positioned above their center.
  * [x] AC-2: Point-and-click selection detects which hotspot contains the cursor and activates its selection gizmo.
  * [x] AC-3: Selected hotspot displays corner bounding-box handles for quick resizing (rubber-band style) and vertex handles for granular polygon editing.
  * [x] AC-4: The walk-to point (`walk_to`) is rendered as a distinct crosshair gizmo connected by a dotted line to the hotspot center.

---

## REQ-EDT-006: Lossless YAML Serialization with Flow-Format Coordinates
* **Status:** Approved
* **Type:** Technical
* **References:** `DOC-SCENE-EDITOR-ECOSYSTEM`
* **Technical Description:**
  The `YAMLSerializer` component reads and writes scene YAML files (`room_*.yaml`) according to `data/schemas/scene.schema.json`. When saving, the serializer must guarantee that all 2D coordinate pairs (points, walkbox polygons, hotspot polygons, entrances, waypoints) are formatted strictly as compact flow sequences `[<x>, <y>]` (or `- [<x>, <y>]` within polygon lists), complying with repository YAML formatting rules and preserving comments and structural order where feasible.
* **Technical Acceptance Criteria:**
  * [x] AC-1: Serializer loads existing YAML scene definitions into canonical `SceneModel` instances without data loss.
  * [x] AC-2: Saving the modified scene outputs valid YAML validating against `data/schemas/scene.schema.json`.
  * [x] AC-3: All coordinate pairs in output YAML are strictly formatted as inline flow sequences (e.g. `- [480, 70]`) and never multi-line block lists.
  * [x] AC-4: Saving triggers a status confirmation in the editor UI and clears the dirty flag (`*`).
