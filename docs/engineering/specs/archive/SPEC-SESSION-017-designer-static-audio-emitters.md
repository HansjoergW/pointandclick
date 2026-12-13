---
id: SPEC-SESSION-017
title: "Designer Static Positional Audio Emitters under Environment Audio"
type: general
status: completed
created: 2026-12-13
conversation_id: 2fcb9077-8e89-4433-8aff-c84a9c5ed53f
target_specs:
  - SPEC-DSN-HIERARCHY
  - SPEC-DSN-INSPECTOR
  - SPEC-DSN-CANVAS
---

# SPEC-SESSION-017: Designer Static Positional Audio Emitters under Environment Audio

## 1. Session Goal
Define the Scene Designer (`pacdesigner`) hierarchy integration, property inspector, and canvas visualization/direct manipulation for **static positional audio emitters** (`AudioEmitterModel` entries in `scene.audio.emitters` with `position: PixelPoint` and `target_entity_id: None`), encapsulated under `Environment -> Audio`.

## 2. Baseline Context (Framework & Designer Capabilities)
- **Framework (`FW-AUDIO`, `F-FW-AUDIO-003-C-001`):** `scene.audio.emitters` already supports both static world-coordinate emitters (`position: PixelPoint`, `target_entity_id: None`) and entity-attached emitters (`target_entity_id: "<drawing_id>"`), with `id`, `file`, `bus`, `volume`, `min_distance`, `max_distance`, `loop`, `enable_panning`, and `attenuation_model`.
- **Designer (Current State):**
  - Attached emitters (`target_entity_id == drawing.id`) are displayed under `Drawings -> <drawing_id> -> Audio`, edited via `DrawingAudioSection` (`F-DSN-INSPECTOR-013`), and rendered as concentric attenuation circles on `GuidePane` (`F-DSN-CANVAS-009-C-015`).
  - Static positional emitters (`target_entity_id is None`) are currently invisible and uneditable in `pacdesigner`.

## 3. Captured Requirements & Decisions
- **Config Model:** Keep `AudioEmitterModel` standalone in `scene.audio.emitters` (no breaking schema or runtime changes; no visual-less drawings).
- **Hierarchy Placement (Option A2):** Static positional emitters (`target_entity_id is None`) appear directly as `<emitter_id>` child nodes under `Environment -> Audio`, encapsulating all scene-level audio setup in one subtree.
- **GuidePane Visibility:** Child toggles only — `Environment -> Audio` retains `[-][-]`, while each `<emitter_id>` child has a `COL_GUIDE` checkbox (matching `Scenery Hotspots`).
- **Canvas Direct Manipulation:** `EditorPane` provides a zoom-invariant draggable position handle (+ 1px / 5px Shift keyboard nudging) and concentric `min_distance` / `max_distance` preview circles independent of `GuidePane` visibility; radius adjustments remain strictly Inspector-driven (matching drawing scaling).
- **Lifecycle & Defaults:** Context menu `Add Audio Emitter` on `Environment -> Audio` creates a unique `emitter_N` at viewport center with `min_distance=100`, `max_distance=600`, `bus=ambience` and selects it; deletion supported via tree context menu, `Del` key, and Inspector `Remove` button (all atomic `QUndoCommand`).

## 4. Progress Log
- **2026-12-13:** Initialized `SPEC-SESSION-017` on branch `docs/spec-session-017-static-audio-emitters` in `docs/engineering/specs/active/`.
- **2026-12-13:** Resolved all UX design decisions with user (Option A2 hierarchy, child-only GuidePane toggles, position-only EditorPane handle + Inspector-driven radii, Add/Delete lifecycle & defaults).
- **2026-12-13:** Added `F-DSN-HIERARCHY-007` (`C-001`..`C-004`) to [DSN-HIERARCHY.md](../../../product/specs/dsn/DSN-HIERARCHY.md), `F-DSN-INSPECTOR-014` (`C-001`..`C-003`) to [DSN-INSPECTOR.md](../../../product/specs/dsn/DSN-INSPECTOR.md), and `F-DSN-CANVAS-017` (`C-001`..`C-004`) to [DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md) with verified SHA-256 hashes (`DEFINED`, `Tested: false`).
- **2026-12-13:** Completed `/review-spec`: added explicit `file=""` default to `F-DSN-HIERARCHY-007-C-003`, added `F-DSN-INSPECTOR-014-C-004` (ID uniqueness/revert, rename selection & GuidePane visibility preservation, `min_distance`/`max_distance` clamping), and scaffolded draft implementation task `TASK-304`.
- **Next:** Finalize and archive via `/finalize-spec-session SPEC-SESSION-017`.
