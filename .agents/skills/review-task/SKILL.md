---
name: review-task
description: Use this skill during the task review phase to verify that the task under doc/engineering/tasks/planned/ has a clear, frozen design in Section I (WHAT), that it references the correct requirements/ADRs, and that any modifications to requirements or guidelines are done first to maintain the single source of truth. Use this skill when the user requests a task review, refinement, or alignment session.
---

# Review Task Skill

This skill ensures that tasks are fully refined, designed, and frozen before they are allowed to move into implementation.

## Prerequisites
- The task file must exist in `doc/engineering/tasks/planned/`.
- Set the task status to `UNDER_REVIEW` at the start of the review.
- **Language Directive:** The review dialogue, questions, and summaries must be conducted strictly in **English**, regardless of whether the user prompts in German or English.

## Steps for Reviewing a Task

### 1. Verify Specification Alignment & Drift
- Ensure the task's Section I (WHAT) clearly points to a specific context specification (`docs/product/specs/`), bug report, or refactoring rationale.
- If specifications are refined or changed during review, update the authoritative specification document (`docs/product/specs/`) *first*. Do not keep updated requirements solely inside the task document.
- **Run Passive Specification Drift Audit:** Run `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-SPC-002 --format json`. If drift is detected for specifications or test markers relevant to this task, query the user via `ask_question` whether adapting those test markers should be included in the task scope.

### 2. Verify Acceptance Criteria Completeness
- Check that Section I.2 (Functional & Technical Acceptance Criteria) contains concrete, testable criteria.
- Each criterion must describe an *observable behavior* (not an implementation detail).
- Verify that each criterion can be validated by an automated test or a clear manual verification step.

### 3. Verify Architecture & Design Freeze
- Look at the **Architecture & Design Specification** in Section I.3. It must list exactly:
  - Expected database/entity changes.
  - Expected interfaces, APIs, and command changes (with exact symbol names and signatures pre-mapped via `code_index.json` or `inspect_ast.py`).
  - Design patterns to be used.
- If a new, wide-reaching pattern is introduced, verify that an ADR (Architecture Decision Record) is created under `docs/product/architecture/adr/` and linked.
- If the implementation requires new general rules, update the coding Guidelines (`docs/engineering/guidelines/`) first.
- **Consult Task Review Lessons Learned:** Verify design against `docs/engineering/lessons_learned.md` Section 2 (*Task Review & Architecture Freeze*, e.g. `LL-REV-001`) to ensure interfaces, events, and method signatures are completely frozen.

### 4. Verify Layer Architecture & Module Boundaries (Clean Architecture & ARC-LAY)
- Explicitly check compliance against architectural layer guidelines (`docs/engineering/guidelines/architecture/layers_module_guideline.md`):
  - **Layer Allocation:** Are all new/modified classes assigned to the correct layer (`core`, `presentation`, `cli`, or game-specific application code in `demo_game/`)?
  - **Dependency Flow:** Does dependency direction flow strictly downward? (`core` must never import `presentation` or `cli`; `pacframework` must never import `demo_game`).
  - **Architectural Consequences:** Evaluate the impact of proposed changes:
    - Must existing classes, functions, or modules be moved or refactored to prevent layering violations?
    - Do architectural layer guidelines or automated compliance tests (`tests/compliance/architecture/`) need to be adapted, extended, or created before implementation?

### 5. Evaluate Task Scope & Structure Work Packages (WP Heuristic)
- **Task Scope Evaluation:** Assess the breadth of the planned task:
  - If the task touches multiple architectural layers (e.g. `core` + `presentation` + `cli`) or modifies/creates more than 2–3 modules, structure Section I.3 into sequential Work Packages (`WP1`, `WP2`, `WP3`, ...).
  - If the task scope is excessively broad or bundles unrelated features/refactorings, recommend splitting it into separate focused tasks.
