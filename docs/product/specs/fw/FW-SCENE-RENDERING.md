---
id: SPEC-FW-SCENE-RENDERING
context_id: FW-SCENE-RENDERING
title: "Framework Scene Structure, Layered Rendering & Sprite Animation"
type: specification
status: ACTIVE
description: "Defines declarative scenes, backgrounds/foregrounds, parallax layers, entrances, Y-depth sorting, perspective scaling, static and animated drawables, Sprite-Sheet Manifests, and canonical layout/shadow rendering."
last_updated: 2027-01-02
tags: [specification, framework, scene, rendering, drawables, animation, parallax, perspective]
related_specs:
  - SPEC-FW-ENGINE-BOOTSTRAP
  - SPEC-FW-VIEWPORT-CAMERA
  - SPEC-FW-NAVIGATION-MOVEMENT
---

# SPEC-FW-SCENE-RENDERING: Framework Scene Structure, Layered Rendering & Sprite Animation

## Context

### Scope & Boundaries
- **In Scope:** Declarative `SceneModel` structure (backgrounds, foregrounds, world bounds, entrances, conditional visibility), multi-layer parallax rendering (`SceneryLayerModel`), Y-coordinate depth sorting, `Perspective Scaling` (`PerspectiveScalingModel`), extensible drawables (`static_image`, `animated_sprite`, `moving_image`, player drawable), `Sprite-Sheet Manifest` loading and animation state lifecycles (`walk_*`, `idle_*`, `wait_*`, `loop`), `Object-Sheet Manifest` loading and sub-region texture cropping, and canonical sprite/drawbox/drop-shadow layout calculations.
- **Out of Scope:** Configuration loading and `ComponentRegistry` mechanics (`SPEC-FW-ENGINE-BOOTSTRAP`), viewport letterboxing and camera scroll/zoom (`SPEC-FW-VIEWPORT-CAMERA`), walkbox pathfinding and autonomous movement controllers (`SPEC-FW-NAVIGATION-MOVEMENT`), and hotspot interaction or cutscene execution (covered by gameplay/narrative specifications).

### Narrative Story
> **As a** game developer authoring rooms and visual scenes in `pacframework`,
> **I want to** declare multi-layered backgrounds, foregrounds, perspective scaling, entrances, and manifest-driven animated or static drawables,
> **So that** characters and scenery render with accurate depth sorting, optical perspective, shadows, and consistent animations across gameplay and tooling.

### Related Specifications
- [SPEC-FW-ENGINE-BOOTSTRAP](./FW-ENGINE-BOOTSTRAP.md) — Loads `SceneModel` definitions via `SceneLoader` and resolves drawable types via `ComponentRegistry`.
- [SPEC-FW-VIEWPORT-CAMERA](./FW-VIEWPORT-CAMERA.md) — Projects scene world bounds and parallax camera offsets onto the virtual canvas.
- [SPEC-FW-NAVIGATION-MOVEMENT](./FW-NAVIGATION-MOVEMENT.md) — Drives entity positions, facing directions, and entrance spawns rendered by this subsystem.

---

## Features

### F-FW-SCENE-RENDERING-001: Declarative Scene Definition & Entrances
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `fe920`

