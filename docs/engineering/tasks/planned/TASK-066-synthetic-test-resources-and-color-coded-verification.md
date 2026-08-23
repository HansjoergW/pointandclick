# TASK-066: Synthetic Test Resources and Color-Coded Frame Verification

## metadata
- **Status:** PLANNED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Requirement:
  - Bug Report:
  - ADR (Architecture Decision Record):
  - Active Guidelines: [layers_module_guideline.md](../../guidelines/architecture/layers_module_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a89549e1-ed44-4ef5-93ea-b716765850f6`
  - **Design & Thought Log:** [TASK-066-thoughts.md](../../../scratch/TASK-066-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-066-logs.zip](./TASK-066-logs.zip) (Created during archiving)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Decouple the functional and visual test suite from real production assets (`assets/`) by introducing a dedicated synthetic test asset generation pipeline and color-coded test resources under `tests/resources/`. Implement a deterministic color encoding scheme for background/foreground layers, interactive objects, and character spritesheets (row/col cell matrix encoded via RGB channels). Provide helper utilities for headless/visual pixel assertion and snapshot calculation to enable fast, robust, and math-predictable visual testing.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Synthetic Resource Generator (`tests/resources/generator.py` or script/fixture):**
  - Ability to generate standardized, deterministic PNG test assets with exact RGB(A) colors without compression artifacts (lossless PNG).
  - Backgrounds: Solid base color (e.g. RGB `(50, 50, 150)`) with distinct coordinate marker areas.
  - Foregrounds: Solid foreground color with precise transparent cutouts/openings (Alpha=0) revealing background layers.
  - Character Spritesheets (LPC/Grid-format): Each frame cell (e.g. 64x64 or 32x32) has a deterministic color encoding:
    - Left half of cell encodes Row (Direction/Action, e.g. `R = 20 * (row + 1)`).
    - Right half of cell encodes Column (Animation Frame, e.g. `G = 25 * (col + 1)`).
    - Optional border/indicator pixel for facing direction / ground-pivot.
  - Scenery / Static Objects: Distinct solid signature colors (e.g. Yellow for interactables, Magenta for pickups).
- [ ] **Test Resource Replacement:**
  - `tests/resources/` uses exclusively synthetic assets, completely decoupled from `assets/`.
  - JSON definitions in `tests/resources/data/` point to synthetic assets.
- [ ] **Assertion & Verification Utility (`tests/utils/pixel_verifier.py` or helper fixtures):**
  - `get_pixel_color(image_or_surface, x, y) -> tuple[int, int, int, int]`
  - `assert_pixel_matches(image_or_surface, x, y, expected_color, tolerance=0)`
  - Function to calculate expected frame/color given entity state (Row, Col, Layer, Screen Pos).
- [ ] **Visual Debugging Export:**
  - When visual assertions fail or when debug flag is set, actual and expected buffers can be exported to PNG artifacts for immediate visual comparison.
- [ ] **All existing tests pass** with updated synthetic fixtures and zero regression in `run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### A. Color Encoding Specification
| Asset / Element Type | Color Code / Encoding Scheme | Notes |
|---|---|---|
| **Background (Layer 0)** | Solid Dark Slate `(40, 60, 90, 255)` | Uniform, high contrast to sprites |
| **Foreground (Layer 2)** | Solid Charcoal `(30, 30, 30, 255)` with Alpha=0 cutouts | Tests z-ordering and foreground occlusions |
| **Static Objects (Pickups/Scenery)** | Base Color `(255, 200, 0, 255)` (Gold/Yellow) | Easy hotspot & bounding box detection |
| **NPC / Enemy Character** | Base Hue Pink/Purple `(200, 50, 200, 255)` + Frame Grid | Distinguishable from Player |
| **Player Character Spritesheet** | **Grid Matrix Encoding:**<br>- Pixel (0..W/2-1, 0..H): Red channel = `(row + 1) * 30`<br>- Pixel (W/2..W, 0..H): Green channel = `(col + 1) * 30`<br>- Bottom-center anchor pixel: Blue = `255` | 100% deterministic identification of active animation row & frame index in test assertions |

#### B. Directory & Module Layout
- `tests/resources/`
  - `generator.py` (Script / CLI / Module to regenerate test assets deterministically)
  - `sprites/` (Synthetic spritesheets: `player_synthetic.png`, `npc_synthetic.png`)
  - `backgrounds/` (Synthetic backgrounds & foregrounds: `bg_room_synthetic.png`, `fg_room_synthetic.png`)
  - `objects/` (Synthetic item & scenery icons)
  - `data/` (Updated test scene JSONs referencing synthetic assets)
- `tests/helpers/pixel_assert.py` (Test helpers for inspecting pixel colors and calculating expected colors)

#### C. Frozen Design Decisions
- **Asset Generation Library:** Use `Pillow` (PIL) for deterministic, lossless on-disk synthetic asset creation (`tests/resources/generator.py`).
- **Texture Filtering Mode:** Arcade textures in test environments use Nearest-Neighbor filtering (`GL_NEAREST`) to prevent bilinear color bleeding across pixel boundaries.
- **Storage Strategy:** Pre-generated synthetic PNGs are committed directly under `tests/resources/` for fast test execution, with `generator.py` available for repeatable rebuilds.
- **LPC Format Compatibility (Resolved):** Synthetic character spritesheets follow the standard LPC grid layout (64x64 cell dimensions, 4 directional rows, compatible walk/idle frame indices) to ensure 100% interoperability with existing animation controllers and sprite manifests without schema adjustments.
- **Two-Tier Render Verification (Resolved):**
  - *Tier 1 (Unit Level):* Pure in-memory Pillow composites for fast, headless mathematical layer and pixel assertions.
  - *Tier 2 (Integration Level):* Headless Arcade window / OpenGL framebuffer capture for end-to-end rendering and shader/viewport validation.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source & Resource Code Changes
- [ ] **Component: Synthetic Asset Pipeline & Resource Cleanup**
  - [NEW] [generator.py](file:///c:/ieu/projects/pointAndClick/tests/resources/generator.py)
  - [DELETE] Old copied production assets under `tests/resources/sprites/`, `tests/resources/backgrounds/`, `tests/resources/objects/`
  - [NEW] Synthetic PNG assets under `tests/resources/backgrounds/`, `tests/resources/sprites/`, `tests/resources/objects/`
  - [MODIFY] `tests/resources/data/` (Scene JSONs updated to reference synthetic assets)

#### Test Code Changes (New & Modified Tests)
- [ ] **Component: Test Helpers & Verifiers**
  - [NEW] [pixel_assert.py](file:///c:/ieu/projects/pointAndClick/tests/helpers/pixel_assert.py)
- [ ] **Component: Functional Tests**
  - [MODIFY] Existing scene & rendering functional tests to use synthetic assets and pixel assertions

### 3. Execution Log / Notes
*(To be populated during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Ruff Format & Lint:** `poetry run python -m ruff check src/ tests/`
- [ ] **Pyright:** `poetry run python -m pyright src/ tests/`
- [ ] **Pytest Execution:** `poetry run python -m pytest tests/ -v`
- [ ] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries and test isolation guidelines are respected.
- [ ] No production asset dependencies in `tests/`.
- [ ] Test coverage >= 90%.

### 3. Test & Verification Output
```bash
# Terminal output will be pasted here upon task execution
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-066-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
