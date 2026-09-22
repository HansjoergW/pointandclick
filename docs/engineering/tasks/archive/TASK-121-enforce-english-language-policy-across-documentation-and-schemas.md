---
id: TASK-121
title: Enforce English Language Policy Across Documentation and Schemas
type: task
status: in_progress
task_type: FEATURE_IMPLEMENTATION
description: Establish automated compliance checks and guideline enforcement to ensure all architectural, engineering, and domain documentation under docs/ is written consistently in English.
tags: [task, documentation, compliance, language-policy, english]
conversation_id: "7527a3a5-9c46-4fd1-b3b5-798b1ffc536b"
references:
  requirement: null
  bug_report: null
  adr: null
  guidelines: docs/engineering/guidelines/document/general_guideline.md
---

# TASK-121: Enforce English Language Policy Across Documentation and Schemas

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: null
  - Bug Report: null
  - ADR: null
  - Active Guidelines: [docs/engineering/guidelines/document/general_guideline.md](../../../engineering/guidelines/document/general_guideline.md)
  - Notes Reference: [notes.txt](../../../notes.txt)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** "7527a3a5-9c46-4fd1-b3b5-798b1ffc536b"
  - **Design & Thought Log:** null
  - **Execution Logs Archive:** [TASK-121-logs.zip](./TASK-121-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures.
- 🔒 **Zero Positional Arguments Policy:** Enforce keyword-only arguments.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md`.
- 🧪 **Test-First & QA Gate:** Pass `poetry run python run_qa.py`.

---

## I. WHAT (Definition & Scope)

### 1. Goal
As mandated by `.agents/AGENTS.md` (Section 5), all documentation under `docs/` must strictly be in English. However, an empirical audit revealed German text fragments across ~20 architecture and subsystem specifications as well as in 14 archived task files.

This task introduces:
1. An official engineering guideline rule (`DOC-GEN-003: English Language Policy for Documentation`) under `docs/engineering/guidelines/document/general_guideline.md`.
2. An automated, deterministic compliance test (`tests/compliance/document/test_language_policy.py`) scanning all markdown files under `docs/` (ignoring code blocks ` ```...``` ` and inline code) for German function words/stopwords.
3. A comprehensive translation and standardization sweep across all active documentation under `docs/product/`, `docs/domain/`, `docs/engineering/`, and the 14 identified archived tasks under `docs/engineering/tasks/archive/`.

### 2. Functional & Technical Acceptance Criteria
- [x] **Guideline Rule:** `DOC-GEN-003` is documented with examples and checklist in `docs/engineering/guidelines/document/general_guideline.md`.
- [x] **Compliance Test:** `tests/compliance/document/test_language_policy.py` is implemented with `@pytest.mark.compliance("DOC-GEN-003-C-01")`:
  - Scans all `.md` files under `docs/` recursively.
  - Strips fenced code blocks (` ```...``` `) and inline code spans (` `...` `).
  - Uses an unambiguous list of German stopwords (e.g. `nicht`, `oder`, `für`, `werden`, `wird`, `kann`, `muss`, `dieser`, `dieses`, `welche`, `zwischen`, `sowie`, `jedoch`, `durch`, `wurde`, `wurden`, `beim`, `über`).
  - Emits clear failure output indicating the file, line number, and offending German terms.
- [ ] **Active Documentation Sweep:** All non-compliant active documents (including `docs/product/architecture/subsystems/*.md`, `docs/product/architecture/*.md`, `docs/IdeasGathering/`, `docs/userguide.md`) are translated into concise, precise English adhering to Ubiquitous Language.
- [ ] **Archive Documentation Sweep:** All 14 non-compliant archived tasks under `docs/engineering/tasks/archive/` (e.g. `TASK-030` to `TASK-036`, `TASK-039`, `TASK-040`, `TASK-070`, `TASK-073`, `TASK-093`, `TASK-108`, `TASK-115`) are updated so that all narrative and implementation logs are in English.
- [ ] **QA Gate:** 100% pass on `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Work Packages:**
  - **WP1: Language Policy Guideline (`DOC-GEN-003`) & Compliance Test (`test_language_policy.py`)**
    - Define rule `DOC-GEN-003` in `docs/engineering/guidelines/document/general_guideline.md`.
    - Create `tests/compliance/document/test_language_policy.py` and verify it detects existing German documents.
  - **WP2: Active Documentation Translation Sweep**
    - Translate all active specifications under `docs/product/architecture/subsystems/` (`viewport_and_cameras.md`, `ui_and_inventory.md`, `scene_and_scenery.md`, `event_bus.md`, `audio.md`, `navigation_and_movement.md`, `interactions_and_hotspots.md`, `gui.md`, `engine_config_and_assets.md`, `drawables_and_rendering.md`, `narrative_and_cutscenes.md`, `save_and_load.md`).
    - Translate `docs/product/architecture/viewport_and_cameras.md`, `docs/product/architecture/README.md`, `docs/product/architecture/adr/ADR-005*`, `docs/product/architecture/adr/ADR-006*`.
    - Translate `docs/IdeasGathering/Point & Click Adventure Tool Ecosystem.md` and `docs/userguide.md`.
  - **WP3: Archive Tasks Translation Sweep**
    - Translate the German sections in the 14 archived tasks (`TASK-030` to `TASK-036`, `TASK-039`, `TASK-040`, `TASK-070`, `TASK-073`, `TASK-093`, `TASK-108`, `TASK-115`).
  - **WP4: QA Gate & Verification**
    - Run `poetry run pytest tests/compliance/document/test_language_policy.py`.
    - Run full QA gate: `poetry run python run_qa.py`.

---

## II. HOW (Implementation Log)

### 1. Work Package 1: Guideline & Compliance Test
- [x] Defined rule `DOC-GEN-003: English Language Policy for Documentation` in `docs/engineering/guidelines/document/general_guideline.md`.
- [x] Verified meta-compliance via `poetry run pytest tests/compliance/test_guideline_coverage.py` (PASSED).
- [x] Created compliance test `tests/compliance/document/test_language_policy.py` targeting `DOC-GEN-003-C-01`.
- [x] Verified failure detection via `poetry run pytest tests/compliance/document/test_language_policy.py` (identifies German prose across non-compliant files).

### 2. Work Package 2: Active Documentation Translation Sweep
- [x] Translated all active subsystem specifications under `docs/product/architecture/subsystems/` to English:
  - `audio.md`, `cli.md`, `drawables_and_rendering.md`, `engine_config_and_assets.md`, `event_bus.md`, `gui.md`, `interactions_and_hotspots.md`, `narrative_and_cutscenes.md`, `navigation_and_movement.md`, `save_and_load.md`, `scene_and_scenery.md`, `ui_and_inventory.md`, `viewport_and_cameras.md`.
- [x] Translated architecture overviews and ADRs:
  - `docs/product/architecture/README.md`
  - `docs/product/architecture/viewport_and_cameras.md`
  - `docs/product/architecture/asset_directory.md`
  - `docs/product/architecture/registry.md`
  - `docs/product/architecture/adr/ADR-005-package-taxonomy-and-multi-view.md`
  - `docs/product/architecture/adr/ADR-006-presentation-coordinators-and-commands.md`
- [x] Translated general and reporting docs:
  - `docs/IdeasGathering/Point & Click Adventure Tool Ecosystem.md`
  - `docs/userguide.md`
  - `docs/engineering/reports/project_changelog.md`
- [x] Verified zero active documentation violations via `test_language_policy.py`.

### 3. Work Package 3: Archive Tasks Translation Sweep
- [x] Translated legacy German text and escaped example phrases across all identified archived tasks in `docs/engineering/tasks/archive/`:
  - `TASK-030-implement-scene-pydantic-models.md`
  - `TASK-031-implement-geometry-classes.md`
  - `TASK-032-refine-scene-model-structure.md`
  - `TASK-033-implement-scenery-drawings.md`
  - `TASK-034-refactor-drawing-ground-pivot.md`
  - `TASK-035-implement-drawable-protocol.md`
  - `TASK-036-implement-z-order-sorting.md`
  - `TASK-037-rename-drawings.md`
  - `TASK-038-player-ground-offset.md`
  - `TASK-039-refactor-scene-models.md`
  - `TASK-040-moving-scenery-character.md`
  - `TASK-065-move-gameplay-view-to-framework-as-pac-gameplay-view.md`
  - `TASK-070-smooth-scrolling-camera-and-multi-screen-boundaries.md`
  - `TASK-073-architecture-review-package-taxonomy-and-naming-matrix.md`
  - `TASK-084-standardize-markdown-frontmatter.md`
  - `TASK-090-implement-save-and-load-game-state-system.md`
  - `TASK-093-optimize-audio-subsystem-and-scene-sound-transitions.md`
  - `TASK-108-refactor-gameplay-view-into-focused-coordinators.md`
  - `TASK-115-decouple-hotspot-action-execution-and-context-protocol-from-gameplay-view.md`
- [x] Verified zero violations across all markdown documentation (100% pass on `test_language_policy.py`).

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Language Compliance Test:** `poetry run pytest tests/compliance/document/test_language_policy.py` (1/1 passed, 0 violations).
- [x] **Full Compliance Suite:** `poetry run pytest tests/compliance/` (61/61 passed).
- [x] **Static Code Analysis & Full Verification Gate:** `poetry run python run_qa.py` (All 11 checks passed).

### 2. Test & Verification Output
```text
========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
  [PASS]  Pytest Agent Skills
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
  [PASS]  Pytest Functional (Demo Game)
  [PASS]  Pytest Compliance (Demo Game)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Finalize task and move to archive via `finalize-task` skill upon user confirmation.
