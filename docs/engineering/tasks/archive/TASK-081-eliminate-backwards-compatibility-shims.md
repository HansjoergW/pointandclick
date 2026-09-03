---
id: TASK-081
title: Eliminate Backwards Compatibility Shims and Enforce No-Shim Policy
type: task
status: completed
task_type: REFACTORING
description: "As an unreleased framework and engine, `pacframework` must not retain legacy backwards compatibility shims, redundant class/function aliases (e.g. in `__init__.py` or class bodies), legacy fallback wr."
tags: [task, refactoring, eliminate, backwards, compatibility, shims]
conversation_id: 1829120d-92bd-448b-a3f0-f6cf06e09f5e
---

# TASK-081: Eliminate Backwards Compatibility Shims and Enforce No-Shim Policy

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `1829120d-92bd-448b-a3f0-f6cf06e09f5e`
  - **Design & Thought Log:** [TASK-081-thoughts.md](../../../scratch/TASK-081-thoughts.md)
  - **Execution Logs Archive:** [TASK-081-logs.zip](./TASK-081-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
As an unreleased framework and engine, `pacframework` must not retain legacy backwards compatibility shims, redundant class/function aliases (e.g. in `__init__.py` or class bodies), legacy fallback wrappers, flat-dict fallbacks, or transitional parameter union types. A dedicated coding guideline rule (`CDE-PYT-009`) and AST compliance test will be established to prevent future regressions, and existing legacy aliases (such as `Inventory = InventoryManager`, `screen_width` / `screen_height` alias properties, and flat dict schema fallbacks in `PACGameConfig`) will be removed.

### 2. Functional & Technical Acceptance Criteria
- [x] **Preparation / Guideline First**:
  - Define Guideline Rule `CDE-PYT-009: No Backwards Compatibility Shims or Legacy Aliases` in `docs/engineering/guidelines/code/python_coding_guideline.md`.
  - Implement automated compliance test for `CDE-PYT-009` in `tests/compliance/code/test_no_backwards_compatibility_shims.py` (forbidding top-level class renames/aliases like `Foo = Bar` in package files, deprecated shim wrappers, and union fallback signatures).
- [x] **Removal of Existing Aliases & Shims**:
  - Remove `Inventory = InventoryManager` alias from `src/pacframework/core/inventory/__init__.py`.
  - Remove `LPCAction = AnimationAction` alias from `src/pacframework/rendering/animation/lpc.py` and `src/pacframework/rendering/animation/__init__.py`.
  - Remove convenience/legacy aliases `screen_width` and `screen_height` from `PACGameConfig` in `src/pacframework/core/engine/game_config.py` in favor of canonical `virtual_width` and `virtual_height` (or `resolution.virtual_width` / `resolution.virtual_height`).
  - Remove legacy flat dictionary fallback adaptor (`_adapt_nested_or_flat_dict`) in `PACGameConfig` (`src/pacframework/core/engine/game_config.py`) and require strict structured configuration dicts (`assets`, `window`, `resolution`, `i18n`, `gameplay`).
  - Scan and eliminate any other legacy aliases or transitional wrapper patterns across `src/pacframework/`.
- [x] **Call-site & Test Cleanup**:
  - Update any remaining usages in tests (`test_game_config.py`, `test_gameplay_view.py`, `test_gameplay_loop.py`, `test_lpc.py`) and `gameplay_view.py` to use direct, canonical classes, structured config dicts, and property names.
- [x] **Verification**:
  - Full QA check (`poetry run python run_qa.py`) passes without errors.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Clean Naming & Single Source of Truth**:
  - Every class, function, and module has exactly ONE canonical name and public location.
  - Package `__init__.py` files expose explicit exports (`__all__`) without re-aliasing identical symbols to legacy names.
- **Structured Models Only**:
  - `PACGameConfig` uses strict sub-models (`AssetConfig`, `WindowConfig`, `ResolutionConfig`, `I18nConfig`, `GameplayConfig`) without unstructured flat dict transformation logic.
- **Rule Specification (`CDE-PYT-009`)**:
  - Forbids assignment aliases of classes/callables in module scopes (e.g., `OldName = NewName`).
  - Forbids `@deprecated` or shim wrappers introduced solely for backwards compatibility in pre-release code.
  - Forbids multi-type union fallbacks for parameters where a single canonical domain Value Object exists.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Documentation & Guideline Preparation
- [x] **Guidelines & Compliance Tests**
  - [MODIFY] `docs/engineering/guidelines/code/python_coding_guideline.md` (Add `CDE-PYT-009`)
  - [NEW] `tests/compliance/code/test_no_backwards_compatibility_shims.py`

#### Source Code Changes
- [x] **Component: Inventory**
  - [MODIFY] `src/pacframework/core/inventory/__init__.py` (Removed `Inventory = InventoryManager`)
- [x] **Component: Engine Configuration**
  - [MODIFY] `src/pacframework/core/engine/game_config.py` (Removed `screen_width`/`screen_height` aliases and `_adapt_nested_or_flat_dict`)
- [x] **Component: Animation**
  - [MODIFY] `src/pacframework/rendering/animation/lpc.py` (Replaced `LPCAction` with `AnimationAction`)
  - [MODIFY] `src/pacframework/rendering/animation/__init__.py` (Removed `LPCAction` re-export)
- [x] **Component: Presentation Views**
  - [MODIFY] `src/pacframework/presentation/views/gameplay_view.py` (Updated to `config.virtual_width` / `config.virtual_height`)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit & Functional Tests**
  - [MODIFY] `tests/functional/unit/pacframework/core/engine/test_game_config.py` (Replaced flat-dict compatibility test with strict rejection test)
  - [MODIFY] `tests/functional/unit/pacframework/presentation/views/test_gameplay_view.py` (Updated `default_config` fixture to structured models)
  - [MODIFY] `tests/functional/integration/game/views/test_gameplay_loop.py` (Updated `game_config` fixture to structured models)
  - [MODIFY] `tests/functional/unit/pacframework/rendering/animation/test_lpc.py` (Updated test to use `AnimationAction`)

### 3. Execution Log / Notes
- Established AST visitor in `test_no_backwards_compatibility_shims.py` enforcing rule `CDE-PYT-009`.
- Verified all 4 target areas (Inventory alias, LPCAction alias, screen_width/screen_height config aliases, and flat dict adaptor) were stripped and replaced with canonical constructs.
- Ran full `poetry run python run_qa.py` verifying all linters, type checks, unit/integration tests, and coverage thresholds pass cleanly.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (Total: 92.81% > 90%, all modules >= 80%).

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
- [ ] Zip the conversation log folder to `TASK-081-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
