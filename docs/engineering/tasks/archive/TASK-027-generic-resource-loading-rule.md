---
id: TASK-027
title: Define Generic Resource Loading Rule and Test
type: task
status: completed
task_type: REFACTORING
description: "Add a new architectural rule `ARC-LAY-003` to `layers_module_guideline.md` specifying that resources must be loaded generically via the `game` package and not directly hardcoded inside the `pacframewo."
tags: [task, refactoring, generic, resource, loading, rule]
conversation_id: 80a81aac-1549-4c1b-8467-d739f3fc9d06
---

# TASK-027: Define Generic Resource Loading Rule and Test

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Active Guidelines: [layers_module_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/architecture/layers_module_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `80a81aac-1549-4c1b-8467-d739f3fc9d06`
  - **Execution Logs Archive:** [TASK-027-logs.zip](./TASK-027-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Add a new architectural rule `ARC-LAY-003` to `layers_module_guideline.md` specifying that resources must be loaded generically via the `game` package and not directly hardcoded inside the `pacframework`. Implement a compliance test in `tests/compliance/architecture/test_layers.py` that verifies no hardcoded data paths exist in the framework. This test is expected to fail initially.

### 2. Functional & Technical Acceptance Criteria
- [x] Rule `ARC-LAY-003` is added to `docs/engineering/guidelines/architecture/layers_module_guideline.md`.
- [x] A compliance test `test_framework_has_no_hardcoded_data_paths` is added to `tests/compliance/architecture/test_layers.py` and decorated with `@pytest.mark.compliance("ARC-LAY-003-C-01")`.
- [x] The test scans `src/pacframework/` for references to paths like `"data/"` or other hardcoded game resource files.
- [x] Running the compliance suite shows that this new compliance check fails due to existing hardcoded references in the framework (e.g. `data/characters/player.json` or similar).
- [x] Rule `DOC-AST-002` is added to `docs/engineering/guidelines/document/asset_catalog_guideline.md` specifying resource directory organization.
- [x] A compliance test `test_runtime_resources_are_inside_assets` is added to `tests/compliance/document/test_asset_catalog.py` and decorated with `@pytest.mark.compliance("DOC-AST-002-C-01")`.
- [x] Running the compliance suite shows that this test fails due to scenes, items, and story JSON residing outside of `assets/`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Interface & API Changes:** No public interface changes. Only documentation and a compliance test.
- **Design Decisions & Patterns:** Use static analysis (AST parsing or regex scan/file content scan) in the compliance test to check `src/pacframework/` source files for strings starting with or containing game-specific path patterns (e.g. `"data/"` or specific `.json` files).

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
None.

#### Test Code Changes (New & Modified Tests)
- [x] **Compliance Tests**
  - [MODIFY] [test_layers.py](file:///c:/ieu/projects/pointAndClick/tests/compliance/architecture/test_layers.py)
  - [MODIFY] [test_asset_catalog.py](file:///c:/ieu/projects/pointAndClick/tests/compliance/document/test_asset_catalog.py)

#### Documentation Changes
- [x] [layers_module_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/architecture/layers_module_guideline.md)
- [x] [asset_catalog_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/document/asset_catalog_guideline.md)

### 3. Execution Log / Notes
- Defined `ARC-LAY-003 Generic Resource Loading` in `layers_module_guideline.md`.
- Implemented `test_framework_has_no_hardcoded_data_paths` using a custom AST `HardcodedPathVisitor` that ignores module/class/function docstrings to target executable string constants.
- Verified the test fails on expected hardcoded resource/path strings under `src/pacframework/`.
- Defined `DOC-AST-002 Resource Directory Organization` in `asset_catalog_guideline.md`.
- Implemented `test_runtime_resources_are_inside_assets` in `test_asset_catalog.py`.
- Verified the test fails due to `data/items.json`, `data/scenes/*.json`, and `dialogue/main_story.json` being outside `assets/`.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Compliance Tests:** Both new tests fail on the current workspace state.

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets threshold.

### 3. Test & Verification Output
```bash
poetry run pytest tests/compliance/architecture/test_layers.py -k test_framework_has_no_hardcoded_data_paths
# [Fails as expected finding hardcoded 'assets', 'data', and 'items.json']

poetry run pytest tests/compliance/document/test_asset_catalog.py -k test_runtime_resources_are_inside_assets
# [Fails as expected finding data/items.json, data/scenes, and dialogue/main_story.json outside assets]
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-027-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

