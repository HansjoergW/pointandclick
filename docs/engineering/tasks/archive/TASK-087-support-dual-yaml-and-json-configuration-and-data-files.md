---
id: TASK-087
title: Support Dual YAML and JSON Configuration and Data Files
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: Enable transparent YAML and JSON file loading for engine configuration, scenes, items, and manifests, allowing mixed formats.
tags: [task, yaml, json, config, loader, pacframework]
conversation_id: "a2261e9b-904b-4195-90e0-65b3fd0453db"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-087: Support Dual YAML and JSON Configuration and Data Files

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a2261e9b-904b-4195-90e0-65b3fd0453db`
  - **Design & Thought Log:** [TASK-087-thoughts.md](../../../scratch/TASK-087-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-087-logs.zip](./TASK-087-logs.zip) (Created during archiving)

---

## I. WHAT (Definition & Scope)
<!--
To be filled out during the task planning phase and frozen after review. 
No modifications allowed during implementation without moving the task back to UNDER_REVIEW.
-->

### 1. Goal
Support both YAML (`.yaml`, `.yml`) and JSON (`.json`) formats transparently across the entire engine for game configuration (`PACGameConfig`), scene definitions (`SceneLoader`), item databases (`InventoryManager`), i18n manifests, and sprite manifests. Game developers can choose their preferred format per file or mix JSON and YAML files within the same game project.

### 2. Functional & Technical Acceptance Criteria
- [ ] `pyyaml>=6.0` is added as a runtime dependency in `pyproject.toml` and documented in `docs/product/architecture/tech_stack.md`.
- [ ] A generic data loader helper `load_data_file(path: Path | str) -> dict[str, Any]` is implemented in `src/pacframework/core/json/loader.py` that transparently parses `.json` using `json.load()` and `.yaml`/`.yml` using `yaml.safe_load()`.
- [ ] `PACGameConfig.from_file(path: Path | str, base_dir: Path | None = None)` replaces `from_json` and automatically loads `.yaml`, `.yml`, or `.json` config files.
- [ ] `AssetConfig` automatically resolves default files (`items.json` or `items.yaml`/`items.yml`, etc.) if not explicitly specified.
- [ ] `SceneLoader.load_scene(scenes_path, scene_id)` automatically resolves and loads `{scene_id}.yaml`, `{scene_id}.yml`, or `{scene_id}.json` in a deterministic priority order.
- [ ] `InventoryManager` and `ManifestSpriteSheet` transparently load item databases and sprite manifests in either JSON or YAML format.
- [ ] `pac schema export` supports an optional `--format [json|yaml]` flag (defaulting to `json`).
- [ ] Comprehensive functional unit tests cover loading valid and invalid YAML files alongside JSON files.
- [ ] 100% QA pass (`poetry run python run_qa.py`).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Dependency:** Add `pyyaml = "^6.0.2"` to `pyproject.toml`.
- **Data Loading Abstraction:**
  - `load_data_file(path: Path | str) -> dict[str, Any]`:
    - Checks file existence (raises `FileNotFoundError` with clear message).
    - If extension is `.yaml` or `.yml`, parses via `yaml.safe_load()`.
    - If extension is `.json`, parses via `json.load()`.
    - Validates that the parsed structure is a `dict` (or raises `ValueError` if top-level YAML is scalar/list).
- **Scene File Resolution:**
  - `SceneLoader.find_scene_file(scenes_path: Path, scene_id: str) -> Path`:
    - Checks candidate paths: `{scene_id}.yaml`, `{scene_id}.yml`, `{scene_id}.json`.
    - Raises `SceneNotFoundError(scene_id=scene_id)` if none exist.
- **Config & Items Resolution:**
  - `AssetConfig` and `InventoryManager` accept path pointing directly to `.yaml`, `.yml`, or `.json`.
  - If default `items_file` is not configured, checks for `items.yaml`, `items.yml`, then `items.json`.
- **CLI Schema Exporter:**
  - Update `export_cmd` in `src/pacframework/cli/commands/schema.py` to accept `--format [json|yaml]`.
  - When `--format yaml` is selected, writes `.schema.yaml` using `yaml.safe_dump`.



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
- [x] **Dependencies:**
  - `pyproject.toml` (added `pyyaml = "^6.0.3"`)
  - `docs/product/architecture/tech_stack.md` (updated documentation)
- [x] **Component: pacframework.core & CLI & rendering**
  - [MODIFY] `src/pacframework/core/json/loader.py` (added `load_data_file`, updated `SceneLoader.find_scene_file` & `load_scene` to support yaml/yml/json)
  - [MODIFY] `src/pacframework/core/engine/game_config.py` (refactored `from_file` to support yaml/json via `load_data_file`)
  - [MODIFY] `src/pacframework/core/engine/asset_config.py` (auto-resolution for `items.yaml`/`items.yml`/`items.json`)
  - [MODIFY] `src/pacframework/core/inventory/inventory_manager.py` (loads inventory items database via `load_data_file`)
  - [MODIFY] `src/pacframework/rendering/animation/manifest.py` (loads manifest file via `load_data_file`)
  - [MODIFY] `src/pacframework/cli/commands/schema.py` (added `--format [json|yaml]` parameter to `pac schema export`)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit & Compliance Tests:**
  - [MODIFY] `tests/functional/unit/pacframework/core/json/test_loader.py` (added test coverage for `load_data_file` and dual scene loading)
  - [MODIFY] `tests/functional/unit/pacframework/core/engine/test_game_config.py` (updated `from_file` tests for JSON and YAML)
  - [MODIFY] `tests/functional/unit/pacframework/cli/commands/test_schema.py` (added CLI tests for `--format yaml` schema export)
  - [MODIFY] `tests/compliance/architecture/test_keyword_only_calls.py` (added `safe_load`, `safe_dump` to allowed calls)

### 3. Execution Log / Notes
- Replaced `PACGameConfig.from_json` with `PACGameConfig.from_file` supporting `.json`, `.yaml`, `.yml` and auto-detection.
- Refactored `SceneLoader` to locate scene files by priority (`.yaml`, `.yml`, `.json`).
- Updated `ManifestSpriteSheet` and `InventoryManager` to load transparently through `load_data_file`.
- All checks in `run_qa.py` pass without warnings or errors.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries and import rules are respected.
- [x] Test coverage meets the framework's >90% threshold (Achieved: 93.08%).

### 3. Test & Verification Output
```bash
========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Execution (Framework)
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pytest Execution (Demo Game)
  [PASS]  Coverage Thresholds (Per-Module >= 80%, Total > 90%)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder to `TASK-087-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

