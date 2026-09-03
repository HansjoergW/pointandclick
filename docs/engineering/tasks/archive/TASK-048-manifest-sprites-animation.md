---
id: TASK-048
title: JSON Manifest-based Sprites Animation Support
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: "Implement a flexible sprite sheet animator (`ManifestSpriteSheet` / `SpriteAnimator`) that reads JSON manifests matching `sprite.schema.json` to load and animate non-LPC character spritesheets. Integr."
tags: [task, feature_implementation, manifest, sprites, animation]
conversation_id: 067110a5-990f-494d-b1d3-c30502c85bbe
---

# TASK-048: JSON Manifest-based Sprites Animation Support

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Active Guidelines: [layers_module_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/architecture/layers_module_guideline.md), [python_coding_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `067110a5-990f-494d-b1d3-c30502c85bbe`
  - **Execution Logs Archive:** [TASK-048-logs.zip](./TASK-048-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Implement a flexible sprite sheet animator (`ManifestSpriteSheet` / `SpriteAnimator`) that reads JSON manifests matching `sprite.schema.json` to load and animate non-LPC character spritesheets. Integrate this into the scene rendering pipeline, allowing the rat character in the alley/street to patrol and animate correctly. Correct horizontal direction rendering (East/West angle swap) and implement shadow rendering configuration for scenery characters.

### 2. Functional & Technical Acceptance Criteria
- [x] Support loading custom sprite sheet configurations from a JSON manifest matching `sprite.schema.json`.
- [x] Custom sprite sheets must implement the `SpriteSheetAnimationProvider` protocol.
- [x] Map `AnimationAction` and `AnimationDirection` dynamically to animation keys in the JSON manifest (e.g. `walk_north`, `walk_west`, `walk_south`, `walk_east` for `WALK` action, and corresponding wait/idle frames).
- [x] `PatrollingCharacterRenderer` must automatically detect if the `image` path is a JSON file (manifest) and load it using the new `ManifestSpriteSheet` loader, or fall back to `LPCSpriteSheet` if it's a PNG.
- [x] Add a JSON manifest for the `rat` sprite in `assets/sprites/animals/rat.json` using 32x32 frames and walking animations for 4 directions.
- [x] Place the rat in a scene (e.g., `room_alley`) as a patrolling character and verify that it loads and animates correctly.
- [x] Correct horizontal direction rendering in `MovingEntityRenderer.get_current_direction()` (West maps to `WEST`, East maps to `EAST`) and update assertions in `test_gameplay.py`.
- [x] Make drop shadow rendering configurable on scenery characters via `draw_shadow` boolean property in JSON/Pydantic schemas and `MovingEntity`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:**
  - None required for `SceneModel` or `PatrollingCharacterDrawingModel` since `image` can accept a `.json` file string.
- **Interface & API Changes:**
  - Introduce `ManifestSpriteSheet` class in `src/pacframework/rendering/animation/manifest.py` (or similar) implementing `SpriteSheetAnimationProvider`.
- **Design Decisions & Patterns:**
  - `PatrollingCharacterRenderer` instantiates either `LPCSpriteSheet` or `ManifestSpriteSheet` depending on whether `image` ends with `.json`.
  - Naming conventions mapping:
    - `action: AnimationAction.WALK` + `direction: AnimationDirection.NORTH` -> key `"walk_north"`.
    - `action: AnimationAction.WAIT` + `direction: AnimationDirection.NORTH` -> key `"wait_north"` or fallback to first frame of `"walk_north"`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Rendering / Animation**
  - [NEW] [manifest.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/animation/manifest.py)
  - [MODIFY] [renderers.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/renderers.py)
  - [MODIFY] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/animation/__init__.py)

#### Assets / Config Changes
- [x] **Component: Assets**
  - [NEW] [rat.json](file:///c:/ieu/projects/pointAndClick/assets/sprites/animals/rat.json)
  - [MODIFY] [room_alley.json](file:///c:/ieu/projects/pointAndClick/assets/data/scenes/room_alley.json)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] [test_manifest_sprite.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_manifest_sprite.py)

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/test_manifest_sprite.py`
- [x] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements.

### 3. Test & Verification Output
```bash
tests/functional/unit/test_manifest_sprite.py::test_manifest_spritesheet_parsing PASSED [ 33%]
tests/functional/unit/test_manifest_sprite.py::test_manifest_spritesheet_invalid_action PASSED [ 66%]
tests/functional/unit/test_manifest_sprite.py::test_manifest_spritesheet_not_found PASSED [100%]

====================== 64 passed, 116 warnings in 16.40s ======================

  Point & Click Adventure - QA Check
  [PASS]  Ruff Format Check
  [PASS]  Ruff Lint Check
  [PASS]  Pyright Type Check
  [PASS]  Pytest + Coverage
  All checks passed!
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-048-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
