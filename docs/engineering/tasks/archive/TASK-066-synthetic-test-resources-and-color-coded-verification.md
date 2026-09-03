---
id: TASK-066
title: Synthetic Test Resources and Color-Coded Frame Verification
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: "Decouple the functional and visual test suite from real production assets (`assets/`) by introducing a dedicated synthetic test asset generation pipeline and color-coded test resources under `tests/re."
tags: [task, feature_implementation, synthetic, test, resources, color]
conversation_id: a89549e1-ed44-4ef5-93ea-b716765850f6
---

# TASK-066: Synthetic Test Resources and Color-Coded Frame Verification

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Requirement:
  - Bug Report:
  - ADR (Architecture Decision Record):
  - Active Guidelines: [layers_module_guideline.md](../../guidelines/architecture/layers_module_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a89549e1-ed44-4ef5-93ea-b716765850f6`
  - **Design & Thought Log:** [TASK-066-thoughts.md](../../../scratch/TASK-066-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-066-logs.zip](./TASK-066-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Decouple the functional and visual test suite from real production assets (`assets/`) by introducing a dedicated synthetic test asset generation pipeline and color-coded test resources under `tests/resources/`. Implement a deterministic color encoding scheme for background/foreground layers, interactive objects, and character spritesheets (row/col cell matrix encoded via RGB channels). Provide helper utilities for headless/visual pixel assertion and snapshot calculation to enable fast, robust, and math-predictable visual testing.

### 2. Functional & Technical Acceptance Criteria
- [x] **Synthetic Resource Generator (`tests/resources/generator.py`):**
  - Ability to generate standardized, deterministic PNG test assets with exact RGB(A) colors without compression artifacts (lossless PNG).
  - Backgrounds: Solid base colors (`COLOR_BG_PRIMARY`, `COLOR_BG_SECONDARY`).
  - Foregrounds: Solid foreground color with precise transparent cutouts/openings (Alpha=0) revealing background layers (`COLOR_FG_PRIMARY`).
  - Character Spritesheets (LPC/Grid-format): Each frame cell (64x64) has a deterministic color encoding:
    - Left half of cell encodes Row (Direction/Action, `R = min(255, (row + 1) * 10)`).
    - Right half of cell encodes Column (Animation Frame, `G = min(255, (col + 1) * 15)`).
    - Ground pivot anchor pixel at bottom-center: White `(255, 255, 255, 255)`.
  - Scenery / Static Objects: Distinct solid signature colors (`COLOR_OBJECT_STATIC_BOX`, `COLOR_ITEM_KEY_PRIMARY`, `COLOR_ITEM_KEY_SECONDARY`, `COLOR_ITEM_COLLECTIBLE`).
- [x] **Test Resource Replacement:**
  - `tests/resources/` uses exclusively synthetic assets, completely decoupled from `assets/`.
  - JSON definitions in `tests/resources/data/` point to synthetic assets.
- [x] **Assertion & Verification Utility (`tests/helpers/pixel_assert.py`):**
  - `get_pixel_color(image_or_path, x, y) -> tuple[int, int, int, int]`
  - `assert_pixel_color(image_or_path, x, y, expected_color, tolerance=0, debug_export_path=None)`
  - `calculate_lpc_expected_color(row, col, cell_x, cell_y, frame_width, frame_height, base_blue)`
- [x] **Visual Debugging Export:**
  - When visual assertions fail, actual and expected buffers can be exported to PNG artifacts for immediate visual comparison.
- [x] **All existing tests pass** with updated synthetic fixtures and zero regression in `run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### A. Color Encoding Specification
| Asset / Element Type | Color Code / Encoding Scheme | Notes |
|---|---|---|
| **Background: Primary (Layer 0)** | `COLOR_BG_PRIMARY` = `(40, 60, 90, 255)` | Dark Slate Blue base layer |
| **Background: Secondary (Layer 0)** | `COLOR_BG_SECONDARY` = `(50, 40, 60, 255)` | Dark Purple base layer |
| **Foreground: Primary (Layer 2)** | `COLOR_FG_PRIMARY` = `(30, 30, 30, 255)` with Alpha=0 cutouts | Tests z-ordering and foreground occlusions |
| **Cutout / Openings** | `COLOR_TRANSPARENT` = `(0, 0, 0, 0)` | Alpha=0 cutout |
| **Static Box Obstacle** | `COLOR_OBJECT_STATIC_BOX` = `(255, 200, 0, 255)` | Gold/Yellow static scenery object |
| **Player Character Spritesheet** | **Grid Matrix Encoding:**<br>- Left half: Red channel = `(row + 1) * 10`<br>- Right half: Green channel = `(col + 1) * 15`<br>- Blue channel = `180`<br>- Bottom-center anchor pixel = `(255, 255, 255, 255)` | 100% deterministic identification of active animation row & frame index in test assertions |
| **NPC Character Spritesheet** | Grid matrix encoding with base blue = `50` | Distinguishable from Player |

#### B. Directory & Module Layout
- `tests/resources/`
  - `generator.py` (Script / module to regenerate test assets deterministically)
  - `test_constants.py` (Central source of truth for test RGBA colors and dimensions)
  - `sprites/` (Synthetic spritesheets: `player/player_sheet.png`, `characters/npc_sheet.png`, `animated/*_sprite.json/.png`)
  - `backgrounds/` (`bg_scene_primary.png`, `bg_scene_secondary.png`, `fg_scene_primary.png`)
  - `objects/` (`static_box.png`)
  - `data/` (`items.json`, `scenes/scene_primary.json`, `scenes/scene_secondary.json`)
- `tests/helpers/pixel_assert.py` (Test helpers for inspecting pixel colors and calculating expected colors)

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source & Resource Code Changes
- [x] **Component: Synthetic Asset Pipeline & Resource Cleanup**
  - [NEW] [generator.py](file:///c:/ieu/projects/pointAndClick/tests/resources/generator.py)
  - [NEW] [test_constants.py](file:///c:/ieu/projects/pointAndClick/tests/resources/test_constants.py)
  - [DELETE] Old copied production assets under `tests/resources/sprites/`, `tests/resources/backgrounds/`, `tests/resources/objects/`
  - [NEW] Streamlined synthetic PNG assets under `tests/resources/backgrounds/`, `tests/resources/sprites/`, `tests/resources/objects/`, `tests/resources/data/inventory/`
  - [MODIFY] `tests/resources/data/` (`scene_primary.json`, `scene_secondary.json`, `items.json`)
  - [MODIFY] [animated_sprite.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/drawables/animated_sprite.py) (Fallback for relative sprite paths using `scene_manager.assets_path`)

#### Test Code Changes (New & Modified Tests)
- [x] **Component: Test Helpers & Verifiers**
  - [NEW] [pixel_assert.py](file:///c:/ieu/projects/pointAndClick/tests/helpers/pixel_assert.py)
- [x] **Component: Functional & Integration Tests**
  - [NEW] [test_synthetic_resources.py](file:///c:/ieu/projects/pointAndClick/tests/functional/integration/pacframework/rendering/test_synthetic_resources.py)
  - [MODIFY] [test_scene_manager.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/scene/test_scene_manager.py)
  - [MODIFY] [test_scene_manager_conditions.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/scene/test_scene_manager_conditions.py)
  - [MODIFY] [test_scene_section.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/scene/test_scene_section.py)
  - [MODIFY] [test_loader.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/json/test_loader.py)
  - [MODIFY] [test_cutscene_runner.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/narrative/test_cutscene_runner.py)
  - [MODIFY] [test_inventory.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/scene/test_inventory.py)
  - [MODIFY] [test_inventory_ui.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/ui/test_inventory_ui.py)
  - [MODIFY] [test_manifest.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/rendering/animation/test_manifest.py)
  - [MODIFY] [test_pac_gameplay_view.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/views/test_pac_gameplay_view.py)
  - [MODIFY] [test_scene_transition_flow.py](file:///c:/ieu/projects/pointAndClick/tests/functional/integration/pacframework/core/scene/test_scene_transition_flow.py)
  - [MODIFY] [test_dynamic_hotspot_condition_flow.py](file:///c:/ieu/projects/pointAndClick/tests/functional/integration/pacframework/core/scene/test_dynamic_hotspot_condition_flow.py)
  - [MODIFY] [test_dynamic_scenery_pipeline_flow.py](file:///c:/ieu/projects/pointAndClick/tests/functional/integration/pacframework/core/components/test_dynamic_scenery_pipeline_flow.py)
  - [MODIFY] [test_gameplay_loop.py](file:///c:/ieu/projects/pointAndClick/tests/functional/integration/game/views/test_gameplay_loop.py)

#### Documentation Changes
- [x] **Component: Architecture Specification**
  - [NEW] [synthetic_test_assets.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/synthetic_test_assets.md)

### 3. Execution Log / Notes
- Created Pillow-based synthetic asset generator `tests/resources/generator.py` supporting deterministic solid layers, transparent cutouts, LPC row/col color encoded sheets (R=row, G=col), and custom manifest sheets.
- Decoupled `tests/resources/` completely from production `assets/` and established clean semantic test naming (`scene_primary`, `scene_secondary`, `item_key_primary`, `static_box`, etc.).
- Verified mathematical frame color calculation and assertions via `tests/helpers/pixel_assert.py`.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Ruff Format & Lint:** `poetry run python -m ruff check src/ tests/`
- [x] **Pyright:** `poetry run python -m pyright src/`
- [x] **Pytest Execution:** `poetry run python -m pytest tests/ -v`
- [x] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries and test isolation guidelines are respected.
- [x] No production asset dependencies in `tests/`.
- [x] Test coverage >= 90% (Total: 92.11%).

### 3. Test & Verification Output
```bash
========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check
  [PASS]  Ruff Lint Check
  [PASS]  Pyright Type Check
  [PASS]  Pytest Execution (159 passed, 120 warnings in 15.12s)
  [PASS]  Coverage Thresholds (Total: 92.11%, Target: > 90%)
  [PASS]  Branch Safety Check (No direct src/tests changes on main)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [x] Zip the conversation log folder to `TASK-066-logs.zip` and place it in the same directory as this file.
- [x] Update the `Execution Logs Archive` link in the metadata section of this document.
- [x] Commit the completed task markdown file and the zipped logs archive to version control.
