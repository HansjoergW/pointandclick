# TASK-081: Eliminate Backwards Compatibility Shims and Enforce No-Shim Policy

## metadata
- **Status:** READY_TO_IMPLEMENT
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
- [ ] **Preparation / Guideline First**:
  - Define Guideline Rule `CDE-PYT-009: No Backwards Compatibility Shims or Legacy Aliases` in `docs/engineering/guidelines/code/python_coding_guideline.md`.
  - Implement automated compliance test for `CDE-PYT-009` in `tests/compliance/code/test_no_backwards_compatibility_shims.py` (forbidding top-level class renames/aliases like `Foo = Bar` in package files, deprecated shim wrappers, and union fallback signatures).
- [ ] **Removal of Existing Aliases & Shims**:
  - Remove `Inventory = InventoryManager` alias from `src/pacframework/core/inventory/__init__.py`.
  - Remove convenience/legacy aliases `screen_width` and `screen_height` from `PACGameConfig` in `src/pacframework/core/engine/game_config.py` in favor of canonical `virtual_width` and `virtual_height` (or `resolution.virtual_width` / `resolution.virtual_height`).
  - Remove legacy flat dictionary fallback adaptor (`_adapt_nested_or_flat_dict`) in `PACGameConfig` (`src/pacframework/core/engine/game_config.py`) and require strict structured configuration dicts (`assets`, `window`, `resolution`, `i18n`, `gameplay`).
  - Scan and eliminate any other legacy aliases or transitional wrapper patterns across `src/pacframework/`.
- [ ] **Call-site & Test Cleanup**:
  - Update any remaining usages in tests (e.g. `test_game_config.py`) or demo game to use direct, canonical classes, structured config dicts, and property names.
- [ ] **Verification**:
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
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Documentation & Guideline Preparation
- [ ] **Guidelines & Compliance Tests**
  - [MODIFY] `docs/engineering/guidelines/code/python_coding_guideline.md` (Add `CDE-PYT-009`)
  - [NEW] `tests/compliance/code/test_no_backwards_compatibility_shims.py`

#### Source Code Changes
- [ ] **Component: Inventory**
  - [MODIFY] `src/pacframework/core/inventory/__init__.py`
- [ ] **Component: Engine Configuration**
  - [MODIFY] `src/pacframework/core/engine/game_config.py`

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit & Functional Tests**
  - [MODIFY] Any tests using deprecated aliases

### 3. Execution Log / Notes
<!-- To be populated during implementation -->

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets the framework's threshold requirements (> 90% total, >= 80% per module).

### 3. Test & Verification Output
```bash
# Terminal output from run_qa.py
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-081-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