Each Room / Scene is defined declaratively via `SceneModel` with a unique ID, scenery graphics, optional explicit world bounds, player spawn configuration, and named entrance mappings.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-SCENE-RENDERING-001-C-001` | A `SceneModel` declares `id`, `player` (`PlayerSceneModel`), `scenery` (`SceneryModel`), and `hotspots`, with optional `world_bounds` (`width > 0`, `height > 0`) defining the scene extent in virtual pixels. | `IMPLEMENTED` | `true` | `a133a` |
| `F-FW-SCENE-RENDERING-001-C-002` | `PlayerSceneModel` supports a default `start_point` (`PixelPoint`), `initial_action`, named `entrances` mapping source scenes or entrance IDs to spawn coordinates and facing state, and per-scene `anchor_offset_y: int = 0` and `elevation: int = 0` applied on every scene transition by `SceneTransitionCoordinator`. | `IMPLEMENTED` | `true` | `baced` |
| `F-FW-SCENE-RENDERING-001-C-003` | `SceneManager` manages scene transitions by unloading previous scene drawables, initializing the target scene's scenery and entities, and placing the player at the resolved entrance or default `start_point`. | `IMPLEMENTED` | `true` | `fdfaf` |
| `F-FW-SCENE-RENDERING-001-C-004` | `SceneModel` supports declarative `cutscenes` and optional `initial_cutscene` auto-started on entry by `SceneTransitionCoordinator`, which enforces `config.gameplay.allow_scene_transitions` / `scene_file_override` preview isolation and binds camera world bounds on transition. | `IMPLEMENTED` | `true` | `0277e` |
| `F-FW-SCENE-RENDERING-001-C-005` | Missing scene definitions raise `SceneNotFoundError(EngineError)` and unavailable scene/entity actions raise `ActionNotAvailableError(EngineError)`. | `IMPLEMENTED` | `true` | `7a283` |
| `F-FW-SCENE-RENDERING-001-C-006` | `PlayerSceneModel` declares `walkboxes: list[WalkboxModel]` (`min_length=1`, replacing the legacy single `walkbox` field) where each `WalkboxModel` specifies a non-empty, whitespace-trimmed `id: str` (enforced unique across `player.walkboxes` by model validator), a `polygon: PixelPolygon` (`>= 3` integer vertices per `DR-007`), and an optional `enabled_if` (`str` or `None`, default `None`) Ink condition evaluated via `evaluate_condition` against `GameContext.evaluate_condition_variable`. | `IMPLEMENTED` | `true` | `ec02c` |

---

### F-FW-SCENE-RENDERING-002: Layered Scenery, Parallax & Conditional Visibility
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `f55b4`

Scenes render in an ordered multi-layer pipeline supporting static background/foreground images, parallax scrolling layers, tiling, and narrative-driven conditional visibility.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-SCENE-RENDERING-002-C-001` | `SceneryModel` supports `background_image`, optional `foreground_image`, and an ordered list of `SceneryLayerModel` entries with `z_index` (`< 0` behind gameplay, `> 0` in front of gameplay). | `IMPLEMENTED` | `true` | `0f272` |
| `F-FW-SCENE-RENDERING-002-C-002` | Each `SceneryLayerModel` configures `scroll_factor_x`, `scroll_factor_y`, optional tiling (`repeat_x`, `repeat_y`), and base virtual-pixel offsets (`offset_x`, `offset_y`) for parallax depth effects. | `IMPLEMENTED` | `true` | `7976b` |
| `F-FW-SCENE-RENDERING-002-C-003` | Scenery layers and scene drawings support an optional `visible_if` Ink variable condition (including negation such as `!flag`) to dynamically show or hide visual elements at runtime. | `IMPLEMENTED` | `true` | `ad3ba` |
| `F-FW-SCENE-RENDERING-002-C-004` | `evaluate_condition` supports both `!flag` and `not flag` negation syntax, and `GameContext.evaluate_condition_variable` falls back to `InventoryManager` for `has_<item>` variables when no Ink story is loaded. | `IMPLEMENTED` | `true` | `be296` |
| `F-FW-SCENE-RENDERING-002-C-005` | Each `SceneryLayerModel` supports independent horizontal and vertical scale multipliers `scale_x: float = 1.0` and `scale_y: float = 1.0` (strictly `> 0.0`) applied multiplicatively on top of the `world_height`-fitted base texture dimensions (`base_scale = world_height / texture_height`, `scaled_w = texture_width * base_scale * scale_x`, `scaled_h = world_height * scale_y`), anchored at the layer's bottom-left origin `(origin_x, origin_y)`, with `ParallaxSceneryRenderer` tiling along both `repeat_x` and `repeat_y` stepping by `(scaled_w, scaled_h)`. | `IMPLEMENTED` | `true` | `a9412` |

---

### F-FW-SCENE-RENDERING-003: Y-Depth Sorting & Perspective Scaling
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `b4519`

