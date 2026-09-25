---
id: TASK-131
title: Standardize YAML Flow Coordinates and Editor Formatting
type: task
status: ready_to_implement
task_type: REFACTORING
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
- **Status:** READY_TO_IMPLEMENT
- **Task Type:** REFACTORING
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

*(To be filled during task implementation)*

---

## SECTION III: QA (Quality Assurance)

*(To be filled during task implementation)*

