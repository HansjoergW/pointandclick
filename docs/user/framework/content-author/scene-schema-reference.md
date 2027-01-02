---
id: UG-FW-AUTHOR-SCENE-SCHEMA
title: Scene YAML Schema Reference
type: userguide
status: active
description: Consolidated field-by-field reference table of all declarative scene.yaml configuration options, types, defaults, and semantics.
tags: [userguide, framework, content-author, scene, schema, reference, yaml]
---

# `scene.yaml` Schema Reference

This page provides a consolidated reference of all declarative configuration fields supported in a Scene definition (`scene.yaml` / `scene.json`), backed by the Pydantic v2 models in `pacframework.core.scene` and `pacframework.rendering.drawables`. For conceptual walkthroughs and examples, see [Scenes, Layered Rendering & Sprite Animation](./scenes-and-rendering.md).

> [!TIP]
> Export machine-readable JSON Schemas for editor autocomplete and validation at any time via `pac schema export`.

---

## 1. Root `SceneModel` Fields

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `id` | `str` | *(required)* | Unique identifier for the Room / Scene. |
| `scenery` | `SceneryModel` | *(required)* | Background, foreground, parallax layers, world bounds, global perspective scaling, and scene drawables. |
| `player` | `PlayerSceneModel` | *(required)* | Player spawn position, walkboxes, entrances, perspective scaling, initial action, and drop-shadow flag. |
| `hotspots` | `list[HotspotModel]` | *(required)* | Standalone static polygon `Hotspot` definitions in the scene (use `[]` if none). |
| `audio` | `SceneAudioConfig \| None` | `None` | Optional scene music, ambience, and spatial `AudioEmitterModel` entries. |
| `cutscenes` | `dict[str, list[CutsceneStep]]` | `{}` | Named declarative Cutscene `ActionList` sequences available in the scene. |
| `initial_cutscene` | `str \| None` | `None` | Optional cutscene ID from `cutscenes` auto-started when entering the scene. |

---

## 2. `player` (`PlayerSceneModel`)

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `start_point` | `PixelPoint \| None` | `None` | Default `[x, y]` integer spawn coordinate when entering without a matching entrance. |
| `walkboxes` | `list[WalkboxModel]` | *(required, min 1)* | One or more named walkable polygons (`id`, `polygon: PixelPolygon`, optional `enabled_if`). IDs must be unique. |
| `initial_action` | `str \| None` | `"wait"` | Starting animation/action state of the player character. |
| `entrances` | `dict[str, EntranceModel] \| None` | `None` | Map of origin scene/entrance IDs to `{position: PixelPoint, direction: str \| None}`. |
| `perspective_scaling` | `PerspectiveScalingModel \| None` | `None` | Optional player-specific perspective scaling override (`y_near`, `scale_near`, `y_far`, `scale_far`). |
| `is_inheriting_perspective` | `bool` | `true` | When `true` and `perspective_scaling` is omitted, inherits `scenery.perspective_scaling`; when `false`, disables perspective scaling. |
| `draw_shadow` | `bool \| None` | `None` *(inherits manifest)* | Optional per-scene override for player ground drop shadow; `None` inherits from player `Sprite-Sheet Manifest` `defaults` (fallback `false`). |
| `anchor_offset_y` | `int \| None` | `None` *(inherits manifest)* | Optional per-scene override for vertical pixels from frame bottom to feet ground-contact line (scales with `Perspective Scaling`); `None` inherits from manifest `defaults` (fallback `0`). |
| `elevation` | `int \| None` | `None` *(inherits manifest)* | Optional per-scene override for hover height in unscaled virtual pixels above the ground plane; `None` inherits from manifest `defaults` (fallback `0`). |

### `WalkboxModel` (`player.walkboxes[*]`)

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `id` | `str` | *(required, non-empty)* | Unique trimmed identifier for the `Walkbox` within the scene. |
| `polygon` | `PixelPolygon` | *(required, >= 3 vertices)* | Ordered list of `[x, y]` integer virtual-pixel vertices (`DR-007`). |
| `enabled_if` | `str \| None` | `None` | Optional Ink condition (supports `!flag` / `not flag`) gating whether this walkbox is active. |

---

