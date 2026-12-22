---
id: SPEC-SESSION-018
title: "Parallax Layer Scaling (X/Y + Aspect-Ratio Lock) & Scene World Bounds Authoring"
type: general
status: completed
created: 2026-12-22
conversation_id: 11bca7dc-dc2f-4963-b6e7-e419d148fba5
target_specs:
  - SPEC-FW-SCENE-RENDERING
  - SPEC-DSN-CANVAS
  - SPEC-DSN-INSPECTOR
---

# SPEC-SESSION-018: Parallax Layer Scaling (X/Y + Aspect-Ratio Lock) & Scene World Bounds Authoring

## 1. Session Goal
Detail and specify two authoring and rendering enhancements across `pacframework` and `pacdesigner`:
1. **Parallax Layer Scaling (`scale_x`, `scale_y`):** Support independent horizontal and vertical scale factors on `SceneryLayerModel` with a "Keep Aspect Ratio" checkbox in `LayerInspector`, ensuring 1:1 visual parity between `ParallaxSceneryRenderer` (Framework) and `ParallaxLayerElement` (Designer).
2. **Scene `world_bounds` Authoring:** Make scene `world_bounds` clearly discoverable and configurable in `pacdesigner` (especially for parallax scenes without a static background image), aligned with `game_config.json` virtual resolution defaults.

## 2. Baseline Context (Framework & Designer Capabilities)
- **Parallax Layers (`FW-SCENE-RENDERING`, `DSN-CANVAS`, `DSN-INSPECTOR`):**
  - `SceneryLayerModel` (`src/pacframework/core/scene/models.py`) currently supports `id`, `image`, `z_index`, `scroll_factor_x`, `scroll_factor_y`, `repeat_x`, `repeat_y`, `offset_x`, `offset_y`, `visible_if`. No scale/zoom fields exist.
  - Both `ParallaxSceneryRenderer._compute_layer_draw_size` and `ParallaxLayerElement._compute_scaled_size` currently auto-scale textures proportionally to `world_height` (`scale = world_height / tex_height`).
  - `ParallaxSceneryRenderer.draw_layers` additionally has a special-case branch stretching non-tiled layers with `scroll_factor == 1.0` and `offset == 0` to `(world_bounds.width, world_bounds.height)` (not mirrored in `ParallaxLayerElement`).
- **World Bounds (`FW-SCENE-RENDERING`, `DSN-INSPECTOR`):**
  - `SceneModel.scenery.world_bounds` (`WorldBoundsModel(width, height)`) already exists in the schema and runtime (`F-FW-SCENE-RENDERING-001-C-001`).
  - In `pacdesigner`, `EnvironmentInspector` already renders `World Width` and `World Height` spinboxes, but it is **only mounted when selecting `Environment -> Background` or `Environment -> Foreground`**. Selecting the `Environment` node itself displays an empty inspector, making `world_bounds` undiscoverable in parallax scenes. Furthermore, `EnvironmentInspector` falls back to hardcoded `1280x720` when `world_bounds` is `None` instead of reading `game_config.json`.

## 3. Captured Requirements & Decisions
- **Parallax Layer Schema (`scale_x`, `scale_y`):** Add `scale_x: float = 1.0` and `scale_y: float = 1.0` (`gt=0.0`) to `SceneryLayerModel`.
- **Base Size Semantics (Option A1):** Multiplicative on top of the `world_height`-fitted base texture dimensions (`base_scale = world_height / texture_height`, `scaled_w = texture_width * base_scale * scale_x`, `scaled_h = world_height * scale_y`), anchored at bottom-left `(origin_x, origin_y)` with tiling step `(scaled_w, scaled_h)`. Extract canonical `calculate_parallax_layer_size` helper into `pacframework.rendering.layout` (`DES-ARC-004`) shared by `ParallaxSceneryRenderer` and `ParallaxLayerElement`, removing the legacy full-world stretch branch for 1:1 parity.
- **Aspect-Ratio Lock UX (Option A3a):** `LayerInspector` provides `Scale X` and `Scale Y` double spinboxes (`0.01..100.0`) plus a non-persisted `Keep Aspect Ratio` checkbox (checked on load if `abs(scale_x - scale_y) < 1e-6`, unchecked otherwise). When checked, editing either axis proportionally scales the paired axis preserving the active `scale_x / scale_y` ratio and commits both values in a single atomic `QUndoCommand`.
- **World Bounds Inspector Placement (Option B1):** Selecting the `Environment` node in the Hierarchy Tree mounts a dedicated `SceneEnvironmentInspector` for `world_bounds` (`width`, `height`). Remove `world_bounds` controls from `Background`/`Foreground` inspectors (`EnvironmentInspector`) so they remain focused on their image assets.
- **World Bounds Toggle & Viewport Defaults (Option B2a):** `SceneEnvironmentInspector` exposes a `Use Custom World Bounds` checkbox alongside `World Width` and `World Height` spinboxes (`>= 1`). When `world_bounds` is `None`, spinboxes are disabled and display the project's virtual viewport dimensions from `game_config.json` (fallback `1280x720`). Toggling or editing dispatches an atomic `QUndoCommand`.

## 4. Progress Log
- **2026-12-22:** Initialized `SPEC-SESSION-018` on branch `docs/spec-session-018-parallax-layer-scaling-and-world-bounds` in `docs/engineering/specs/active/`.
- **2026-12-22:** Aligned all design decisions with user (`scale_x`/`scale_y`, A1, A3a, B1, B2a).
- **2026-12-22:** Added `F-FW-SCENE-RENDERING-002-C-005` and `F-FW-SCENE-RENDERING-006-C-004` to [FW-SCENE-RENDERING.md](../../../product/specs/fw/FW-SCENE-RENDERING.md), `F-DSN-CANVAS-016-C-006` (`4be8d`) to [DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md), and `F-DSN-INSPECTOR-012-C-003`..`C-005` to [DSN-INSPECTOR.md](../../../product/specs/dsn/DSN-INSPECTOR.md) (`DEFINED`, `Tested: false`).
- **2026-12-22:** Completed `/review-spec`: added explicit `repeat_y` parity requirement in `ParallaxSceneryRenderer` (`a9412`), division-by-zero fallback in `calculate_parallax_layer_size` (`58291`), explicit `Use Custom World Bounds` toggle lifecycle & canvas sync (`1b02c`), and two-tier spinner dispatch (`P-CDE-QT6-013`) + paired-axis clamping to `[0.01, 100.0]` (`17a2f`).
- **Next:** Finalize and archive via `/finalize-spec-session SPEC-SESSION-018` and/or create an implementation task.