Entities and scenery drawables on the gameplay layer sort dynamically by vertical ground pivot, and characters scale smoothly according to optical depth between near and far planes.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-SCENE-RENDERING-003-C-001` | On the main gameplay layer, drawables are depth-sorted by their ground pivot Y coordinate (`get_ground_pivot()`: `round(entity.y)` for entity-driven drawables and `Player`; `round(drawbox.bottom_left.y + anchor_offset_y)` for `static_image`, unaffected by `elevation`) so lower Y values (closer to the camera) render in front of higher Y values. | `IMPLEMENTED` | `true` | `2641b` |
| `F-FW-SCENE-RENDERING-003-C-002` | `PerspectiveScalingModel` defines `y_near`, `scale_near`, `y_far`, and `scale_far` to linearly interpolate an entity's scale factor from its vertical ground position. | `IMPLEMENTED` | `true` | `753ec` |
| `F-FW-SCENE-RENDERING-003-C-003` | Perspective scale values remain bounded to the configured near/far scale range as characters traverse the walkable area. | `IMPLEMENTED` | `true` | `30196` |
| `F-FW-SCENE-RENDERING-003-C-004` | `SceneryModel` supports an optional scene-level `perspective_scaling` (`PerspectiveScalingModel` or `None`, default `None`), and `PlayerSceneModel`, `AnimatedSpriteDrawingModel`, and `MovingImageDrawingModel` each declare `is_inheriting_perspective: bool = True`; effective scaling is resolved uniformly via `resolve_perspective_scaling` (explicit entity `perspective_scaling` overrides scene default, omitted with `is_inheriting_perspective=True` inherits `scene.scenery.perspective_scaling`, and `is_inheriting_perspective=False` disables scaling to fall back to `entity.scale`), using absolute `[scale_near .. scale_far]` semantics based on the entity's ground Y coordinate. | `IMPLEMENTED` | `true` | `6b493` |
| `F-FW-SCENE-RENDERING-003-C-005` | For `static_img_object`, `get_ground_pivot()` returns `round(position.y)` directly (unaffected by `elevation` or `anchor_offset_y`), matching entity-driven drawables (`round(entity.y)`); for `moving_image` and `animated_sprite`, `Perspective Scaling` acts multiplicatively on base `(width, height)` (`effective_w = base_w * perspective_factor`, `effective_h = base_h * perspective_factor`), preserving any custom or non-uniform `width / height` aspect ratio across depth. | `IMPLEMENTED` | `true` | `1fe93` |

---

### F-FW-SCENE-RENDERING-004: Extensible Scene Drawables
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `20843`

Scenes host polymorphic static, moving, and animated drawables registered through the drawable registry, each exposing a canonical ground pivot and optional embedded hotspot or obstacle footprint.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-SCENE-RENDERING-004-C-001` | Built-in drawable types include `static_image` (`StaticImageDrawable`), `animated_sprite` (`AnimatedSpriteDrawable`), and `moving_image` (`MovingImageDrawable`), alongside the player character drawable (`PlayerDrawable`). | `IMPLEMENTED` | `true` | `eeb74` |
| `F-FW-SCENE-RENDERING-004-C-002` | All drawables inherit `DrawingBaseModel` / `BaseDrawable`, supporting optional `id`, `drawbox` (`PixelBoundingBox`), `anchor_offset_y: int = 0`, `elevation: int = 0`, `visible_if`, obstacle flags (`blocks_movement`), and an optional embedded `hotspot`. | `IMPLEMENTED` | `true` | `5f099` |
| `F-FW-SCENE-RENDERING-004-C-003` | Drawables delegate GPU draw execution to stateless renderers (`StaticImageRenderer`, `EntitySpriteRenderer`) rather than embedding ad-hoc drawing math. | `IMPLEMENTED` | `true` | `23281` |
| `F-FW-SCENE-RENDERING-004-C-004` | `StaticImageDrawingModel` and `MovingImageDrawingModel` support an optional `object_id` (`str` or `None`, default `None`) alongside `image: str`; a model validator enforces that `.yaml`/`.yml` manifest paths require a non-empty `object_id` while standalone binary image paths forbid `object_id`, and both drawables delegate path resolution (against `scene_manager.assets_path`) and texture loading to a shared static-image/sub-region loader that crops the manifest region into a cached `arcade.Texture` (or loads the full image when `object_id` is `None`). | `IMPLEMENTED` | `true` | `7ab3b` |
| `F-FW-SCENE-RENDERING-004-C-005` | `StaticImageDrawingModel` and `MovingImageDrawingModel` declare optional boolean load-time orientation flags `flip_x: bool = False` and `flip_y: bool = False` (applicable uniformly to standalone images and `Object-Sheet Manifest` regions); `load_static_image_texture` applies horizontal and/or vertical mirroring strictly at texture load time (caching both standalone and manifest-cropped textures per `(resolved_path, object_id, flip_x, flip_y)`, cleared by `clear_object_sheet_texture_cache`) without altering `drawbox`, `anchor_offset_y`, `elevation`, obstacle geometry, or per-frame renderer math. | `IMPLEMENTED` | `true` | `1b46a` |
| `F-FW-SCENE-RENDERING-004-C-006` | `PlayerSceneModel`, `AnimatedSpriteDrawingModel`, and `MovingImageDrawingModel` each declare `draw_shadow: bool = False` (opt-in ground drop-shadow rendering); `MovingEntity` and `PlayerCharacterEntity` default `draw_shadow: bool = False`, and `SceneTransitionCoordinator` applies `scene_model.player.draw_shadow` to `player.draw_shadow` on every scene load so `EntitySpriteRenderer` renders or suppresses the player's drop shadow per scene. | `IMPLEMENTED` | `true` | `76ca5` |
| `F-FW-SCENE-RENDERING-004-C-007` | All scene drawables (`static_img_object`, `moving_image`, `animated_sprite`) use a unified `DR-007` integer virtual-pixel sizing model (`width` as `int` or `None` and `height` as `int` or `None`, strictly `> 0` when set and rejecting fractional floats; `None` resolves to the native asset, Object-Sheet region, or Sprite-Sheet frame dimension) anchored at their bottom-center ground pivot (`position: PixelPoint` for `static_img_object`, replacing `drawbox` and driving embedded hotspot fallback bounds via the unified visual rect; `movement` origin for `moving_image` and `animated_sprite`), removing `drawbox` from `DrawingBaseModel` / `StaticImageDrawingModel` and removing `scale` from `MovingImageDrawingModel` and `AnimatedSpriteDrawingModel`. | `IMPLEMENTED` | `true` | `447c0` |

