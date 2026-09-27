---
id: TASK-134
title: Enforce Submodule Encapsulation Guidelines and Relocate GameplayView Submodules
type: task
status: COMPLETED
task_type: REFACTORING
description: Define architecture guidelines for module decomposition via prefixed submodules (<main>_<subpart>.py), enforce private encapsulation via compliance checks, and relocate pure GameplayView submodules to the view package.
tags: [task, architecture, submodule, encapsulation, gameplay-view, guidelines, compliance, bidirectional-dependencies]
conversation_id: "b92e0301-e664-4748-aa51-ebd6920e3cdf"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-134: Enforce Submodule Encapsulation Guidelines and Relocate GameplayView Submodules

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `13b4cff5-25ec-41b1-b404-0ccd8044b9f9`
  - **Design & Thought Log:** [TASK-134-thoughts.md](../../../scratch/TASK-134-thoughts.md)
  - **Execution Logs Archive:** [TASK-134-logs.zip](./TASK-134-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
When modules exceed size limits or require decomposition into smaller physical files, placing extracted code into generic peer packages (e.g. `presentation.coordinators`) creates circular/bidirectional dependencies and obscures ownership. Conversely, creating deeply nested subpackages introduces ambiguity regarding package purpose and increases mental overhead for developers and agents.

This task establishes a standardized, flat, prefix-based submodule architecture pattern (`<main>_<subpart>.py`), backed by strict architectural guidelines and automated compliance checks:
1. **Submodule Encapsulation:** A submodule `<main>_<subpart>.py` is private to its parent `<main>.py`. No external module in the project may import or invoke a submodule directly; only `<main>.py` and the submodule's dedicated test suite (`test_<main>_<subpart>.py`) are permitted to import it.
2. **Controlled Bidirectionality:** Bidirectional dependencies within the codebase are restricted: a submodule may reference its parent `<main>.py` strictly under `if TYPE_CHECKING:` to eliminate runtime circular import risks. All other bidirectional module dependencies are tracked and audited via an automated compliance check (initially as a warning / soft gate to facilitate progressive cleanup).
3. **GameplayView Submodule Relocation:** Pure internal subcomponents of `PACGameplayView` (specifically `render_pipeline.py`) are moved from `presentation.coordinators` to `presentation.views.gameplay_view_render_pipeline.py`, cleanly aligning physical location with logical cohesion.

### 2. Functional & Technical Acceptance Criteria
- [x] **Architecture Guidelines Updated:** `docs/engineering/guidelines/architecture/layers_module_guideline.md` documents:
  - `ARC-LAY-013`: Submodule Naming & Private Encapsulation (`<main>_<subpart>.py` naming, strict private encapsulation, only parent `<main>.py` and dedicated unit tests may import).
  - `ARC-LAY-014`: Bidirectional Dependency Isolation (bidirectional imports permitted exclusively between `<main>.py` and its own `<main>_<subpart>.py` under `if TYPE_CHECKING:`; other bidirectional links flagged as warnings).
- [x] **Automated Compliance Test (`ARC-LAY-013`):** `tests/compliance/architecture/test_submodule_encapsulation.py` validates that no module other than `<main>.py` (and its mirrored unit test) imports `<main>_<subpart>.py`.
- [x] **Automated Compliance Check (`ARC-LAY-014`):** An AST-based compliance test or checker reports any bidirectional module imports across `src/pacframework/`. Any bidirectional link outside of `[<main>, <main>_<subpart>]` is logged as a non-breaking warning (`pytest.warns` or warning log).
- [x] **Submodule Relocation:**
  - `src/pacframework/presentation/coordinators/render_pipeline.py` is renamed/relocated to `src/pacframework/presentation/views/gameplay_view_render_pipeline.py`.
  - `GameplayRenderPipeline` is imported exclusively by `src/pacframework/presentation/views/gameplay_view.py`.
  - `presentation/coordinators/__init__.py` no longer re-exports `GameplayRenderPipeline`.
- [x] **Test Mirroring:**
  - `tests/functional/unit/pacframework/presentation/coordinators/test_render_pipeline.py` is relocated to `tests/functional/unit/pacframework/presentation/views/test_gameplay_view_render_pipeline.py`.
- [x] **Codebase & Test Index Synchronized:** `docs/product/architecture/code_index.json` and `test_index.json` updated and verified.
- [x] **QA Gate Passed:** All tests, Ruff checks, and Pyright type-checks pass cleanly via `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### 3.1 Formal Submodule Identification Criteria
A module `S.py` is identified as a **submodule** of a module `M.py` if and only if:
1. Both `S.py` and `M.py` reside in the **exact same directory/package**.
2. The filename of `S` begins with `M` followed by an underscore (`_`), i.e. `S.stem.startswith(f"{M.stem}_")`.
3. An actual base module `M.py` exists in that directory.

> [!NOTE]
> Modules with underscores in their names (e.g. `save_load_coordinator.py`, `interaction_coordinator.py`) are **not** submodules unless an actual base file `save_load.py` or `interaction.py` exists alongside them. Without a matching base file, they are treated as standard independent peer modules.

#### 3.2 Guideline Specification
- **`ARC-LAY-013` Submodule Naming & Private Encapsulation:**
  - When a source module `<main>.py` is decomposed to adhere to complexity/size thresholds, extracted parts must reside in the same directory and be named `<main>_<subpart>.py`.
  - The main module `<main>.py` serves as the facade / public interface for the component.
  - A submodule `<main>_<subpart>.py` is strictly private. External modules (in the same package or other layers) must never import from `<main>_<subpart>.py`.
  - The dedicated test file `tests/.../test_<main>_<subpart>.py` is the only permitted external importer, ensuring unit testability.
- **`ARC-LAY-014` Bidirectional Dependency Isolation:**
  - Bidirectional import relations between distinct components or subsystems violate acyclic dependency principles.
  - The sole permitted exception is between `<main>.py` and `<main>_<subpart>.py` (as defined by the formal criteria in 3.1), provided that the submodule only imports the parent under `if TYPE_CHECKING:`.
  - Compliance check detects any pair of modules `(A, B)` in `src/pacframework/` where `A` imports `B` and `B` imports `A`. If `B` is not a valid submodule of `A` (or vice-versa), the check outputs a clear warning with the detected cycle for future decoupling tasks.

#### 3.3 Target Files & Work Packages

- **WP1: Guideline Definition & Submodule Encapsulation Compliance Test**
  - **Guidelines:** `docs/engineering/guidelines/architecture/layers_module_guideline.md` (Add `ARC-LAY-013` and `ARC-LAY-014`)
  - **Compliance Test:** `tests/compliance/architecture/test_submodule_encapsulation.py`
    - Validates `ARC-LAY-013-C-01`: AST scan over all `src/` modules checking that `<main>_<subpart>.py` is only imported by `<main>.py`.
    - Validates `ARC-LAY-014-C-01`: AST scan over all `src/` modules detecting bidirectional imports; verifies submodule type-checking guards and emits warnings for any other bidirectional imports.

- **WP2: Relocate and Refactor GameplayView Submodules**
  - **Source Relocation:**
    - Move: `src/pacframework/presentation/coordinators/render_pipeline.py` -> `src/pacframework/presentation/views/gameplay_view_render_pipeline.py`
    - Update `src/pacframework/presentation/views/gameplay_view.py`: update import from `pacframework.presentation.views.gameplay_view_render_pipeline`.
    - Update `src/pacframework/presentation/coordinators/__init__.py`: remove `GameplayRenderPipeline` export.
  - **Test Relocation:**
    - Move: `tests/functional/unit/pacframework/presentation/coordinators/test_render_pipeline.py` -> `tests/functional/unit/pacframework/presentation/views/test_gameplay_view_render_pipeline.py`.
    - Update imports in the test file.

- **WP3: Index Synchronization & QA Gate Verification**
  - Run `poetry run python scripts/update_code_index.py`.
  - Run `poetry run python scripts/update_test_index.py`.
  - Verify full project compliance via `poetry run python run_qa.py`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Architecture Guidelines & Compliance**
  - [MODIFY] `docs/engineering/guidelines/architecture/layers_module_guideline.md`
  - [NEW] `tests/compliance/architecture/test_submodule_encapsulation.py`
- [x] **Component: Presentation Views**
  - [NEW] `src/pacframework/presentation/views/gameplay_view_render_pipeline.py`
  - [DELETE] `src/pacframework/presentation/coordinators/render_pipeline.py`
  - [MODIFY] `src/pacframework/presentation/views/gameplay_view.py`
  - [MODIFY] `src/pacframework/presentation/coordinators/__init__.py`

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] `tests/functional/unit/pacframework/presentation/views/test_gameplay_view_render_pipeline.py`
  - [DELETE] `tests/functional/unit/pacframework/presentation/coordinators/test_render_pipeline.py`

### 3. Execution Log / Notes
- Defined `ARC-LAY-013` (Submodule Naming & Private Encapsulation) and `ARC-LAY-014` (Bidirectional Dependency Isolation) in `docs/engineering/guidelines/architecture/layers_module_guideline.md`.
- Implemented `tests/compliance/architecture/test_submodule_encapsulation.py` validating that private submodules `<main>_<subpart>.py` are only imported by their parent `<main>.py` and their dedicated unit test.
- Relocated `GameplayRenderPipeline` from `presentation.coordinators` to `presentation.views.gameplay_view_render_pipeline.py` and decoupled it from coordinators package exports.
- Mirrored unit test to `tests/functional/unit/pacframework/presentation/views/test_gameplay_view_render_pipeline.py`.
- Synchronized `docs/product/architecture/code_index.json` and `test_index.json`.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacframework/presentation/views/test_gameplay_view_render_pipeline.py`
- [x] **Compliance Tests:** `poetry run pytest tests/compliance/architecture/test_submodule_encapsulation.py`
- [x] **Static Code Analysis (Full Suite):** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries and encapsulation rules (`ARC-LAY-013`, `ARC-LAY-014`) are respected.
- [x] Test coverage meets framework threshold (>90%).

### 3. Test & Verification Output
```text
========================================================================
  SUMMARY (69.01s elapsed)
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
- [ ] Zip conversation log folder to `TASK-134-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