- **Target File & Symbol Specificity:** Ensure Section I.3 lists concrete target file paths, symbol names, and test suites rather than vague descriptions, consulting `docs/product/architecture/code_index.json`, `docs/product/architecture/test_index.json`, and using `inspect_ast.py` to eliminate exploratory search overhead during coding. Tasks with vague target files must NOT be approved.
- **Standalone Final QA Work Package Gate:** Verify that every multi-WP task ends with a dedicated standalone final WP (`Compliance, Independent Audit & Full Quality Gate`: `poetry run python run_qa.py` + independent read-only subagent audit -> final atomic commit). Reject or split any WP that bundles the full QA gate together with source code, unit test, or E2E test authoring.

### 6. Module Sizing & Proactive Decomposition Review (CDE-PYT-018, CDE-TST-011, & CDE-PYT-021)
- **Verify Line Counts & Table Presence:** Verify that the `Module Size Pre-Flight Check` table in Section I.3 is present and completely filled out for all target files—**explicitly including all test files** under `tests/` and `demo_game/tests/`.
- **Tiered Threshold Enforcement:**
  - Normal Zone: $\le 500$ lines.
  - Soft Advisory Zone: $500$–$800$ lines (emits warning, permissible for cohesive single-responsibility units).
  - Hard Ceiling: $> 800$ lines (strict failure requiring decomposition).
- **Proactive Decomposition Gate:**
  - If any target file (source module OR test module) already reaches $\ge 500$ LOC, or the planned changes/test cases are substantial enough to push the file beyond $600$–$700$ LOC, verify whether the module remains single-responsibility. If not, the reviewer **must reject or return** the task for redesign unless Section I.3 explicitly decomposes the feature into new dedicated submodules (e.g., builders, sub-renderers, handlers, coordinators) or dedicated scenario test files (e.g. splitting into `test_<feature>_scenarios.py`).
- **UI Method Decomposition Gate (CDE-PYT-021):**
  - If the task touches UI / Qt components in `pacdesigner` or framework presentation, verify that Section I.3 explicitly specifies decomposed helper methods per concern for canvas redraws or inspectors (e.g. `_load_background_layer()`, `_update_walkbox_item()`) to prevent late Ruff complexity violations (`PLR0912`, `PLR0915`). Reject any task proposing monolithic redraw routines.
- **PySide6 Signal Lifecycle & Handle Stability Gate (CDE-QT6):**
  - If the task modifies `pacdesigner` inspectors, forms, or interactive graphics items, verify compliance with `docs/engineering/guidelines/code/python_pyside6_guideline.md`:
    - Inspectors must update form widgets in-place with `blockSignals(True)` rather than deleting rows inside event handlers (`P-CDE-QT6-001`).
    - Interactive canvas items must maintain `pos()` at scene origin `(0, 0)` or decouple drag offsets (`P-CDE-QT6-002`).
    - Model refresh routines must update active vertex handles in-place when vertex count matches to prevent tearing down handles during mouse drag dispatch (`P-CDE-QT6-003`).
- **Bi-Directional Unit Test Path Mirroring Gate (CDE-TST-001 & CDE-TST-002, LL-REV-003):**
  - Verify that every unit test path in Section I.3 and the Pre-Flight Check table strictly mirrors its target source module under `src/` (e.g. `src/pacdesigner/canvas/items/gizmos/movement/patrol_gizmo.py` $\leftrightarrow$ `tests/functional/unit/pacdesigner/canvas/items/gizmos/movement/test_patrol_gizmo.py`).
  - **Reject or return** any task that lists flat or unmirrored test paths directly in `tests/functional/<package>/` (e.g. `tests/functional/pacdesigner/test_patrol_gizmo.py`).
