---
id: TASK-087
title: Support Dual YAML and JSON Configuration and Data Files
type: task
status: planned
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
- **Status:** PLANNED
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
Support both YAML (`.yaml`, `.yml`) and JSON (`.json`) formats transparently across the engine for game configuration (`game_config`), scene definitions, item databases, i18n manifests, and sprite manifests. Developers can choose their preferred format per file or mix JSON and YAML files within the same project.

### 2. Functional & Technical Acceptance Criteria
- [ ] PyYAML (or ruamel.yaml) is added as a runtime dependency in `pyproject.toml`.
- [ ] A generic data loader utility `load_data_dict(path: Path | str)` handles loading both `.json`, `.yaml`, and `.yml` files into Python dictionaries with structured error handling.
- [ ] `PACGameConfig.from_file(path: Path | str)` replaces/complements `from_json` and automatically loads `.json`, `.yaml`, or `.yml` config files.
- [ ] `SceneLoader.load_scene(scenes_path, scene_id)` automatically discovers and loads `{scene_id}.yaml`, `{scene_id}.yml`, or `{scene_id}.json`.
- [ ] `InventoryManager` and sprite manifest loaders support both `.yaml`/`.yml` and `.json` files.
- [ ] `pac schema export` supports an optional `--format json|yaml` flag (defaulting to JSON).
- [ ] All existing functional and compliance tests continue to pass (100% QA pass).
- [ ] Comprehensive unit tests cover loading valid and invalid YAML files alongside JSON files.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Dependency:** Add `pyyaml>=6.0` to `pyproject.toml` (requires approval).
- **Core Loader Helper:** `src/pacframework/core/json/loader.py` (or `data_loader.py`):
  - `load_data_file(path: Path) -> dict[str, Any]` parses `.json` via `json.load()` and `.yaml`/`.yml` via `yaml.safe_load()`.
  - Dispatches based on file suffix.
- **Scene Resolution Strategy:**
  - When loading scene `street`, check in order: `street.json`, `street.yaml`, `street.yml`.
- **Backward Compatibility:**
  - Existing `.from_json()` methods remain available as aliases to avoid breaking existing callers.

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Dependencies:**
  - `pyproject.toml` (add `pyyaml`)
- [ ] **Component: pacframework.core**
  - [MODIFY] `src/pacframework/core/engine/game_config.py`
  - [MODIFY] `src/pacframework/core/json/loader.py`
  - [MODIFY] `src/pacframework/core/inventory/inventory_manager.py`
  - [MODIFY] `src/pacframework/rendering/animation/manifest.py`

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests:**
  - [NEW] `tests/functional/unit/pacframework/core/test_yaml_loading.py`
  - [MODIFY] `tests/functional/unit/pacframework/core/engine/test_game_config.py`

### 3. Execution Log / Notes
*(To be populated during execution)*

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [ ] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries and import rules are respected.
- [ ] Test coverage meets the framework's >90% threshold.

### 3. Test & Verification Output
```bash
# Output will be recorded here upon completion
```

---

## IV. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder to `TASK-087-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
