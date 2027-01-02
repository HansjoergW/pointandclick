---
id: UG-FW-AUTHOR-SCENES
title: Scenes, Layered Rendering & Sprite Animation
type: userguide
status: active
description: Authoring guide for declarative SceneModel definitions, entrances, parallax layers, Y-depth sorting, Perspective Scaling, drawables, and Sprite-Sheet Manifests.
tags: [userguide, framework, content-author, scenes, rendering, sprites, perspective]
---

# Scenes, Layered Rendering & Sprite Animation

Every **Room / Scene** in PACFramework is authored declaratively in YAML or JSON (`SceneModel`) and rendered through a deterministic multi-layer pipeline with optical **Perspective Scaling**, Y-depth sorting, and manifest-driven animations. For a complete field-by-field table of all `scene.yaml` keys, types, and defaults, see the [`scene.yaml` Schema Reference](./scene-schema-reference.md).

---

## 1. Declarative Scene Structure & Entrances

A `SceneModel` declares:
- `id`: Unique scene identifier (missing scenes raise `SceneNotFoundError`).
- `world_bounds` *(optional)*: Explicit virtual-pixel dimensions (`width > 0`, `height > 0`) for scrolling rooms wider or taller than the virtual canvas.
- `scenery` (`SceneryModel`): Background, optional foreground, parallax layers, walkbox, drawables, and optional perspective scaling.
- `player` (`PlayerSceneModel`): Default `start_point` (`PixelPoint`), `walkboxes`, optional `initial_action`, named `entrances` mapping incoming scene/entrance IDs to spawn coordinates and facing state, optional `perspective_scaling` / `is_inheriting_perspective`, and opt-in `draw_shadow` (default `false`).
- `hotspots`: Interactive `HotspotModel` list.
- `cutscenes` & `initial_cutscene` *(optional)*: Declarative Cutscene `ActionList` definitions and an optional cutscene auto-started upon entering the scene.

During scene transitions, `SceneManager` unloads previous drawables, initializes the target scene, places the player at the resolved entrance (or `start_point`), and `SceneTransitionCoordinator` binds camera world bounds (respecting `config.gameplay.allow_scene_transitions` and `scene_file_override` in preview mode). Requesting an unavailable entity/scene action raises `ActionNotAvailableError`.

```yaml
id: "room_street"
world_bounds:
  width: 2400
  height: 1080
player:
  start_point: [320, 180]
  initial_action: "idle_east"
  entrances:
    from_tavern:
      position: [1650, 210]
      direction: "south"
initial_cutscene: "intro_pan"
```

---

## 2. Layered Scenery, Parallax & Conditional Visibility

`SceneryModel` renders layers in deterministic depth order:
1. `background_image` and `SceneryLayerModel` entries with `z_index < 0` (behind gameplay).
2. Depth-sorted gameplay layer (drawables + player).
3. `foreground_image` and `SceneryLayerModel` entries with `z_index > 0` (in front of gameplay).

Each `SceneryLayerModel` supports:
- `scroll_factor_x`, `scroll_factor_y`: Parallax multipliers relative to camera scroll.
- `repeat_x`, `repeat_y`: Optional seamless tiling along horizontal and/or vertical axes (stepping by the scaled layer size).
- `offset_x`, `offset_y`: Base virtual-pixel offsets anchored at the bottom-left origin.
- `scale_x`, `scale_y`: Optional independent horizontal and vertical scale multipliers (`> 0.0`, default `1.0`) applied on top of `world_height`-fitted texture dimensions via the canonical `calculate_parallax_layer_size` helper.
- `visible_if`: Optional Ink variable condition controlling runtime visibility.

### Conditional Visibility (`visible_if`)

Both scenery layers and scene drawables accept `visible_if` expressions using Ink variables with negation via either `!flag` or `not flag`:

```yaml
scenery:
  background_image: "backgrounds/street_bg.png"
  foreground_image: "backgrounds/street_fg.png"
  layers:
    - id: "clouds"
      image: "backgrounds/clouds.png"
      z_index: -10
      scroll_factor_x: 0.3
      scroll_factor_y: 0.0
      repeat_x: true
    - id: "open_gate"
      image: "backgrounds/gate_open.png"
      z_index: -1
      visible_if: "gate_unlocked"
```

When no Ink story is loaded, `GameContext.evaluate_condition_variable` automatically falls back to `InventoryManager` for `has_<item>` variables.

---

## 3. Y-Depth Sorting & Perspective Scaling

### Y-Depth Sorting
On the gameplay layer, all drawables and the player are sorted each frame by `get_ground_pivot()` (`round(entity.y)` for entity-driven drawables and `Player`; `round(position.y)` for `static_img_object`, unaffected by `elevation` or `anchor_offset_y`). Entities with a **lower Y coordinate** (closer to the bottom of the screen / camera) render **in front of** entities with a higher Y coordinate.

### Perspective Scaling (`PerspectiveScalingModel`)
Configure linear optical scaling between a near horizon (`y_near`) and far horizon (`y_far`). Scale values are clamped to `[min(scale_near, scale_far), max(scale_near, scale_far)]` using absolute scale semantics based on each moving entity's ground Y coordinate:

