---
id: REQ-REQ-071-PARALLAX-LAYERING
title: Req-071-Parallax-Layering
type: requirement
status: approved
description: Requirements specification for Req-071-Parallax-Layering.
tags: [requirements, product, req-071-parallax-layering]
---

# REQ-071: Parallax Layering and Multi-Layer Backgrounds

## metadata
- **Status:** APPROVED
- **Category:** FUNCTIONAL
- **Reference PRD:** [docs/mvpgame/mvp_backlog.md](file:///c:/ieu/projects/pointAndClick/docs/mvpgame/mvp_backlog.md)

---

## 1. Description
The 2D Point & Click Adventure engine requires multi-layer background, midground, and foreground rendering with configurable parallax scrolling factors (`scroll_factor_x`, `scroll_factor_y`). This allows creating depth perception in wide scrolling rooms by moving far background elements (e.g. mountains, sky) slower and foreground elements (e.g. silhouettes, promenade railings, streetlamps) faster than the main gameplay plane.

## 2. Acceptance Criteria
- [ ] AC-1: Scene definitions (`SceneryModel` in JSON/Pydantic) support an arbitrary ordered list of `layers` (`SceneryLayerModel`), each specifying `image`, `z_index`, `scroll_factor_x`, `scroll_factor_y`, `repeat_x`, `repeat_y`, and optional `offset_x`/`offset_y`.
- [ ] AC-2: `SceneSection` renders layers relative to the camera center:
  $$\text{render\_offset\_x} = (\text{cam\_x} - \text{virtual\_width}/2) \times (1.0 - \text{scroll\_factor\_x})$$
  $$\text{render\_offset\_y} = (\text{cam\_y} - \text{virtual\_height}/2) \times (1.0 - \text{scroll\_factor\_y})$$
- [ ] AC-3: Layer rendering order strictly respects depth:
  1. Negative Z-Index Background Layers (sorted ascending by `z_index` with parallax offset).
  2. Gameplay Layer (`z_index = 0`, sorted by ground pivot Y: player, NPCs, stationary scenery objects).
  3. Positive Z-Index Foreground Layers (sorted ascending by `z_index` with parallax offset).
  4. Debug Overlays (walkbox, hotspots).
- [ ] AC-4: `repeat_x` / `repeat_y` tiling is supported for layers to prevent black borders (void) on wide parallax pans.
- [ ] AC-5: `room_wide_street.json` is updated with a 3-tier parallax setup:
  - Far background (Mountains / Sky, e.g. `scroll_factor_x: 0.2`, `scroll_factor_y: 0.0`).
  - Midground (Buildings / Architecture, e.g. `scroll_factor_x: 0.6`, `scroll_factor_y: 0.0`).
  - Gameplay & Promenade (Street, Walkbox, Hotspots, `scroll_factor_x: 1.0`, `scroll_factor_y: 1.0`).

## 3. Boundary & Non-Functional Constraints
- **Performance:** Layer textures must be cached after first load.
- **Headless Compatibility:** All models and layer calculations must be headless-testable without requiring an active OpenGL window context.
- **Compliance Rules:** All files must follow typing standards, docstrings, and pass QA checks (`run_qa.py`).
