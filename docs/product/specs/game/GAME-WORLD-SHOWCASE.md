---
id: SPEC-GAME-WORLD-SHOWCASE
context_id: GAME-WORLD-SHOWCASE
title: "Demo Game World, Rendering, Navigation & Spatial Audio Showcase"
type: specification
status: ACTIVE
description: "Documents how demo_game showcases pacframework bootstrap, virtual viewport, multi-scene world graph, parallax layers, walkbox pathfinding, autonomous movement controllers, sprite manifests, and multi-bus spatial audio across its 4 reference rooms."
last_updated: 2026-11-29
tags: [specification, game, showcase, world, rendering, navigation, camera, audio]
related_specs:
  - SPEC-FW-ENGINE-BOOTSTRAP
  - SPEC-FW-SCENE-RENDERING
  - SPEC-FW-VIEWPORT-CAMERA
  - SPEC-FW-NAVIGATION-MOVEMENT
  - SPEC-FW-AUDIO
  - SPEC-GAME-PLAYFLOW-SHOWCASE
---

# SPEC-GAME-WORLD-SHOWCASE: Demo Game World, Rendering, Navigation & Spatial Audio Showcase

## Context

### Scope & Boundaries
- **In Scope:** Observable framework showcase capabilities demonstrated by `demo_game/` across application bootstrap (`demo_game/src/game/main.py`, `assets/config/game_config.yaml`, `assets/data/assets.yaml`), the four reference scenes (`room_street.yaml`, `room_wide_street.yaml`, `room_alley.yaml`, `room_inside.yaml`), sprite manifests (`assets/sprites/`), and audio configuration/emitters (`assets/audio/`), mapped explicitly to `FW-*` feature IDs.
- **Out of Scope:** Puzzle progression, Ink narrative knots, cutscenes, inventory items, HUD/modals, savegames, and i18n catalogs (`SPEC-GAME-PLAYFLOW-SHOWCASE`); generic engine implementation details (`SPEC-FW-*`).

### Narrative Story
> **As a** game developer evaluating or extending `pacframework`,
> **I want** `demo_game` to serve as a living, data-driven reference showcase of world setup, layered scenery, parallax scrolling, walkbox navigation, autonomous sprites, and spatial audio,
> **So that** I can inspect verified YAML patterns and experience every showcased world-layer engine feature in a runnable 4-scene adventure.

### Related Specifications
- [SPEC-FW-ENGINE-BOOTSTRAP](../fw/FW-ENGINE-BOOTSTRAP.md) — Demonstrated via `PACGameConfig.from_file`, convention-over-configuration `assets/` layout, YAML data loading, and `GameEnvironmentBuilder.build_default`.
- [SPEC-FW-SCENE-RENDERING](../fw/FW-SCENE-RENDERING.md) — Demonstrated via declarative YAML scenes, background/foreground and parallax layers, Y-depth sorting, perspective scaling, static/animated drawables, and Sprite-Sheet Manifests.
- [SPEC-FW-VIEWPORT-CAMERA](../fw/FW-VIEWPORT-CAMERA.md) — Demonstrated via `640x360` pixel-perfect virtual canvas, 1920px wide-scene camera follow/clamping, and cutscene camera zoom/reset.
- [SPEC-FW-NAVIGATION-MOVEMENT](../fw/FW-NAVIGATION-MOVEMENT.md) — Demonstrated via `PixelPolygon` walkboxes, blocking obstacle avoidance, directional scene entrances, and `patrol`/`ellipse`/`stationary` movement controllers.
- [SPEC-FW-AUDIO](../fw/FW-AUDIO.md) — Demonstrated via 6-bus audio mixing, preloaded feedback sounds, per-scene music/ambience fades, and static plus entity-bound spatial emitters.
- [SPEC-GAME-PLAYFLOW-SHOWCASE](./GAME-PLAYFLOW-SHOWCASE.md) — Companion showcase specification covering hotspots, inventory puzzles, Ink narrative/cutscenes, UI/HUD, savegames, and i18n.

---

## Features

