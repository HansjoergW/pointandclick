---
id: ARC-ADR-005-PACKAGE-TAXONOMY-AND-MULTI-VIEW
title: Adr-005-Package-Taxonomy-And-Multi-View
type: architecture
status: approved
description: Architecture specification for Adr-005-Package-Taxonomy-And-Multi-View.
tags: [architecture, subsystem, adr-005-package-taxonomy-and-multi-view]
---

# ADR-005: Layer-First Package Taxonomy, Subsystem Matrix & Multi-View Architecture

## Status
Accepted

## Context
The architecture of the Point & Click Engine (`pacframework`) grew rapidly and developed structural inconsistencies:
1. Pydantic models were partly concentrated in a monolithic file `pacframework/core/json/models.py`, partly scattered across ad-hoc locations, and lacked uniform naming conventions (`*Model` vs. incomplete identifiers).
2. Configuration in `core/config.py` formed a monolith (`GameConfig`) that mixed window dimensions, logical resolutions, and debug flags.
3. A clear taxonomic grid was missing to separate core/headless logic, graphics rendering, and diagnostics/editor visual tools across subsystems.
4. Future tooling requires an interactive visual scene editor (Editor View with manipulation gizmos) in addition to the game runtime and debug overlays, without polluting core engine runtime code with editor dependencies.

## Decision
We establish a mandatory **Layer-First Clean Architecture with a mirrored subsystem taxonomy**:

### 1. The 5 Horizontal Layers
- **`pacframework/core/` (Layer 1 - 100% Headless):**
  - Pure domain data models (Pydantic), mathematical geometry, kinematics, state machines, and narrative runners.
  - **Strict Boundary:** 0% `arcade` or UI imports. Fully testable headlessly in CI/CD.
- **`pacframework/rendering/` (Layer 2 - Graphics & Textures):**
  - Stateless Arcade/OpenGL renderers (`*Renderer`) and scene drawables (`*Drawable`).
- **`pacframework/presentation/` (Layer 3 - Views & UI):**
  - `arcade.View` (game views like `PacGameplayView`) and `arcade.Section` (UI overlays such as dialogue boxes and inventory bars).
- **`pacframework/debug/` (Layer 4 - Diagnostics):**
  - Passive overlays (`*Overlay`) displaying walkboxes, hitboxes, pivots, and path routes during development.
- **`pacframework/editor/` (Layer 5 - Future Tooling):**
  - Interactive gizmos (`*Gizmo`), property inspectors, and dedicated editor views for visual scene composition.

### 2. Semantic Naming Conventions
- **`*Model`:** Concrete data records & entity schemas (e.g. `SceneModel`, `HotspotModel`, `ItemModel`).
- **`*Config`:** Static parameter profiles & behavioral rules (e.g. `PatrolMovementConfig`, `WindowConfig`, `ResolutionConfig`).
- **`*Manager`:** Manages entity collections, subsystem lifecycle, and scene states (`SceneManager`, `InventoryManager`).
- **`*Controller`:** Calculates kinematics & dynamic behavior for a **single instance** per tick (`PatrolMovementController`, `CameraController`).
- **`*Runner`:** Orchestrates linear, temporal, or narrative state progressions (`InkRunner`, `CutsceneRunner`).
- **`*Entity`:** Pure physical body in the world (position, pivot, bounding box) without graphics imports (`SceneryEntity`).
- **`*Renderer`:** Stateless, pure graphics utility class executing draw calls.
- **`*Drawable`:** Runtime bridge in the scene (`*DrawingModel` + `*Entity` -> `*Renderer`).
- **`*Overlay`:** Passive diagnostic visualization (e.g. `WalkboxDebugOverlay`).
- **`*Gizmo`:** Interactive manipulation handle for the editor.

### 3. Decommissioning Monoliths
- `core/json/models.py` is removed; models reside within their functional subsystem modules (`core/scene/models.py`, `core/interactions/models.py`, `core/narrative/cutscenes/models.py`, `core/inventory/models.py`).
- `core/config.py` is split into specialized modules under `core/config/` (`window.py`, `resolution.py`).

## Consequences
### Positive
- **100% Automated Enforcement:** A single AST compliance test guarantees strict isolation of the `core` layer.
- **High Extensibility:** New subsystems seamlessly fit into the mirrored layer taxonomy.
- **Editor-Ready:** Editor and debug tooling consume `core` without contaminating runtime code.
- **Clear Nomenclature:** Ambiguity between class responsibilities is eliminated.

### Negative / Trade-offs
- Existing imports across `game` and `tests` required systematic migration to new subsystem paths.
