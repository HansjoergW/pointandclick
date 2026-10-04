---
id: TASK-131
title: Standardize YAML Flow Coordinates and Editor Formatting
type: task
status: in_progress
task_type: HARNESS_OPTIMIZATION
description: Standardize all 2D coordinates in YAML files to compact flow sequences [x, y], configure VS Code YAML formatting, enforce via compliance test and document in guidelines.
tags: [task, yaml, coordinates, formatting, compliance, vscode]
conversation_id: "b4d86b6a-0900-4d6d-80d1-8ba845efa33e"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-131: Standardize YAML Flow Coordinates and Editor Formatting

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): null
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `b4d86b6a-0900-4d6d-80d1-8ba845efa33e`
  - **Design & Thought Log:** null
  - **Archive Package:** null

---

## SECTION I: WHAT (Design & Specification)

### 1. Goal & Context
Currently, 2D coordinates in YAML files (walkbox polygons, hotspot polygons, waypoints, start points, and entrances) are inconsistently formatted. In particular, nested block lists such as:
```yaml
polygon:
  - - 296
    - 48
  - - 350
    - 48
```
create excessive vertical whitespace and are difficult to read and edit. Furthermore, VS Code settings lack dedicated `[yaml]` formatting configuration, leading to divergence between manual editor formatting and programmatic/agent edits.

