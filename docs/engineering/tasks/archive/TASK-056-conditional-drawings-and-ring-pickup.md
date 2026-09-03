---
id: TASK-056
title: Conditional Drawings, Dynamic Ring Pickup and Inventory Integration
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: "Support conditional visibility for scene drawings and hotspots bound to Ink story variables (`visible_if` condition), implement the animated ring pickup sequence via cutscene, add the ring/gem item to."
tags: [task, feature_implementation, conditional, drawings, ring, pickup]
conversation_id: dc9b5f45-91ce-4f64-aa2b-bf569ae16402
---

# TASK-056: Conditional Drawings, Dynamic Ring Pickup and Inventory Integration

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [docs/product/requirements/](file:///c:/ieu/projects/pointAndClick/docs/product/requirements/)
  - Bug Report: 
  - ADR (Architecture Decision Record): [docs/product/architecture/](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/)
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `dc9b5f45-91ce-4f64-aa2b-bf569ae16402`
  - **Design & Thought Log:** [TASK-056-thoughts.md](../../../scratch/TASK-056-thoughts.md)
  - **Execution Logs Archive:** [TASK-056-logs.zip](./TASK-056-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Support conditional visibility for scene drawings and hotspots bound to Ink story variables (`visible_if` condition), implement the animated ring pickup sequence via cutscene, add the ring/gem item to `items.json` using `assets/data/inventory/gem.png`, and update `main_story.ink` so picking up the ring adds it to the player inventory and hides it from the street scene.

### 2. Functional & Technical Acceptance Criteria
- [x] **Item Definition:** Item `ring` (or `gem_ring`) is defined in `assets/data/items.json` with icon `assets/data/inventory/gem.png`.
- [x] **Condition Binding:** Drawing models and hotspot models support an optional `visible_if: str | None` (or condition expression/variable name) in `scene.schema.json` and Pydantic models.
- [x] **Runtime Evaluation:** `SceneSection` and `SceneManager` check `visible_if` conditions against `InkRunner.get_variable()` (or fallback to inventory / default truthy evaluation). If false, the drawing is neither rendered nor updated, and the hotspot cannot be clicked/hovered.
- [x] **Ink Story & Pickup Logic:** `main_story.ink` defines `VAR has_gem_ring = false` and knot `pickup_ring` which sets `has_gem_ring = true` and emits event `# EVENT: ADD_ITEM(gem_ring)`.
- [x] **Cutscene & Hotspot:** In `room_street.json`, the `gem_ring` drawing has `visible_if: "!has_gem_ring"`, a dynamic hotspot `gem_ring_hotspot` triggers `cutscene:pickup_ring` (walk to ring, face left, evaluate `ink:pickup_ring`).
- [x] **Verification:** Full automated test coverage and compliance pass (`run_qa.py`).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:**
  - `scene.schema.json`: Added optional `visible_if` (string) to drawing items and `HotspotModel`.
  - `models.py`: Added `visible_if: str | None = Field(default=None)` to `DrawingBaseModel` and `HotspotModel`.
  - `items.json`: Added `gem_ring` item definition with icon `assets/data/inventory/gem.png`.
- **Interface & API Changes:**
  - `SceneManager.get_hotspot_at()`: Evaluates `evaluate_condition(hotspot.visible_if, condition_evaluator)` before returning hits.
  - `SceneSection.on_draw()` / `_update_scene_assets()`: Stores `(model, renderer)` tuples and evaluates `visible_if` dynamically against the condition evaluator.
  - `GameplayView`: Provides `evaluate_condition_variable()` connecting Ink variables and inventory fallback.
- **Design Decisions & Patterns:**
  - Kept narrative game state strictly in Ink (`main_story.ink`).
  - Condition evaluation resolves expressions like `"!has_gem_ring"`, `"not has_gem_ring"`, and `"has_gem_ring"` against `InkRunner.get_variable()`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Schema & Models**
  - [MODIFY] [scene.schema.json](file:///c:/ieu/projects/pointAndClick/data/schemas/scene.schema.json)
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/json/models.py)
  - [MODIFY] [items.json](file:///c:/ieu/projects/pointAndClick/assets/data/items.json)
- [x] **Component: Engine & View**
  - [MODIFY] [scene_manager.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/scene_manager.py)
  - [MODIFY] [scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/scene_section.py)
  - [MODIFY] [gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/game/views/gameplay_view.py)
  - [MODIFY] [main_story.ink](file:///c:/ieu/projects/pointAndClick/dialogue/main_story.ink)
  - [MODIFY] [room_street.json](file:///c:/ieu/projects/pointAndClick/assets/data/scenes/room_street.json)
  - [MODIFY] [room_inside.json](file:///c:/ieu/projects/pointAndClick/assets/data/scenes/room_inside.json)

#### Test Code Changes (New & Modified Tests)
- [x] **Functional Tests**
  - [NEW] [test_conditional_drawings_and_hotspots.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_conditional_drawings_and_hotspots.py)
  - [MODIFY] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py)

### 3. Execution Log / Notes
- Compiled `main_story.ink` with inklecate to update `main_story.json`.
- Implemented robust condition evaluation supporting variable negation (`!var_name` / `not var_name`).
- Implemented scale-aware relative bounding boxes (`get_relative_bounding_box(min_size=16.0)`) on `Entity` and `MovingEntity` so small scaled objects (e.g., the 0.1 scaled ring) have tight, proportional hitboxes with a 16px minimum click margin.
- Verified that the ring drawing disappears from the street once picked up and is stored in the player inventory.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **QA Suite:** `poetry run python run_qa.py` (Ruff Format, Ruff Lint, Pyright Type Check, Pytest + Coverage: 89 passed)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets >= 90%.

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure — QA Check
========================================================================
  [PASS]  Ruff Format Check
  [PASS]  Ruff Lint Check
  [PASS]  Pyright Type Check
  [PASS]  Pytest + Coverage (89 passed, 100% test success)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-056-logs.zip`.
- [ ] Update `Execution Logs Archive`.
- [ ] Move task to `docs/engineering/tasks/archive/`.