### F-GAME-WORLD-SHOWCASE-001: Convention-over-Configuration Bootstrap & Pixel-Perfect Virtual Viewport
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `dc8f0`

`demo_game` bootstraps a complete runnable adventure using zero custom view subclassing, loading declarative YAML configuration and assembling the full `PACGameplayView` through `GameEnvironmentBuilder.build_default` on a pixel-perfect `640x360` virtual canvas. Showcases `F-FW-ENGINE-BOOTSTRAP-001`, `F-FW-ENGINE-BOOTSTRAP-002`, `F-FW-ENGINE-BOOTSTRAP-003`, `F-FW-ENGINE-BOOTSTRAP-004`, and `F-FW-VIEWPORT-CAMERA-001`.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-GAME-WORLD-SHOWCASE-001-C-001` | `GameWindow` in `demo_game/src/game/main.py` loads `assets/config/game_config.yaml` (with `game_config.json` fallback) via `PACGameConfig.from_file` and builds the gameplay view directly via `GameEnvironmentBuilder.build_default`. | `IMPLEMENTED` | `true` | `4a1b2` |
| `F-GAME-WORLD-SHOWCASE-001-C-002` | `game_config.yaml` configures a `640x360` window and virtual canvas with `pixel_perfect_filter: true`, `starting_scene: room_street`, `player_start_position: [160.0, 90.0]`, and `assets_dir: assets`. | `IMPLEMENTED` | `true` | `6eaec` |
| `F-GAME-WORLD-SHOWCASE-001-C-003` | All declarative game data (`game_config.yaml`, `assets.yaml`, `room_*.yaml`, `items.yaml`, sprite manifests, and i18n catalogs) uses YAML format, and `assets/data/assets.yaml` records source provider and license metadata for core visual assets. | `IMPLEMENTED` | `true` | `bd22e` |

---

### F-GAME-WORLD-SHOWCASE-002: Four-Scene World Graph, Directional Entrances & Static Layering
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `e1a6f`

The demo world connects four distinct rooms (`room_street`, `room_alley`, `room_inside`, `room_wide_street`) in a hub-and-spoke topology with source-keyed directional entrances and contrasting background/foreground layer setups. Showcases `F-FW-SCENE-RENDERING-001`, `F-FW-SCENE-RENDERING-002`, and `F-FW-NAVIGATION-MOVEMENT-003`.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-GAME-WORLD-SHOWCASE-002-C-001` | `room_street` acts as the central hub connecting bidirectionally to `room_alley` (west exit), `room_wide_street` (east exit), and `room_inside` (tavern door unlocked via puzzle). | `IMPLEMENTED` | `true` | `a6a9e` |
| `F-GAME-WORLD-SHOWCASE-002-C-002` | Every scene declares explicit `player.entrances` entries keyed by origin scene ID (`room_alley`, `room_inside`, `room_wide_street`, `room_street`) specifying exact `PixelPoint` arrival coordinates and facing direction (`right`, `down`, `left`). | `IMPLEMENTED` | `true` | `9c9fd` |
| `F-GAME-WORLD-SHOWCASE-002-C-003` | `room_street` demonstrates combined `background_image` (`street_bg_2.png`) and foreground occluder `foreground_image` (`street_scene_fg.png`), whereas `room_alley` (`seitengasse.png`) and `room_inside` (`taverne.png`) demonstrate background-only rooms with `foreground_image: null`. | `IMPLEMENTED` | `true` | `10d37` |

---

### F-GAME-WORLD-SHOWCASE-003: Wide-World Parallax Scenery & Dynamic Camera Tracking
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `c5bc1`

