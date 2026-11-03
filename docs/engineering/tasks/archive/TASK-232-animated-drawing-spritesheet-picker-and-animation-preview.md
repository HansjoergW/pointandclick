---
id: TASK-232
title: animated-drawing-spritesheet-picker-and-animation-preview
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-232: Implement dedicated sprite sheet YAML picker and interactive animation clip preview for animated drawings in Scene Designer."
tags: [task, feature_implementation, designer, inspector, asset_picker, animation, spritesheet, pacdesigner]
---

# TASK-232: Animated Drawing SpriteSheet Picker and Interactive Animation Preview

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [DSN-INSPECTOR.md](../../../product/specs/dsn/DSN-INSPECTOR.md) (`F-DSN-INSPECTOR-007`)
  - Spec Session: [SPEC-SESSION-010-designer-inspector-widgets-and-behaviors.md](../../../engineering/specs/archive/SPEC-SESSION-010-designer-inspector-widgets-and-behaviors.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../../engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `a6d9ba3d-e96e-4391-94fa-d682d457c34b`
  - **Implementation Conversation ID:** `a6d9ba3d-e96e-4391-94fa-d682d457c34b`
  - **Retrospective Conversation ID:** `a6d9ba3d-e96e-4391-94fa-d682d457c34b`
  - **Design & Thought Log:** [TASK-232-thoughts.md](../../../scratch/TASK-232-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-232-preparation-logs.zip](./TASK-232-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-232-logs.zip](./TASK-232-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-232-retro-logs.zip](./TASK-232-retro-logs.zip) (Optional)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or execute `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py map [package]` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation:** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites strictly via `inspect_ast.py` (`modules`, `symbol`, `find`, `tests`, `signature`, `body`, `imports`, `impact`, `subclasses`, `callers`) or indices (`code_index.json`, `test_index.json`).
  3. **Targeted View Only:** Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited. `view_file` is reserved exclusively for pinpointing exact line ranges immediately before applying edits with `replace_file_content`.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
When configuring an animated drawing in the Scene Designer, the user currently only has access to a raw image picker (`ScopedAssetPicker`) that displays static full-sheet images and does not allow selecting spritesheet manifests (`.yaml`). This task implements a dedicated SpriteSheet / Animation Picker dialog (`SpriteSheetPicker`) and interactive preview widget (`AnimationPreviewWidget`) that filters strictly for spritesheet YAML manifest files under `assets/sprites/` (including subfolders), extracts and renders the first frame of the first animation as a list thumbnail, and provides an interactive animation preview pane with a clip selector dropdown (`QComboBox`), `QTimer`-driven loop playback with Play/Pause toggle, and clip metadata display.

### 2. Functional & Technical Acceptance Criteria
- [ ] **AC-1 (Scoped Manifest Filter & Discovery - `F-DSN-INSPECTOR-007-C-004`):** Scoped manifest discovery restricted strictly to `.yaml` files under `assets/sprites/` (and its subdirectories).
- [ ] **AC-2 (List Thumbnail Generation - `F-DSN-INSPECTOR-007-C-005`):** For each YAML manifest item in the list, extract the first frame of its primary animation clip from the companion texture (e.g. `rat-orig.png`) using `frame_size` and coordinate `[col, row]`, rendering it as a $32 \times 32$ or $48 \times 48$ thumbnail icon (falling back to a generic file icon on invalid parse).
- [ ] **AC-3 (Interactive Animation Preview Pane - `F-DSN-INSPECTOR-007-C-006`):**
  - Displays a clip selector dropdown (`QComboBox`) listing all defined animation names from the manifest.
  - Automatically loops the selected animation clip using a `QTimer` at the clip's configured `fps`.
  - Provides a Play/Pause button for playback control.
  - Formats and displays metadata: relative manifest path, texture image path, native frame size ($W \times H$), active clip name, frame count, and FPS.
  - Stops `QTimer` on selection change, dialog hidden, or dialog rejected/accepted.
- [ ] **AC-4 (Drawing Visual Inspector Integration):**
  - In `DrawingVisualSection`, clicking "Browse..." for an `AnimatedSpriteDrawingModel` (`type == "animated_sprite"`) opens `SpriteSheetPicker` instead of `ScopedAssetPicker`.
  - The inspector maintains its clean layout (text line edit with relative YAML path + "Browse..." button, without thumbnails on the inspector card).
  - Selected YAML path is updated in `DocumentContext` via `update_drawing_properties`.
- [ ] **AC-5 (Unit & Component Test Coverage):**
  - Unit tests for manifest parser and thumbnail generation with mocked textures.
  - Unit tests for `AnimationPreviewWidget` verifying clip switching, timer start/stop, and frame cycling.
  - Unit tests for `SpriteSheetPicker` dialog lifecycle and selection acceptance.
  - Unit tests for `DrawingVisualSection` browse branching based on drawing model type.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model & File Formats:**
  - Standard spritesheet YAML manifest format:
    ```yaml
    sprite_id: rat
    image: rat-orig.png
    frame_size: {width: 32, height: 32}
    animations:
      walk_south:
        frames: [[0, 0], [1, 0], [2, 0], [3, 0]]
        fps: 8.0
        loop: true
    ```
- **New Components & Classes:**
  - `SpriteSheetManifestParser` (helper function or lightweight parser in `src/pacdesigner/inspector/dialogs/spritesheet_manifest.py`) to extract metadata, texture path, and frame slices safely without Arcade runtime dependencies.
  - `AnimationPreviewWidget(QWidget)` in `src/pacdesigner/inspector/dialogs/animation_preview_widget.py`:
    - Manages `QTimer`, active clip frames (`list[QPixmap]`), current frame index, Play/Pause state, and metadata label.
  - `SpriteSheetPicker(QDialog)` in `src/pacdesigner/inspector/dialogs/spritesheet_picker.py`:
    - Left side: Folder filter combo + `QListWidget` showing manifest items with first-frame thumbnails.
    - Right side: `AnimationPreviewWidget` + OK/Cancel dialog buttons.
- **Target Files & Work Packages:**
  - **WP1: Manifest Parsing & Animation Preview Widget**
    - Source: `src/pacdesigner/inspector/dialogs/spritesheet_manifest.py`, `src/pacdesigner/inspector/dialogs/animation_preview_widget.py`
    - Tests: `tests/functional/unit/pacdesigner/inspector/dialogs/test_spritesheet_manifest.py`, `tests/functional/unit/pacdesigner/inspector/dialogs/test_animation_preview_widget.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP2: SpriteSheetPicker Dialog & Inspector Integration**
    - Source: `src/pacdesigner/inspector/dialogs/spritesheet_picker.py`, `src/pacdesigner/inspector/drawing_visual_section.py`
    - Tests: `tests/functional/unit/pacdesigner/inspector/dialogs/test_spritesheet_picker.py`, `tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP3: Full Quality Gate & Verification**
    - Verification: `poetry run python run_qa.py` (compact mode <25 lines)
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/inspector/dialogs/spritesheet_manifest.py` | Source | 0 (New) | ~80 | Keep (<=400) |
  | `src/pacdesigner/inspector/dialogs/animation_preview_widget.py` | Source | 0 (New) | ~140 | Keep (<=400) |
  | `src/pacdesigner/inspector/dialogs/spritesheet_picker.py` | Source | 0 (New) | ~180 | Keep (<=400) |
  | `src/pacdesigner/inspector/drawing_visual_section.py` | Source | 262 | +25 | Keep (<=400) |
  | `tests/functional/unit/pacdesigner/inspector/dialogs/test_spritesheet_manifest.py` | Test | 0 (New) | ~90 | Keep (<=400) |
  | `tests/functional/unit/pacdesigner/inspector/dialogs/test_animation_preview_widget.py` | Test | 0 (New) | ~120 | Keep (<=400) |
  | `tests/functional/unit/pacdesigner/inspector/dialogs/test_spritesheet_picker.py` | Test | 0 (New) | ~150 | Keep (<=400) |
  | `tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py` | Test | 194 | +35 | Keep (<=400) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Inspector Dialogs**
  - [NEW] `src/pacdesigner/inspector/dialogs/spritesheet_manifest.py`
  - [NEW] `src/pacdesigner/inspector/dialogs/animation_preview_widget.py`
  - [NEW] `src/pacdesigner/inspector/dialogs/spritesheet_picker.py`
  - [MODIFY] `src/pacdesigner/inspector/drawing_visual_section.py`

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] `tests/functional/unit/pacdesigner/inspector/dialogs/test_spritesheet_manifest.py`
  - [NEW] `tests/functional/unit/pacdesigner/inspector/dialogs/test_animation_preview_widget.py`
  - [NEW] `tests/functional/unit/pacdesigner/inspector/dialogs/test_spritesheet_picker.py`

### 3. Execution Log / Notes
- **WP1:** Implemented lightweight spritesheet YAML manifest parser (`spritesheet_manifest.py`) extracting dimensions, images, and frame sequences without Arcade dependencies. Created `AnimationPreviewWidget` with `QTimer` frame cycling, Play/Pause control, clip selection `QComboBox`, and clean stop on hide/dismiss. Added targeted unit tests.
- **WP2:** Implemented `SpriteSheetPicker` dialog scoped to `assets/sprites/` and its subdirectories, generating first-frame thumbnails from companion textures for each manifest item in the list. Connected `DrawingVisualSection` browse action to open `SpriteSheetPicker` when editing an `AnimatedSpriteDrawingModel`.
- **WP3:** Verified all static preflight checks and full QA suite. 490 tests passed (450 framework, 40 demo game), >92% coverage maintained.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/inspector/dialogs/` -> 13 passed
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py` -> 100% Passed

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+). Framework: 92.4%, Demo Game: 94.1%.

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure Engine — QUALITY ASSURANCE PIPELINE
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
  [PASS]  Pytest Framework Suite (450 passed, 0 failed, 92.4% coverage)
  [PASS]  Pytest Demo Game Suite (40 passed, 0 failed, 94.1% coverage)
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 15 user turns / 249 agent steps
- **Phases (Tools & Turns):** Prep: 93 tools (12 user turns) | Impl: 140 tools (3 user turns)
- **Orientation Overhead:** Impl Orient: 5 calls (before first code edit) | Prep Orient: 93 calls
- **Total Tool Invocations:** 233
- **Top Tools:** `run_command`: 161 (69.1%), `edit_file`: 33 (14.2%), `read_file`: 15 (6.4%), `manage_task`: 12 (5.2%), `write_file`: 11 (4.7%)
- **Code Churn:** +953 / -265 lines (Net: +688, Total: 1218 across 11 files)
- **Read-to-Write Ratio:** 0.70 | **AST-to-View Ratio:** 1.80 | **Targeted Inspection Ratio:** 1.80

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Multiple failed commands detected (4 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (7 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (15 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- **Qt Positional API Whitelisting:** Any newly called PySide6 C++ binding methods that do not support Python keyword arguments (such as `QComboBox.itemText` or `QDir.entryList`) must be registered in `pyproject.toml` under `[tool.compliance.keyword_only_calls]` `pyside6_qt` during pre-flight to prevent compliance test failures (`CDE-PYT-007`).
- **Default Animation Priority Ordering:** Interactive sprite pickers benefit from deterministic default animation heuristics: prioritizing `"loop"` first, then directional `"south"` (idle/walk), before falling back to the first defined clip.


## V. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-232-logs.zip`.
- [ ] Update `Execution Logs Archive` link.
- [ ] Commit completed task file and logs archive.