```yaml
scenery:
  perspective_scaling:
    y_near: 100
    scale_near: 1.5
    y_far: 420
    scale_far: 0.65
```

**Global Inheritance & Per-Entity Overrides (`F-FW-SCENE-RENDERING-003`):**
- `Player` (`player`), `animated_sprite`, and `moving_image` drawables all inherit `scenery.perspective_scaling` by default (`is_inheriting_perspective: true`).
- Defining an explicit `perspective_scaling` block on `player` or a drawing **overrides** the scene global setting for that entity.
- Setting `is_inheriting_perspective: false` (without a custom `perspective_scaling`) **disables** perspective scaling for that entity so it renders at its base `(width, height)` (or native 1:1 dimensions when unset). When perspective scaling is active, it acts multiplicatively on `(width, height)`, preserving non-uniform aspect ratios across depth.

---

## 4. Extensible Scene Drawables

Declare scene objects under `scenery.drawings` using built-in registered drawable types (all inheriting `DrawingBaseModel` / `BaseDrawable`):

| Type | Class | Use Case |
| :--- | :--- | :--- |
| `static_img_object` | `StaticImageDrawable` | Static props, doors, lampposts, furniture (standalone images or `Object-Sheet Manifest` + `object_id`). |
| `animated_sprite` | `AnimatedSpriteDrawable` | NPCs, flickering fires, animated scenery driven by a `Sprite-Sheet Manifest`. |
| `moving_image` | `MovingImageDrawable` | Moving static images or `Object-Sheet Manifest` sub-regions (e.g., drifting birds, sliding panels). |

Common `DrawingBaseModel` fields:
- `id`: Optional unique identifier (enables dynamic hotspot attachment and cutscene targeting).
- `position`: Bottom-center ground anchor `PixelPoint` (`[x, y]`) for `static_img_object`.
- `width` / `height`: Optional exact integer virtual-pixel dimensions (`> 0`); omit (`None`) for 1:1 native asset, Object-Sheet region, or Sprite-Sheet frame size.
- `anchor_offset_y`: Vertical pixels from the bottom of the sprite frame or image to the ground-contact base line (scaled vertically by `draw_height / native_height`).
- `elevation`: Unscaled vertical hover height in virtual pixels above the ground plane (shifts rendered visuals and clickable hitboxes upward without altering ground-plane Z-order sorting or ground drop-shadow placement).
- `visible_if`: Conditional visibility expression.
- `blocks_movement`: Marks the drawable as a walkbox obstacle (with `obstacle_width`, `obstacle_depth_y`).
- `hotspot`: Optional embedded `HotspotModel` bound directly to the drawable.
- `draw_shadow` *(on `animated_sprite`, `moving_image`, and `player`)*: Controls ground drop-shadow rendering. On `player` and `animated_sprite`, this field is nullable (`None` inherits from the `Sprite-Sheet Manifest` `defaults:` block, falling back to `false`); explicit scene values (`true` or `false`) override the manifest default. On `moving_image`, it defaults to `false`. On every scene load/transition, `SceneTransitionCoordinator` resolves and applies `player`'s effective `draw_shadow`, `anchor_offset_y`, and `elevation`.

Rendering is delegated to stateless renderers (`StaticImageRenderer`, `EntitySpriteRenderer`).

---

## 5. Declarative Sprite-Sheet Manifests & Animation Lifecycles

All animated sprites load frame sequences exclusively from a `Sprite-Sheet Manifest` (`SpriteManifestModel`) — PACFramework never infers grids from raw PNG dimensions.

```yaml
sprite_id: "hero"
image: "player.png"
frame_size:
  width: 64
  height: 64
defaults:
  draw_shadow: true
  anchor_offset_y: 8
  elevation: 0
animations:
  idle_south:
    frames: [[0, 10]]
    fps: 1
    loop: false
  wait_south:
    frames: [[0, 10], [1, 10]]
    fps: 2
    loop: true
  walk_south:
    frames: [[1, 10], [2, 10], [3, 10], [4, 10]]
    fps: 10
    loop: true
  loop:
    frames: [[0, 10], [0, 11], [0, 8], [0, 9]]
    fps: 2
    loop: true
```

### Manifest Rendering Defaults & 3-Tier Scene Override Precedence (`F-FW-SCENE-RENDERING-005`)
- `SpriteManifestModel` accepts an optional `defaults:` block (`SpriteDefaultsModel`) declaring global rendering defaults for `draw_shadow` (`bool`, default `false`), `anchor_offset_y` (`int`, default `0`), and `elevation` (`int`, default `0`).
- When a `Player` or `animated_sprite` drawing omits any of these fields in `scene.yaml` (`None`), both `pacframework` runtime (`SceneTransitionCoordinator`, `AnimatedSpriteDrawable`) and `pacdesigner` canvas projections resolve effective values via the canonical 3-tier chain (`resolve_sprite_visuals`):
  1. **Scene override** (`scene.player.*` or `drawing.*`, including explicit `false` or `0`)
  2. **Sprite-Sheet Manifest `defaults:`** (`ManifestSpriteSheet.manifest_defaults` / `load_sprite_manifest_defaults`)
  3. **Engine fallback** (`draw_shadow: false`, `anchor_offset_y: 0`, `elevation: 0`)