## 3. `scenery` (`SceneryModel`)

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `background_image` | `str \| None` | `None` | Relative path to the static background image (`z_index < 0`). |
| `foreground_image` | `str \| None` | `None` | Optional relative path to the static foreground occluder image (`z_index > 0`). |
| `world_bounds` | `WorldBoundsModel \| None` | `None` | Optional `{width: int > 0, height: int > 0}` virtual-pixel world extent for camera scrolling. |
| `perspective_scaling` | `PerspectiveScalingModel \| None` | `None` | Optional scene-level default perspective scaling (`y_near`, `scale_near`, `y_far`, `scale_far`) inherited by entities. |
| `layers` | `list[SceneryLayerModel]` | `[]` | Ordered multi-depth parallax layers behind (`z_index < 0`) or in front of (`z_index > 0`) gameplay. |
| `drawings` | `list[DrawingModel]` | `[]` | Polymorphic scene drawables (`static_img_object`, `animated_sprite`, `moving_image`). |

### `SceneryLayerModel` (`scenery.layers[*]`)

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `id` | `str` | *(required)* | Unique layer identifier. |
| `image` | `str` | *(required)* | Relative path to the layer texture image. |
| `z_index` | `int` | `-10` | Depth ordering (`< 0` behind gameplay, `> 0` in front of gameplay). |
| `scroll_factor_x` | `float` | `1.0` | Horizontal parallax scroll multiplier relative to camera movement. |
| `scroll_factor_y` | `float` | `1.0` | Vertical parallax scroll multiplier relative to camera movement. |
| `offset_x` | `int` | `0` | Base horizontal virtual-pixel offset from bottom-left origin. |
| `offset_y` | `int` | `0` | Base vertical virtual-pixel offset from bottom-left origin. |
| `scale_x` | `float` | `1.0` | Horizontal scale multiplier (`> 0.0`) applied over `world_height`-fitted texture width. |
| `scale_y` | `float` | `1.0` | Vertical scale multiplier (`> 0.0`) applied over `world_height`-fitted texture height. |
| `repeat_x` | `bool` | `false` | Enables seamless horizontal tiling stepping by scaled layer width. |
| `repeat_y` | `bool` | `false` | Enables seamless vertical tiling stepping by scaled layer height. |
| `visible_if` | `str \| None` | `None` | Optional Ink condition controlling layer visibility. |

---

## 4. `scenery.drawings[*]` (Drawables)

### Common `DrawingBaseModel` Fields (All Drawable Types)

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `id` | `str \| None` | `None` | Optional unique identifier for cutscene targeting, audio emitter binding, and hotspot attachment. |
| `type` | `str` | *(required)* | Discriminator: `static_img_object`, `animated_sprite`, or `moving_image`. |
| `visible_if` | `str \| None` | `None` | Optional Ink variable condition (`!flag` / `not flag` supported). |
| `anchor_offset_y` | `int \| None` | `None` *(inherits manifest / `0`)* | Optional vertical pixels from bottom of frame/image to the object's ground-contact base line; `None` inherits from `Sprite-Sheet Manifest` `defaults` on `animated_sprite` or resolves to `0` on static/moving images. |
| `elevation` | `int \| None` | `None` *(inherits manifest / `0`)* | Optional hover height in unscaled virtual pixels above the ground plane; `None` inherits from `Sprite-Sheet Manifest` `defaults` on `animated_sprite` or resolves to `0` on static/moving images. |
| `blocks_movement` | `bool` | `false` | Marks the drawable as a walkbox pathfinding obstacle. |
| `obstacle_depth_y` | `int` | `6` | Vertical depth of the blocking obstacle footprint in virtual pixels. |
| `obstacle_width` | `int \| None` | `None` | Optional explicit obstacle footprint width override in virtual pixels. |
| `width`, `height` | `int \| None` | `None` | Optional explicit integer virtual-pixel dimensions (`> 0`); `None` resolves to native image, Object-Sheet region, or Sprite-Sheet frame size. |
| `hotspot` | `EmbeddedHotspotModel \| None` | `None` | Optional embedded `Hotspot` (`name`, `actions`, `walk_to`, `visible_if`). |

### Type-Specific Drawable Fields