---

### F-FW-SCENE-RENDERING-005: Declarative Sprite-Sheet Manifests & Animation Lifecycles
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `e1b0e`

All animated characters and scenery objects load frame sequences exclusively from declarative `Sprite-Sheet Manifest` files (`SpriteManifestModel`) without raw PNG sniffing or hardcoded grid heuristics.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-SCENE-RENDERING-005-C-001` | `SpriteManifestModel` declares `sprite_id`, `image`, `frame_size` (`width`, `height`), and named `animations` with `frames` (expressed as `[col, row]` coordinates or linear indices), `fps`, and `loop` flag. | `IMPLEMENTED` | `true` | `01796` |
| `F-FW-SCENE-RENDERING-005-C-002` | `ManifestSpriteSheet` parses and caches textures per animation key, supporting standardized directional locomotion (`walk_<dir>`, optional `run_<dir>`), single-frame `idle_<dir>` keyframes, multi-frame `wait_<dir>` sequences, and continuous/turntable `loop` animations. | `IMPLEMENTED` | `true` | `2e53a` |
| `F-FW-SCENE-RENDERING-005-C-003` | When a character rests in a direction, animation resolution plays `wait_<direction>` if defined, falling back to `idle_<direction>`, and then to frame 0 of `walk_<direction>`. | `IMPLEMENTED` | `true` | `0625e` |
| `F-FW-SCENE-RENDERING-005-C-004` | `pacframework.rendering.animation` exports the `SpriteSheetAnimationProvider` protocol and `AnimationAction` enum to enable custom animation provider implementations. | `IMPLEMENTED` | `true` | `ecfb6` |
| `F-FW-SCENE-RENDERING-005-C-005` | `SpriteManifestModel` declares an optional `defaults: SpriteDefaultsModel` block (`draw_shadow: bool = False`, `anchor_offset_y: int = 0`, `elevation: int = 0`), exposed via `ManifestSpriteSheet.manifest_defaults` and a GPU-free `load_sprite_manifest_defaults` helper. | `IMPLEMENTED` | `true` | `7590d` |
| `F-FW-SCENE-RENDERING-005-C-006` | `PlayerSceneModel` and `AnimatedSpriteDrawingModel` declare nullable scene overrides (`draw_shadow`: `bool` or `None`, `anchor_offset_y`: `int` or `None`, `elevation`: `int` or `None`, all defaulting to `None`); runtime resolution via `resolve_sprite_visuals` (used by `SceneTransitionCoordinator`, `AnimatedSpriteDrawable`, and `pacdesigner` canvas projections) follows a 3-tier precedence chain (`Scene override` -> `Manifest defaults` -> `Engine fallback: False / 0 / 0`), and `DrawingBaseModel` declares `anchor_offset_y` (`int` or `None`) and `elevation` (`int` or `None`) defaulting to `None` (resolving `None` to `0` for static/moving images). | `IMPLEMENTED` | `true` | `a0db0` |

---

### F-FW-SCENE-RENDERING-006: Canonical Sprite, Drawbox & Drop-Shadow Layout Geometry
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `bb574`

Pure, platform-agnostic layout functions compute sprite bounds, drop-shadow ellipses, static drawbox bounds, and coordinate projections identically for both runtime rendering and editor tooling.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-SCENE-RENDERING-006-C-001` | `calculate_entity_sprite_rect` computes bottom-left game-space sprite bounds from entity position, frame dimensions, scale, `anchor_offset_y`, `elevation`, and runtime dynamic drift (`render_y_offset`) via `draw_y = y + elevation + render_y_offset - (anchor_offset_y * scale)` so perspective scaling applies strictly to `anchor_offset_y` and never to `elevation`. | `IMPLEMENTED` | `true` | `1055b` |
| `F-FW-SCENE-RENDERING-006-C-002` | `calculate_entity_shadow_rect` computes scaled ground drop-shadow ellipse bounds anchored at the entity's ground position. | `IMPLEMENTED` | `true` | `317f1` |
| `F-FW-SCENE-RENDERING-006-C-003` | `calculate_drawbox_rect` (accepting `anchor_offset_y` and `elevation` so `draw_y = bottom_left_y + elevation` and `pivot_y = bottom_left_y + anchor_offset_y`) and `project_bottom_left_to_top_left` provide deterministic drawbox bounds, ground pivots, and top-left canvas coordinate projections shared with authoring tools. | `IMPLEMENTED` | `true` | `572d9` |
| `F-FW-SCENE-RENDERING-006-C-004` | A canonical pure layout helper `calculate_parallax_layer_size` computes `(scaled_w, scaled_h)` from texture dimensions, target world height, `scale_x`, and `scale_y` (falling back safely to `(texture_width * scale_x, texture_height * scale_y)` when `texture_height <= 0` or `target_height <= 0`), shared identically by `ParallaxSceneryRenderer` and authoring tools (`DES-ARC-004`) without ad-hoc full-world stretch overrides. | `IMPLEMENTED` | `true` | `58291` |
| `F-FW-SCENE-RENDERING-006-C-005` | `calculate_entity_sprite_rect` serves as the single unified bottom-center layout geometry function for `static_img_object`, `moving_image`, `animated_sprite`, and `Player`, computing `draw_x = x - (draw_width / 2.0)` and `draw_y = y + elevation + render_y_offset - (anchor_offset_y * (draw_height / native_height))` (superseding `calculate_drawbox_rect`) and supporting independent horizontal and vertical scaling (`scale_x = draw_width / native_width`, `scale_y = draw_height / native_height`) in `EntitySpriteRenderer` and `StaticImageRenderer`. | `IMPLEMENTED` | `true` | `44d08` |