### Animation Naming & Rest Fallback
- `ManifestSpriteSheet` caches textures per animation key, supporting `[col, row]` coordinates or linear frame indices.
- Standardized animation keys: `walk_<dir>` (and optional `run_<dir>`), single-frame `idle_<dir>`, multi-frame `wait_<dir>`, and continuous/turntable `loop`.
- **Rest Fallback Order:** When a character stops moving in `<direction>`, the engine plays `wait_<direction>` if defined, else `idle_<direction>`, else frame `0` of `walk_<direction>`.
- Custom animation providers can implement the `SpriteSheetAnimationProvider` protocol and `AnimationAction` enum exported from `pacframework.rendering.animation`.

---

## 6. Declarative Object-Sheet Manifests (`F-FW-SCENE-RENDERING-007`)

Pack multiple static props into a single `Object Sheet` PNG under `assets/objects/` and pair it with an `Object-Sheet Manifest` (`ObjectSheetManifestModel`) using `DR-007` top-left integer pixel coordinates:

```yaml
sheet_id: "wild_west_shop"
image: "wild_west_shop_objectsheet.png"
objects:
  barrel:
    x: 0
    y: 0
    width: 48
    height: 64
  wanted_poster:
    x: 48
    y: 0
    width: 32
    height: 40
```

Reference a cropped sub-region on any `static_img_object` or `moving_image` drawing by pointing `image` to the `.yaml` manifest and setting `object_id`:

```yaml
- id: shop_barrel
  type: static_img_object
  image: assets/objects/wild_west_shop_objectsheet.yaml
  object_id: barrel
  drawbox: [[120, 80], [168, 144]]
```

- Model validation requires a non-empty `object_id` when `image` ends with `.yaml`/`.yml` and forbids `object_id` for standalone binary images.
- Cropped `arcade.Texture` instances are bounds-checked and cached per `(manifest_path, object_id)`.

---

## 7. Canonical Sprite, Drawbox & Drop-Shadow Geometry

Pure, platform-agnostic layout functions guarantee pixel-identical placement between runtime gameplay and PacDesigner:
- `calculate_entity_sprite_rect`: Bottom-left game-space sprite bounds via `draw_y = y + elevation + render_y_offset - (anchor_offset_y * scale)` (perspective scaling applies strictly to `anchor_offset_y`, never to `elevation` or runtime dynamic drift `render_y_offset`).
- `calculate_entity_shadow_rect`: Scaled ground drop-shadow ellipse anchored at the entity's ground position.
- `calculate_drawbox_rect` & `project_bottom_left_to_top_left`: Deterministic drawbox bounds (`draw_y = bottom_left_y + elevation`), ground pivots (`pivot_y = bottom_left_y + anchor_offset_y`), and top-left canvas coordinate projections.

---

## Spec Traceability

| Feature ID | Specification | Summary |
| :--- | :--- | :--- |
| `F-FW-SCENE-RENDERING-001` | [FW-SCENE-RENDERING](../../../product/specs/fw/FW-SCENE-RENDERING.md) | `SceneModel`, entrances, `SceneManager`, `SceneTransitionCoordinator`, and scene errors. |
| `F-FW-SCENE-RENDERING-002` | [FW-SCENE-RENDERING](../../../product/specs/fw/FW-SCENE-RENDERING.md) | Layered scenery, parallax `SceneryLayerModel`, and `visible_if` evaluation. |
| `F-FW-SCENE-RENDERING-003` | [FW-SCENE-RENDERING](../../../product/specs/fw/FW-SCENE-RENDERING.md) | Y-depth sorting by ground pivot and bounded `PerspectiveScalingModel`. |
| `F-FW-SCENE-RENDERING-004` | [FW-SCENE-RENDERING](../../../product/specs/fw/FW-SCENE-RENDERING.md) | Extensible drawables (`static_image`, `animated_sprite`, `moving_image`) and stateless renderers. |
| `F-FW-SCENE-RENDERING-005` | [FW-SCENE-RENDERING](../../../product/specs/fw/FW-SCENE-RENDERING.md) | `SpriteManifestModel`, `ManifestSpriteSheet`, animation fallback, and `SpriteSheetAnimationProvider`. |
| `F-FW-SCENE-RENDERING-006` | [FW-SCENE-RENDERING](../../../product/specs/fw/FW-SCENE-RENDERING.md) | Canonical sprite, drop-shadow, drawbox, and coordinate projection layout functions. |
| `F-FW-SCENE-RENDERING-007` | [FW-SCENE-RENDERING](../../../product/specs/fw/FW-SCENE-RENDERING.md) | Declarative `Object-Sheet Manifest`s (`ObjectSheetManifestModel`), bounds validation, and cached sub-region texture loading. |