| Drawable `type` | Field | Type | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `static_img_object` | `image` | `str` | *(required)* | Path to standalone image or `Object-Sheet Manifest` (`.yaml`/`.yml`). |
| `static_img_object` | `object_id` | `str \| None` | `None` | Required region key when `image` is an `Object-Sheet Manifest`; forbidden for standalone images. |
| `static_img_object` | `flip_x`, `flip_y` | `bool` | `false` | Load-time horizontal/vertical texture mirroring flags. |
| `animated_sprite` | `image` | `str` | *(required)* | Path to `Sprite-Sheet Manifest` (`.yaml`). |
| `animated_sprite` | `speed` | `float` | `100.0` | Movement speed (px/s). |
| `animated_sprite` | `speed` | `float` | `100.0` | Movement speed in virtual pixels per second. |
| `animated_sprite` | `movement` | `MovementConfig` | *(required)* | Autonomous movement controller (`patrol`, `ellipse`, or `stationary`). |
| `animated_sprite` | `draw_shadow` | `bool \| None` | `None` *(inherits manifest)* | Optional per-scene override for ground drop shadow; `None` inherits from `Sprite-Sheet Manifest` `defaults` (fallback `false`). |
| `animated_sprite` | `perspective_scaling` | `PerspectiveScalingModel \| None` | `None` | Optional entity-level perspective scaling override. |
| `animated_sprite` | `is_inheriting_perspective` | `bool` | `true` | Inherit `scenery.perspective_scaling` when `perspective_scaling` is omitted. |
| `moving_image` | `image`, `object_id` | `str`, `str \| None` | *(required)*, `None` | Standalone image or `Object-Sheet Manifest` + region key. |
| `moving_image` | `width`, `height` | `int`, `int` | `32`, `32` | Render dimensions in virtual pixels. |
| `moving_image` | `speed` | `float` | `100.0` | Movement speed (px/s). |
| `moving_image` | `movement` | `MovementConfig` | *(required)* | Autonomous movement controller (`patrol`, `ellipse`, or `stationary`). |
| `moving_image` | `draw_shadow` | `bool` | `false` | Opt-in ground drop-shadow rendering flag. |
| `moving_image` | `flip_x`, `flip_y` | `bool` | `false` | Load-time horizontal/vertical texture mirroring flags. |
| `moving_image` | `perspective_scaling`, `is_inheriting_perspective` | `PerspectiveScalingModel \| None`, `bool` | `None`, `true` | Entity perspective scaling override or scene inheritance toggle. |

---

## 5. `hotspots[*]` & `audio`

### `HotspotModel` (`hotspots[*]`)

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `id` | `str` | *(required)* | Unique hotspot identifier within the scene. |
| `name` | `str \| None` | `None` | Optional literal display name (overridden by `name_key` when localized). |
| `name_key` | `str \| None` | `None` | Optional i18n localization key for the hotspot display name. |
| `polygon` | `PixelPolygon \| None` | `None` | Optional interactive region polygon on the integer virtual-pixel grid (`>= 3` vertices). |
| `target_entity_id` | `str \| None` | `None` | Optional entity ID to dynamically bind this hotspot's bounding region to a scene drawable. |
| `walk_to` | `PixelPoint \| None` | `None` | Optional `[x, y]` target coordinate the player walks to before interacting. |
| `actions` | `dict[str, str]` | *(required)* | Verb-to-action map (`look`, `use`, `talk`, `walk`, `use_item_<id>` -> `ink:`, `change_scene:`, `cutscene:`, or localized string). |
| `enabled` | `bool` | `true` | Static toggle controlling whether the hotspot is active. |
| `visible_if` | `str \| None` | `None` | Optional Ink condition gating hotspot availability. |

### `SceneAudioConfig` (`audio`)

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `music` | `str \| SceneAudioTrackModel \| None` | `None` | Scene music track path or structured `{file, volume, loop, fade_in_sec}`. |
| `ambience` | `str \| SceneAudioTrackModel \| None` | `None` | Scene ambience track path or structured `{file, volume, loop, fade_in_sec}`. |
| `emitters` | `list[AudioEmitterModel]` | `[]` | Static (`position: PixelPoint`) or entity-bound (`target_entity_id`) spatial emitters (`id`, `file`, `bus`, `volume`, `min_distance`, `max_distance`, `attenuation_model`, `loop`, `enable_panning`). |
