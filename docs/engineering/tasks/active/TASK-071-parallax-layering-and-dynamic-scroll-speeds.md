# TASK-071: Parallax Layering & Dynamic Scroll Speeds

## metadata
- **Status:** IN_PROGRESS
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [REQ-071-parallax-layering.md](../../product/requirements/REQ-071-parallax-layering.md)
  - Bug Report: 
  - ADR (Architecture Decision Record): [docs/product/architecture/viewport_and_cameras.md](../../product/architecture/viewport_and_cameras.md)
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `fdc504af-1142-4d4d-8b5a-f36e2606b04f`
  - **Execution Logs Archive:** [TASK-071-logs.zip](./TASK-071-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Implement a multi-layer parallax scrolling architecture in `pacframework`. Support arbitrary background, midground, and foreground layers with individual horizontal/vertical scroll speed factors (`scroll_factor_x`, `scroll_factor_y`), Z-indexing, and optional texture tiling (`repeat_x`). Extend `room_wide_street.json` to showcase a 3-tier parallax environment with mountains in the far distance, a city building silhouette in the midground, and the active promenade / walkbox on the gameplay layer.

### 2. Functional & Technical Acceptance Criteria
- [ ] **AC-1 (Schema & Models):** `SceneryLayerModel` added to `src/pacframework/core/json/models.py` and `data/schemas/scene.schema.json` with fields:
  - `id: str`
  - `image: str`
  - `z_index: int` (default: `< 0` for backgrounds, `> 0` for foregrounds)
  - `scroll_factor_x: float = 1.0`
  - `scroll_factor_y: float = 1.0`
  - `repeat_x: bool = False`
  - `repeat_y: bool = False`
  - `offset_x: float = 0.0`
  - `offset_y: float = 0.0`
  - `visible_if: str | None = None`
- [ ] **AC-2 (Mathematical Parallax Offsets):** `SceneSection` computes layer positions based on camera center and design resolution:
  $$\text{render\_offset\_x} = (\text{cam\_x} - \text{virtual\_width}/2) \times (1.0 - \text{scroll\_factor\_x})$$
  $$\text{render\_offset\_y} = (\text{cam\_y} - \text{virtual\_height}/2) \times (1.0 - \text{scroll\_factor\_y})$$
- [ ] **AC-3 (Rendering Order & Depth):**
  1. Negative Z-index layers (`z_index < 0`, ascending order with parallax offset).
  2. Gameplay layer (`z_index == 0`, sorted descending by ground pivot Y: player, animated sprites, stationary scenery).
  3. Positive Z-index layers (`z_index > 0`, ascending order with parallax offset).
  4. Debug overlay (walkbox, hotspots, obstacle outlines).
- [ ] **AC-4 (Horizontal Tiling):** If `repeat_x` is true, the texture is drawn repeated across the visible camera viewport to avoid empty voids.
- [ ] **AC-5 (Scene Showcase - `room_wide_street.json`):**
  - Layer 1 (Far background): Mountain ridge / sky (`z_index: -20`, `scroll_factor_x: 0.2`, `scroll_factor_y: 0.0`, `repeat_x: true`).
  - Layer 2 (Midground): Building skyline (`z_index: -10`, `scroll_factor_x: 0.6`, `scroll_factor_y: 0.0`).
  - Layer 3 (Gameplay / Promenade): Main street surface & walkbox (`scroll_factor_x: 1.0`, `scroll_factor_y: 1.0`).
- [ ] **AC-6 (Quality Gate):** Full compliance with tests and `run_qa.py` (formatting, linting, type-checking, >= 90% total coverage).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Models:**
  - `SceneryLayerModel` in `src/pacframework/core/json/models.py`.
  - `SceneryModel.layers: list[SceneryLayerModel] = Field(default_factory=list)`.
  - Update `data/schemas/scene.schema.json` with the new layer definitions.
- **SceneSection Rendering Pipeline:**
  - `_layer_textures: dict[str, arcade.Texture]` caching layer textures.
  - `draw_layers(z_predicate, cam_pos)` helper executing offset/tiled draw calls.
- **Camera Integration:**
  - `SceneSection` accepts `camera_controller: CameraController | None = None` (or queries camera position via callback / property) to compute parallax offsets accurately.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Core JSON Models & Schema**
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/json/models.py)
  - [MODIFY] [scene.schema.json](file:///c:/ieu/projects/pointAndClick/data/schemas/scene.schema.json)
- [ ] **Component: Scene Rendering**
  - [MODIFY] [scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/scene_section.py)
  - [MODIFY] [pac_gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/views/pac_gameplay_view.py)
- [ ] **Component: Game Data & Assets**
  - [MODIFY] [room_wide_street.json](file:///c:/ieu/projects/pointAndClick/assets/data/scenes/room_wide_street.json)
  - [NEW] Background layer image assets (mountains, buildings) under `assets/backgrounds/`

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit & Functional Tests**
  - [NEW] [test_parallax_layering.py](file:///c:/ieu/projects/pointAndClick/tests/functional/rendering/test_parallax_layering.py)
  - [MODIFY] [test_scene_section.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/scene/test_scene_section.py)

### 3. Execution Log / Notes

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/ -v`
- [ ] **Static Code Analysis (Linting/Formatting/Types):** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets the framework's threshold requirements (>= 90% total, >= 80% per module).

### 3. Test & Verification Output
```bash
# Output of run_qa.py
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-071-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