- **PySide6 C++ Binding Method Whitelisting Gate (P-CDE-PYT-007, LL-IMP-014):**
  - If the task introduces new Qt visual/layout APIs (such as `QPainterPath`, `QGraphicsItemGroup`, `QBoxLayout`), verify whether newly called native C++ methods (e.g. `moveTo`, `lineTo`, `takeAt`, `removeWidget`, `removeFromGroup`, `drawText`) are already registered in `pyproject.toml` under `[tool.compliance.keyword_only_calls]` `pyside6_qt`.
  - Ensure the task design includes updating `pyproject.toml` upfront if new unwhitelisted C++ methods are required.


### 6b. Type-Specific Review Focus & Deterministic Readiness Gate (`HRN-TSK-001`)
Consult `docs/engineering/harness/task_workflows.md` (Sections 4–5) for the task's declared `task_type`:
- **`BUG_FIX`:** Is the defect clearly reproducible? Is `WP1` a minimal, fast test (Unit > Integration > E2E) referencing concrete test file(s)?
- **`FEATURE_IMPLEMENTATION` (Spec-First):** Are all targeted `F-*` / `C-*` items from `docs/product/specs/` captured in `#### Spec Traceability Matrix`? Are unit test paths mirrored (`CDE-TST-001`)?
- **`REFACTORING`:** Are `#### Behavior-Preservation Invariants` explicit? Is scope strictly structural (no hidden feature changes)?
- **`HARNESS_OPTIMIZATION`:** Does it avoid duplicating existing skills/rules? Are governance checks deterministic?
- **`GENERAL`:** Are Goal, ACs, and target files clear and bounded?

**Mandatory Deterministic Gate (Non-Negotiable):** Before presenting the task for final approval or setting status to `READY_TO_IMPLEMENT`, execute:
```powershell
poetry run python -m tools.ase_compliance check --stage ready <path/to/TASK-XXX.md>
```
Do **not** transition to `READY_TO_IMPLEMENT` if the validator reports any issues.


### 6c. E2E Test, Use Case & `e2e_coverage.yaml` Completeness Gate (`DOC-SPC-006`)
For every `FEATURE_IMPLEMENTATION` (and user-facing `BUG_FIX`) task touching `FW-*` or `DSN-*` specifications:
- **Run Coverage Audit:** Execute `poetry run python -m tools.ase_compliance e2e-coverage --context <fw|dsn> --only-uncovered` for each affected spec domain to surface any `[UNCOVERED]` or `[PARTIAL]` constraints.
- **Verify All Test Layers:** Explicitly check whether the planned changes require:
  1. New or updated **E2E tests** under `tests/functional/e2e/pacframework/` or `tests/functional/e2e/pacdesigner/` (including adapting existing E2E scenarios when UI navigation, inspector placement, or runtime behavior changes).
  2. Updated **Use Case Action-State DSL documents** under `docs/product/usecases/<context>/UC-*.md`.
  3. Hash-verified entries in `docs/product/usecases/<context>/e2e_coverage.yaml` (mapped to a covering `UC-*` or explicitly `skipped` with rationale for pure unit-tested helpers).
- **WP & Pre-Flight Integration:** Every targeted E2E test file must appear in the `Module Size Pre-Flight Check` table (`CDE-TST-011`), and E2E/Use Case/`e2e_coverage.yaml` updates must be scheduled in a dedicated WP before the standalone final QA WP.

### 7. Present Review Results to User for Approval
- Present findings, review summaries, and recommendations to the user strictly in **English** (regardless of the user's prompt language, in accordance with the project's language policy).
- Summarize all findings (gaps, contradictions, open questions, layering implications, work packages) and present them to the user.
- The user must explicitly approve the task before it can proceed.
- This step is mandatory — the review phase is collaborative and requires human alignment.

### 8. Finalize Status Transition
- Once the user approves and all Acceptance Criteria, Design Specs, Work Packages, Layer checks, and Module Sizing checks are clarified and frozen, change the metadata status to `READY_TO_IMPLEMENT`.
- If the review reveals fundamental problems that require a full redefinition, move the task back to `PLANNED`.