---

### F-FW-SCENE-RENDERING-007: Declarative Object-Sheet Manifests & Sub-Region Texture Loading
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `d7002`

Static and moving image drawables can load cropped sub-regions from composite `Object Sheet` images via declarative `Object-Sheet Manifest` YAML files (`ObjectSheetManifestModel`) parallel to `Sprite-Sheet Manifest`s.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-SCENE-RENDERING-007-C-001` | `ObjectSheetManifestModel` declares non-empty `sheet_id: str` (`min_length=1`), non-empty `image: str` (`min_length=1`, path to the backing `Object Sheet` image resolved relative to the manifest directory with fallback to `assets_path`), and `objects: dict[str, ObjectRegionModel]` (defaulting to `{}`) where each `ObjectRegionModel` defines `DR-007` integer top-left pixel coordinates `x: int >= 0`, `y: int >= 0`, `width: int > 0`, and `height: int > 0` (rejecting fractional floats). | `IMPLEMENTED` | `true` | `ed0a7` |
| `F-FW-SCENE-RENDERING-007-C-002` | The shared static-image/object-sheet loader parses `ObjectSheetManifestModel` via `load_data_file`, verifies that `object_id` exists in `objects` and that `(x, y, width, height)` lies within the backing image dimensions, and caches cropped `arcade.Texture` instances per `(manifest_path, object_id)`. | `IMPLEMENTED` | `true` | `cb102` |
| `F-FW-SCENE-RENDERING-007-C-003` | Missing manifests, invalid YAML schemas, unknown `object_id` keys, out-of-bounds regions, or missing backing image files raise descriptive `EngineError` subclasses (`InvalidAssetManifestError` / `AssetNotFoundError`) without silent fallback or raw PNG sniffing. | `IMPLEMENTED` | `true` | `d1124` |

---

## References

### Ref: Subsystem Architecture
- [Scene & Scenery Subsystem](../../architecture/subsystems/scene_and_scenery.md)
- [Drawables & Rendering Subsystem](../../architecture/subsystems/drawables_and_rendering.md)
- [Sprites & Animations Subsystem](../../architecture/subsystems/sprites_and_animations.md)
