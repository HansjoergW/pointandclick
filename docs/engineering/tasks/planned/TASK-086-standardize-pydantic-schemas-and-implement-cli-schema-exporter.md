---
id: TASK-086
title: Standardize Pydantic Schemas and Implement CLI Schema Exporter
type: task
status: planned
task_type: REFACTORING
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
- **Status:** PLANNED
- **Task Type:** REFACTORING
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
Establish Pydantic models as the Single Source of Truth (SSOT) for all engine data structures (scenes, items, configs, sprites, i18n). Remove manually maintained static `.schema.json` files from `data/schemas/`, and implement a CLI command `pac schema export [--out-dir DIR]` to generate JSON schemas dynamically on demand for IDE autocompletion and external tools.

### 2. Functional & Technical Acceptance Criteria
- [ ] All data models (`SceneModel`, `GameConfig`, `InventoryDatabaseModel`, `SpriteManifestModel`, etc.) serve as the sole source of truth for schema definitions and validations.
- [ ] Static schema files under `data/schemas/` are removed from the repository.
- [ ] A CLI command `pac schema export [--out-dir DIR]` is implemented in `src/pacframework/cli/commands/schema.py`.
- [ ] The exporter generates complete, formatted JSON schemas (using `model_json_schema()`) for all core models with appropriate `$schema` and title metadata.
- [ ] Test validators in `src/pacframework/testing/validators.py` and loaders are updated to validate directly via Pydantic models.
- [ ] Architecture documentation and guidelines are updated to reflect Pydantic as the schema SSOT.
- [ ] 100% QA pass (`poetry run python run_qa.py`).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **CLI Command:**
  - `pac schema export [--out-dir <PATH>] [--format json|yaml]`
  - Default output directory: `data/schemas/` (or specified target).
- **Model Registry for Schemas:**
  - Central schema registry mapping identifiers to Pydantic classes:
    - `scene` -> `SceneModel`
    - `game_config` -> `GameConfig`
    - `inventory` -> `InventoryDatabaseModel`
    - `sprite` -> `SpriteManifestModel`
    - `i18n` -> `I18nManifestModel`
- **Validation Refactoring:**
  - Runtime loaders (`SceneLoader`, `ConfigLoader`) validate directly with `Model.model_validate()`.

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
- [ ] **Component: pacframework.cli**
  - [NEW] `src/pacframework/cli/commands/schema.py`
- [ ] **Component: pacframework.testing**
  - [MODIFY] `src/pacframework/testing/validators.py`
- [ ] **Cleanup:**
  - [DELETE] `data/schemas/*.schema.json`

#### Test Code Changes (New & Modified Tests)
- [ ] **CLI & Functional Tests:**
  - [NEW] `tests/functional/cli/test_cli_schema.py`
  - [MODIFY] `tests/compliance/` checks referencing schema files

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
- [ ] Zip the conversation log folder to `TASK-086-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