The goal of this task is to establish a robust, 4-layer enforcement system ensuring that both the Agent and human developers consistently use compact flow sequences `[<x>, <y>]` for 2D coordinates:
1. **Editor Configuration:** Configure [.vscode/settings.json](file:///c:/ieu/projects/pointAndClick/.vscode/settings.json) to format YAML files consistently with Prettier.
2. **Agent Constitution & Guidelines:** 
   - Add explicit guideline rule `DOC-AST-003` in [docs/engineering/guidelines/document/asset_catalog_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/document/asset_catalog_guideline.md) requiring `[<x>, <y>]` flow sequences for all coordinates.
   - Update [.agents/AGENTS.md](file:///c:/ieu/projects/pointAndClick/.agents/AGENTS.md) Section 8 with strict directives for the Agent.
3. **Automated Compliance Test:** Implement `tests/compliance/data/test_yaml_coordinate_format.py` (marked with `@pytest.mark.compliance("DOC-AST-003-C-01")`) to verify that no `.yaml` or `.yml` file in `demo_game/` or `src/` contains nested coordinate block lists (`- - <num>`).
4. **Data Migration:** Migrate all existing scene YAML files in `demo_game/assets/data/scenes/` to the new compact format.

### 2. Concrete Requirements & Acceptance Criteria
- **AC1:** [.vscode/settings.json](file:///c:/ieu/projects/pointAndClick/.vscode/settings.json) defines formatting rules for `[yaml]` (using `esbenp.prettier-vscode` with `formatOnSave`).
- **AC2:** Guideline rule `DOC-AST-003` is created in `docs/engineering/guidelines/document/asset_catalog_guideline.md` with descriptions, Good/Bad examples, and test checklist items.
- **AC3:** [.agents/AGENTS.md](file:///c:/ieu/projects/pointAndClick/.agents/AGENTS.md) Section 8 explicitly mandates compact flow coordinates `[<x>, <y>]` for all YAML coordinate definitions.
- **AC4:** A dedicated compliance test `tests/compliance/data/test_yaml_coordinate_format.py` validates all `.yaml`/`.yml` files across the repository, flagging any nested block lists (`- - <num>`).
- **AC5:** All scenes in `demo_game/assets/data/scenes/` (`room_alley.yaml`, `room_inside.yaml`, `room_street.yaml`, `room_wide_street.yaml`) format walkboxes, hotspots, entrances, and start points using compact flow coordinates `[x, y]`.
- **AC6:** Full QA suite (`poetry run python run_qa.py`) passes with 100% green tests, type checks, and compliance checks.

### 3. Work Packages & Target Artifacts
- **WP1: Editor & Guideline Standards**
  - Target Files:
    - [.vscode/settings.json](file:///c:/ieu/projects/pointAndClick/.vscode/settings.json)
    - [docs/engineering/guidelines/document/asset_catalog_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/document/asset_catalog_guideline.md)
    - [.agents/AGENTS.md](file:///c:/ieu/projects/pointAndClick/.agents/AGENTS.md)
- **WP2: Compliance Test Implementation**
  - Target Files:
    - `tests/compliance/data/test_yaml_coordinate_format.py`
- **WP3: Scene YAML Data Migration**
  - Target Files:
    - [demo_game/assets/data/scenes/room_alley.yaml](file:///c:/ieu/projects/pointAndClick/demo_game/assets/data/scenes/room_alley.yaml)
    - [demo_game/assets/data/scenes/room_inside.yaml](file:///c:/ieu/projects/pointAndClick/demo_game/assets/data/scenes/room_inside.yaml)
    - [demo_game/assets/data/scenes/room_street.yaml](file:///c:/ieu/projects/pointAndClick/demo_game/assets/data/scenes/room_street.yaml)
    - [demo_game/assets/data/scenes/room_wide_street.yaml](file:///c:/ieu/projects/pointAndClick/demo_game/assets/data/scenes/room_wide_street.yaml)
- **WP4: QA & Verification**
  - Target Commands:
    - `poetry run pytest tests/compliance/data/test_yaml_coordinate_format.py`
    - `poetry run python run_qa.py`

---

## SECTION II: HOW (Implementation Details)

### 1. Architectural & Configuration Changes
- **VS Code Editor Formatter (`.vscode/settings.json`):**
  - Added dedicated `[yaml]` block setting `esbenp.prettier-vscode` with `formatOnSave: true`.
- **Engineering Guidelines (`docs/engineering/guidelines/document/asset_catalog_guideline.md`):**
  - Added rule `DOC-AST-003 YAML Flow Coordinate Formatting` with descriptions, Good/Bad examples, and checklist item `DOC-AST-003-C-01`.
- **Agent Directives (`.agents/AGENTS.md`):**
  - Added strict policy in Section 8 mandating compact flow coordinates `[<x>, <y>]` (or `- [<x>, <y>]`) for all 2D coordinates in YAML/YML files and forbidding multi-line block sequences (`- - <num>`).
- **Automated Compliance Check (`tests/compliance/document/test_yaml_coordinate_format.py`):**
  - Implemented compliance test `test_yaml_coordinate_flow_format` decorated with `@pytest.mark.compliance("DOC-AST-003-C-01")`. Scans all `.yaml` and `.yml` files in the repository for forbidden nested block lists.
- **Demo Game Asset Migration:**
  - Migrated scene coordinate definitions to compact flow format `[x, y]`:
    - `demo_game/assets/data/scenes/room_alley.yaml` (walkbox, waypoints, start_point, entrances, hotspots)
    - `demo_game/assets/data/scenes/room_inside.yaml` (walkbox, start_point, entrances, hotspots)
    - `demo_game/assets/data/scenes/room_street.yaml` (drawbox, waypoints, center, start_point, walkbox, entrances, hotspots, cutscenes)
    - `demo_game/assets/data/scenes/room_wide_street.yaml` (drawings, waypoints, audio emitters, start_point, walkbox, entrances, hotspots)
  - Migrated sprite manifest frame definitions to flow format `[x, y]`:
    - `demo_game/assets/sprites/animals/bat.yaml`
    - `demo_game/assets/sprites/animals/rat.yaml`
    - `demo_game/assets/sprites/objects/ring.yaml`
    - `demo_game/assets/sprites/objects/smoke.yaml`

### 2. Files Modified & Created
- Created: `tests/compliance/document/test_yaml_coordinate_format.py`
- Modified: `.vscode/settings.json`
- Modified: `.agents/AGENTS.md`
- Modified: `docs/engineering/guidelines/document/asset_catalog_guideline.md`
- Modified: `demo_game/assets/data/scenes/room_alley.yaml`
- Modified: `demo_game/assets/data/scenes/room_inside.yaml`
- Modified: `demo_game/assets/data/scenes/room_street.yaml`
- Modified: `demo_game/assets/data/scenes/room_wide_street.yaml`
- Modified: `demo_game/assets/sprites/animals/bat.yaml`
- Modified: `demo_game/assets/sprites/animals/rat.yaml`
- Modified: `demo_game/assets/sprites/objects/ring.yaml`
- Modified: `demo_game/assets/sprites/objects/smoke.yaml`
- Modified: `docs/product/architecture/test_index.json`

---

## SECTION III: QA (Quality Assurance)

### 1. Acceptance Criteria Verification
- [x] **AC1 (.vscode/settings.json):** `[yaml]` block configured with `esbenp.prettier-vscode` and `formatOnSave`.
- [x] **AC2 (DOC-AST-003):** Guideline added in `docs/engineering/guidelines/document/asset_catalog_guideline.md`.
- [x] **AC3 (AGENTS.md Section 8):** Strict instruction added for the Agent.
- [x] **AC4 (Compliance Test):** `tests/compliance/document/test_yaml_coordinate_format.py` passes and flags any nested block lists.
- [x] **AC5 (Scene & Sprite YAML Migration):** All demo scenes and sprite manifests converted to compact flow sequences.
- [x] **AC6 (Full QA Gate):** `poetry run python run_qa.py` passed with 100% green checks.

### 2. Quality Gate Results
- **Framework Formatting (Ruff):** PASSED
- **Framework Linting (Ruff):** PASSED
- **Framework Type Checking (Pyright):** PASSED
- **Framework Functional Tests (Pytest, 465 passed):** PASSED
- **Framework Compliance Tests (Pytest, 44 passed):** PASSED
- **Demo Game Linting & Formatting:** PASSED
- **Demo Game Type Checking (Pyright):** PASSED
- **Demo Game Functional & Compliance Tests (7 passed):** PASSED

