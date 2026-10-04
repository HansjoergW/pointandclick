---
id: TASK-086
title: Standardize Pydantic Schemas and Implement CLI Schema Exporter
type: task
status: completed
task_type: HARNESS_OPTIMIZATION
description: Establish Pydantic models as Single Source of Truth for all data formats, remove static schema files, and implement 'pac schema export' CLI command for on-demand JSON schema generation.
tags: [task, refactoring, schemas, pydantic, export, cli, pacframework]
conversation_id: "a2261e9b-904b-4195-90e0-65b3fd0453db"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-086: Standardize Pydantic Schemas and Implement CLI Schema Exporter

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a2261e9b-904b-4195-90e0-65b3fd0453db`
  - **Design & Thought Log:** [TASK-086-thoughts.md](../../../scratch/TASK-086-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-086-logs.zip](./TASK-086-logs.zip) (Created during archiving)


---

## I. WHAT (Definition & Scope)
<!--
To be filled out during the task planning phase and frozen after review. 
No modifications allowed during implementation without moving the task back to UNDER_REVIEW.
-->

### 1. Goal
Establish Pydantic models as the Single Source of Truth (SSOT) for all engine data structures (scenes, items, configs, sprites, i18n, asset catalog). Remove manually maintained static `.schema.json` files from `data/schemas/`, and implement a CLI command `pac schema export [--out-dir DIR]` to generate JSON schemas dynamically on demand for IDE autocompletion, language servers, and external tools.

### 2. Functional & Technical Acceptance Criteria
- [ ] Pydantic models serve as the sole source of truth for all data definitions and runtime validations across `pacframework`:
  - `SceneModel` (`pacframework.core.scene.models`)
  - `PACGameConfig` (`pacframework.core.engine.game_config`)
  - `ItemModel` & `InventoryDatabaseModel` (`pacframework.core.inventory.models`)
  - `SpriteManifestModel` (`pacframework.rendering.animation.models` or `manifest.py`)
  - `I18nManifest` (`pacframework.core.i18n.models`)
  - `AssetCatalogModel` (`pacframework.core.assets.models`)
- [ ] Static schema files under `data/schemas/` are removed from the repository.
- [ ] CLI command group `pac schema` with subcommand `pac schema export [--out-dir <PATH>] [--schema <NAME>]` is implemented in `src/pacframework/cli/commands/schema.py` and registered in `src/pacframework/cli/main.py`.
- [ ] Export command outputs formatted, valid JSON schemas generated via Pydantic `model_json_schema()`, including schema titles, descriptions, and `$schema: "http://json-schema.org/draft-07/schema#"` or draft 2020-12 headers.
- [ ] If `--schema <NAME>` is provided, only the specified schema is exported; otherwise all registered schemas are exported.
- [ ] If `--out-dir` is not specified, default target directory is `data/schemas/` (creating the folder if it does not exist).
- [ ] Runtime validator functions in `src/pacframework/testing/validators.py` (`validate_asset_catalog`, etc.) and tests validate directly via Pydantic model validation (`model_validate`).
- [ ] Guidelines (`DOC-AST-001`, `ARC-LAY-001`) and tests referencing `data/schemas/` are updated to reflect the Pydantic SSOT and dynamic schema export.
- [ ] Unit tests for `pac schema export` are implemented under `tests/functional/unit/pacframework/cli/commands/test_schema.py`.
- [ ] 100% QA pass (`poetry run python run_qa.py`).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Schema Registry (`src/pacframework/cli/commands/schema.py` or `src/pacframework/core/schema_registry.py`):**
  - Registry mapping schema names to model classes and export filenames:
    - `"scene"` -> `SceneModel` -> `scene.schema.json`
    - `"game_config"` -> `PACGameConfig` -> `game_config.schema.json`
    - `"inventory"` -> `InventoryDatabaseModel` -> `inventory.schema.json`
    - `"sprite"` -> `SpriteManifestModel` -> `sprite.schema.json`
    - `"i18n"` -> `I18nManifest` -> `i18n.schema.json`
    - `"asset"` -> `AssetCatalogModel` -> `asset.schema.json`
- **CLI Command Syntax:**
  - `pac schema export [OPTIONS]`
  - Options:
    - `-o, --out-dir PATH`: Directory where generated schema files are written (default: `data/schemas`).
    - `-s, --schema TEXT`: Specific schema name to export (e.g. `scene`, `sprite`). If omitted, all schemas are exported.
    - `-h, --help`: Show help text.
- **Pydantic Model Additions / Adjustments:**
  - Introduce `InventoryDatabaseModel` (`items: list[ItemModel]`) in `pacframework.core.inventory.models`.
  - Introduce `SpriteManifestModel` in `pacframework.rendering.animation.models` (with `sprite_id`, `image`, `frame_size`, `animations`).
  - Introduce `AssetCatalogModel` in `pacframework.core.assets.models` (with `assets: list[AssetItemModel]`).
- **Validation Refactoring:**
  - `validate_asset_catalog` in `src/pacframework/testing/validators.py`: validates using `AssetCatalogModel.model_validate(assets_data)`.
- **Guidelines & Compliance Tests:**
  - Update `docs/engineering/guidelines/document/asset_catalog_guideline.md` (`DOC-AST-001`).
  - Update `docs/engineering/guidelines/architecture/layers_module_guideline.md` (`ARC-LAY-001`).
  - Update `tests/compliance/architecture/test_layers.py` (allow `data/schemas` to be empty or dynamically created, or allow `data/` to be optional).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: pacframework.core**
  - [NEW] `src/pacframework/core/assets/models.py` (`AssetItemModel`, `AssetCatalogModel`)
  - [NEW] `src/pacframework/core/assets/__init__.py`
  - [MODIFY] `src/pacframework/core/inventory/models.py` (`InventoryDatabaseModel`, updated `ItemModel`)
  - [NEW] `src/pacframework/rendering/animation/models.py` (`SpriteManifestModel`, `FrameSizeModel`, `AnimationConfigModel`)
- [x] **Component: pacframework.cli**
  - [NEW] `src/pacframework/cli/commands/schema.py` (`pac schema export`)
  - [MODIFY] `src/pacframework/cli/main.py` (registered `schema_group`)
- [x] **Component: pacframework.testing**
  - [MODIFY] `src/pacframework/testing/validators.py` (updated `validate_asset_catalog` to validate via Pydantic `AssetCatalogModel`)
- [x] **Cleanup:**
  - [DELETE] `data/schemas/asset.schema.json`
  - [DELETE] `data/schemas/i18n.schema.json`
  - [DELETE] `data/schemas/inventory.schema.json`
  - [DELETE] `data/schemas/scene.schema.json`
  - [DELETE] `data/schemas/sprite.schema.json`

#### Test Code Changes (New & Modified Tests)
- [x] **CLI & Functional Tests:**
  - [NEW] `tests/functional/unit/pacframework/cli/commands/test_schema.py`
  - [MODIFY] `tests/functional/unit/pacframework/cli/test_main.py`
  - [MODIFY] `tests/functional/unit/pacframework/testing/test_validators.py`
  - [MODIFY] `demo_game/tests/compliance/test_asset_catalog.py`
  - [MODIFY] `tests/compliance/architecture/test_layers.py`
  - [MODIFY] `tests/compliance/code/test_keyword_only_calls.py`

#### Documentation & Guidelines
- [x] **Guidelines:**
  - [MODIFY] `docs/engineering/guidelines/document/asset_catalog_guideline.md` (`DOC-AST-001`)
  - [MODIFY] `docs/engineering/guidelines/architecture/layers_module_guideline.md` (`ARC-LAY-001`)
- [x] **Product Architecture:**
  - [MODIFY] `docs/product/architecture/subsystems/cli.md`

### 3. Execution Log / Notes
- Standardized all schema definitions across Pydantic models.
- Removed manually maintained static JSON schemas from `data/schemas/`.
- Implemented `pac schema export [--out-dir <PATH>] [--schema <NAME>]`.
- Added support for `--help` / `-h` options in `schema_group`.
- Refactored `validate_asset_catalog` to validate directly via Pydantic model validation.
- All 238 framework tests and 6 demo game tests passed with 93.02% coverage.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries and import rules are respected.
- [x] Test coverage meets the framework's >90% threshold (Achieved: 93.02%).

### 3. Test & Verification Output
```text
========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Execution (Framework) - 238 passed
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pytest Execution (Demo Game) - 6 passed
  [PASS]  Coverage Thresholds (Per-Module >= 80%, Total > 90%): 93.02%
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [x] Zip the conversation log folder to `TASK-086-logs.zip` and place it in the same directory as this file.
- [x] Update the `Execution Logs Archive` link in the metadata section of this document.
- [x] Commit the completed task markdown file and the zipped logs archive to version control.