`room_wide_street` extends the scene beyond a single virtual viewport to showcase horizontal 2D camera follow, world-bounds clamping, and multi-depth parallax layers, complemented by narrative camera zoom in `room_street`. Showcases `F-FW-SCENE-RENDERING-002`, `F-FW-VIEWPORT-CAMERA-002`, `F-FW-VIEWPORT-CAMERA-003`, and `F-FW-VIEWPORT-CAMERA-004`.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-GAME-WORLD-SHOWCASE-003-C-001` | `room_wide_street` defines `world_bounds` of `1920x360` (3x the virtual viewport width) so the 2D camera smoothly follows the player along the promenade while clamping strictly within world bounds. | `IMPLEMENTED` | `true` | `1bc6d` |
| `F-GAME-WORLD-SHOWCASE-003-C-002` | `room_wide_street` replaces single background/foreground images with three explicit `scenery.layers`: `layer_mountains_far` (`z_index: -20`, `scroll_factor_x: 0.2`, `repeat_x: true`), `layer_buildings_mid` (`z_index: -10`, `scroll_factor_x: 0.5`), and `layer_promenade_ground` (`z_index: -1`, `scroll_factor_x: 1.0`, `scroll_factor_y: 1.0`). | `IMPLEMENTED` | `true` | `396ca` |
| `F-GAME-WORLD-SHOWCASE-003-C-003` | `room_street` demonstrates narrative camera zoom inside `cutscenes.talk_to_old_man` via `camera_zoom` (`zoom: 1.4`, `duration: 0.8`, `target_entity_id: old_man`) followed by `camera_reset` (`duration: 0.6`). | `IMPLEMENTED` | `true` | `9aed4` |

---

### F-GAME-WORLD-SHOWCASE-004: Walkbox Geometry, Blocking Obstacles & Perspective Scaling
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `50e0b`

The reference scenes exercise concave and wide-strip `PixelPolygon` walkboxes, static `drawbox` obstacles that carve A* navigation detours and Y-depth occlusion, and Y-axis perspective scaling for depth realism. Showcases `F-FW-NAVIGATION-MOVEMENT-001`, `F-FW-NAVIGATION-MOVEMENT-002`, `F-FW-SCENE-RENDERING-003`, `F-FW-SCENE-RENDERING-004`, and `F-FW-SCENE-RENDERING-006`.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-GAME-WORLD-SHOWCASE-004-C-001` | `room_street` defines a non-convex 8-vertex `walkbox` with a recessed upper alley pocket, while `room_wide_street`, `room_alley`, and `room_inside` define room-specific 4-vertex `PixelPolygon` walkboxes. | `IMPLEMENTED` | `true` | `0c5bb` |
| `F-GAME-WORLD-SHOWCASE-004-C-002` | `room_street` places two `static_img_object` drawables (`lantern_1`, `lantern_2`) with explicit `PixelBoundingBox` `drawbox` coordinates and `blocks_movement: true`, exercising dynamic A* obstacle avoidance and Y-depth sorting around props. | `IMPLEMENTED` | `true` | `9d96e` |
| `F-GAME-WORLD-SHOWCASE-004-C-003` | `room_street` configures continuous Y-axis `perspective_scaling` on both `player` (`y_near: 80 -> 1.5`, `y_far: 110 -> 0.7`) and the `rat` drawable (`y_near: 65 -> 0.6`, `y_far: 110 -> 0.1`). | `IMPLEMENTED` | `true` | `4e719` |

---

### F-GAME-WORLD-SHOWCASE-005: Sprite-Sheet Manifests, Animated Drawables & Autonomous Movement
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `a761d`

