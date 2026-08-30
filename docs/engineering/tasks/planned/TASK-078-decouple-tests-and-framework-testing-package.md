# TASK-078: Decouple Tests & Introduce Framework Testing Utilities Package

## metadata
- **Status:** PLANNED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: [docs/product/requirements/](file:///c:/ieu/projects/pointAndClick/docs/product/requirements/)
  - Bug Report: 
  - ADR (Architecture Decision Record): [ADR-005: Layer-First Package Taxonomy & Multi-View Architecture](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/ADR-005-package-taxonomy-and-multi-view.md)
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `b40571c3-2939-4373-affe-e89214a06b9c`
  - **Design & Thought Log:** [TASK-078-thoughts.md](../../../scratch/TASK-078-thoughts.md)
  - **Execution Logs Archive:** [TASK-078-logs.zip](./TASK-078-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Cleanly decouple test suites so that framework tests under `tests/` have zero dependencies on `demo_game/` assets or specific game implementations. Move game-specific compliance and functional tests (such as `test_i18n_parity.py`, `test_asset_catalog.py`, `test_ink_knots.py`, `test_gameplay_loop.py`) to `demo_game/tests/`, and introduce a reusable `pacframework.testing` utilities package (or fixture library) in the framework so that games built with `pacframework` can easily run standardized compliance checks on their own assets and data.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Split Game Tests from Engine Tests:**
  - Move tests verifying `demo_game` assets/scenes/story (`test_i18n_parity.py`, `test_asset_catalog.py`, `test_ink_knots.py`, `test_gameplay_loop.py`) into `demo_game/tests/`.
  - Root `tests/` must contain ONLY tests for `pacframework` using synthetic mock resources in `tests/resources/`.
- [ ] **Introduce Framework Testing Support (`pacframework.testing`):**
  - Provide reusable validators and test helper utilities (e.g. `validate_i18n_parity()`, `validate_asset_catalog()`, `validate_ink_knots()`, synthetic fixtures).
  - Game test suites can simply import and parameterize these testing utilities against their own `assets/` directory.
- [ ] **Compliance Rule & Automated Check:**
  - Add compliance check `ARC-LAY-006` ensuring root `tests/` contains no imports or file references pointing to `demo_game/`.
- [ ] **QA Suite Alignment:**
  - `run_qa.py` continues to execute full verification across both `pacframework` and `demo_game/tests/`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Package:** `src/pacframework/testing/` containing reusable compliance validators and test helpers.
- **Root Tests:** `tests/` strictly tests engine components with mock data.
- **Game Tests:** `demo_game/tests/` uses `pacframework.testing` functions to validate `demo_game/assets/` data integrity and game loop behavior.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Testing Utilities Package**
  - [NEW] `src/pacframework/testing/__init__.py`
  - [NEW] `src/pacframework/testing/validators.py`

#### Test Code Changes
- [ ] **Framework Tests (`tests/`)**
  - Clean up `tests/compliance/` to rely only on synthetic resources or framework inspection.
- [ ] **Game Tests (`demo_game/tests/`)**
  - [NEW] `demo_game/tests/compliance/test_i18n_parity.py`
  - [NEW] `demo_game/tests/compliance/test_asset_catalog.py`
  - [NEW] `demo_game/tests/compliance/test_ink_knots.py`
  - [NEW] `demo_game/tests/integration/test_gameplay_loop.py`

### 3. Execution Log / Notes

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Zero references to `demo_game` in root `tests/`.

### 3. Test & Verification Output
```text
```

---

## IV. Post-Implementation & Archiving
- [ ] User review & confirmation
- [ ] Move task to `docs/engineering/tasks/archive/` and update status to `COMPLETED`
- [ ] Zip conversation logs and commit