`demo_game` showcases declarative YAML Sprite-Sheet Manifests, conditional drawable visibility, drop-shadow configuration, and all three autonomous movement controllers (`patrol`, `ellipse`, `stationary`). Showcases `F-FW-SCENE-RENDERING-004`, `F-FW-SCENE-RENDERING-005`, `F-FW-SCENE-RENDERING-006`, and `F-FW-NAVIGATION-MOVEMENT-004`.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-GAME-WORLD-SHOWCASE-005-C-001` | Character and prop animations (`player.yaml`, `old_man.yaml`, `bat.yaml`, `rat.yaml`, `smoke.yaml`, `ring.yaml`) are driven by Sprite-Sheet Manifests defining directional `idle_*`, `wait_*`, `walk_*`, or continuous `loop` sequences, with `initial_action: wait` configured for the player in every scene. | `IMPLEMENTED` | `true` | `24e4a` |
| `F-GAME-WORLD-SHOWCASE-005-C-002` | Autonomous movement controllers are showcased across all three built-in modes: `patrol` with `mode: pingpong` (`old_man`, `rat` in `room_street`/`room_alley`, and `bat_patrol` in `room_wide_street`), `ellipse` (`bat` in `room_street` with `render_y_offset: 110` and `render_y_offset_random: 20`), and `stationary` (`chimney_smoke_1/2`, `chimney_smoke_wide_1/2`, `gem_ring` playing `action: loop`). | `IMPLEMENTED` | `true` | `41d68` |
| `F-GAME-WORLD-SHOWCASE-005-C-003` | `room_street` showcases conditional drawable visibility via `gem_ring` (`visible_if: '!has_item_gem_ring'`) and selective drop-shadow suppression (`draw_shadow: false` on aerial/ambient drawables versus default shadows on grounded actors `player` and `old_man`). | `IMPLEMENTED` | `true` | `3f262` |

---

### F-GAME-WORLD-SHOWCASE-006: Multi-Bus Audio Mixing, Scene Tracks & Spatial Audio Emitters
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `be30b`

`demo_game` demonstrates multi-bus audio configuration, startup preloading of UI/puzzle feedback sounds, per-scene music and ambience transitions, and both static and moving entity-attached spatial audio emitters. Showcases `SPEC-FW-AUDIO`.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-GAME-WORLD-SHOWCASE-006-C-001` | `game_config.yaml` configures all six audio bus volumes (`master`, `music`, `ambience`, `sfx`, `ui`, `voice`), maps `ui_click_sound`, `puzzle_solved_sound`, and `action_failed_sound`, and preloads all three feedback WAV assets in `preload_sounds`. | `IMPLEMENTED` | `true` | `d4bca` |
| `F-GAME-WORLD-SHOWCASE-006-C-002` | `room_street` and `room_alley` declare structured looping `music` (`mystery_theme.wav`) and `ambience` (`city_wind.wav`) tracks with `fade_in_sec: 1.0` and distinct per-room mix volumes, `room_wide_street` declares shorthand string paths, and `room_inside` omits audio tracks to demonstrate silent interior transitions. | `IMPLEMENTED` | `true` | `b7df0` |
| `F-GAME-WORLD-SHOWCASE-006-C-003` | `room_wide_street` showcases two `smoothstep`-attenuated stereo-panned (`enable_panning: true`) spatial emitters: static `stadium_cheering` (`bus: ambience`, `position: [960, 175]`, `250..950`) and moving entity-bound `bat_emitter` (`bus: sfx`, `target_entity_id: bat_patrol`, `120..650`). | `IMPLEMENTED` | `true` | `2d89d` |

---

## References

### Ref: World Showcase Sources
- Entrypoint & Config: [demo_game/src/game/main.py](../../../../demo_game/src/game/main.py), [demo_game/assets/config/game_config.yaml](../../../../demo_game/assets/config/game_config.yaml), [demo_game/assets/shared/assets.yaml](../../../../demo_game/assets/shared/assets.yaml)
- Reference Scenes: [room_street/scene.yaml](../../../../demo_game/assets/scenes/noir/room_street/scene.yaml), [room_wide_street/scene.yaml](../../../../demo_game/assets/scenes/noir/room_wide_street/scene.yaml), [room_alley/scene.yaml](../../../../demo_game/assets/scenes/noir/room_alley/scene.yaml), [room_inside/scene.yaml](../../../../demo_game/assets/scenes/noir/room_inside/scene.yaml)
- Sprite Manifests: [player.yaml](../../../../demo_game/assets/shared/sprites/player/player.yaml), [old_man.yaml](../../../../demo_game/assets/shared/sprites/old_man/old_man.yaml), [bat.yaml](../../../../demo_game/assets/shared/sprites/animals/bat.yaml), [rat.yaml](../../../../demo_game/assets/shared/sprites/animals/rat.yaml), [smoke.yaml](../../../../demo_game/assets/shared/sprites/objects/smoke.yaml), [ring.yaml](../../../../demo_game/assets/shared/sprites/objects/ring.yaml)
