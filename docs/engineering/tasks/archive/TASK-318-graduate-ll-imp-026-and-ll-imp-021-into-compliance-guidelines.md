---
id: TASK-318
title: Graduate LL-IMP-026 and LL-IMP-021 into Compliance Guidelines
type: task
status: validating
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-318: Graduate LL-IMP-026 and LL-IMP-021 into Compliance Guidelines."
tags: [task, harness_optimization]
---

# TASK-318: Graduate LL-IMP-026 and LL-IMP-021 into Compliance Guidelines

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:**
  - Trigger Retrospective: [TASK-314](../archive/TASK-314-support-multiple-walkboxes-and-convex-polygon-navigation.md)
  - Lessons Learned: [lessons_learned.md](../../lessons_learned.md) (`LL-IMP-026`, `LL-IMP-021`)
  - Active Guidelines: [tests.md](../../guidelines/tests.md), [designer.md](../../guidelines/designer.md), [code.md](../../guidelines/code.md) (`CDE-PYT-018`), [docs.md](../../guidelines/docs.md) (`DOC-GDL-001`)
  - Skills: `create-guideline-rule`, `create-compliance-test`, `manage-lessons-learned`
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `cb44d492-c9d7-40f8-8c9d-b7ca81f7dadc`
  - **Implementation Conversation ID:** `cb44d492-c9d7-40f8-8c9d-b7ca81f7dadc`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-318-thoughts.md](../../../scratch/TASK-318-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-318-preparation-logs.zip](./TASK-318-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-318-logs.zip](./TASK-318-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-318-retro-logs.zip](./TASK-318-retro-logs.zip) (Optional)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST MCP -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or call `call_mcp_tool(ServerName="ast-inspector", ToolName="ast_get_map", Arguments={})` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation (MCP Primary):** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites directly via `call_mcp_tool(ServerName="ast-inspector", ...)` (`ast_get_map`, `ast_get_modules`, `ast_find_symbol`, `ast_get_outline`, `ast_get_imports`, `ast_get_signature`, `ast_get_body`, `ast_get_callers`, `ast_get_subclasses`, `ast_get_impact`, `ast_find_tests`, `ast_get_test_func`). Fall back to `inspect_ast.py` CLI only if the MCP server is unavailable.
  3. **Targeted View Only:** Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited. `view_file` is reserved exclusively for pinpointing exact line ranges immediately before applying edits with `replace_file_content`.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)
<!--
To be filled out during the task planning phase and frozen after review. 
No modifications allowed during implementation without moving the task back to UNDER_REVIEW.
-->

### 1. Goal
Graduate two escalated operational lessons learned from [lessons_learned.md](../../lessons_learned.md) into formal, automated project-specific (`P-*`) Guideline-as-Code compliance rules (following `create-guideline-rule` and `create-compliance-test`), regenerate the corresponding guideline Markdown documents, and mark both lessons as graduated:

1. **`LL-IMP-026` (Count: 5, `[ESCALATE]`):** Graduate *Self-Contained Registry Fixtures for `pytest-xdist` Worker Isolation* into **`P-CDE-TST-001`** (`category="tests"` -> `docs/engineering/guidelines/tests.md`), requiring unit test modules under `tests/functional/` that invoke global-registry-backed canvas projection helpers to declare an explicit `autouse=True` / `scope="module"` initialization/reset fixture or explicit per-test registry initialization rather than relying on pytest collection order.
2. **`LL-IMP-021` (Count: 3, `[ESCALATE]`):** Graduate *Canvas Element State Preservation and In-Place Visibility Updates* into **`P-CDE-QT6-016`** (`category="designer"` -> `docs/engineering/guidelines/designer.md`, consistent with `P-CDE-QT6-001..015`), enforcing both sub-entity vertex selection preservation (`VertexSelectableElement` + `restore_selected_vertex_indices`) across ephemeral geometry rebuilds and in-place visibility mutation (forbidding destructive rebuild/replacement calls inside visibility toggle callbacks) under `src/pacdesigner/canvaspane/`.

### 2. Functional & Technical Acceptance Criteria
- [x] Rule `P-CDE-TST-001` (`RegistryFixtureIsolationRule`) is registered under `rules/compliance/framework/registry_fixture_rule.py` with `category="tests"`, obeys the `P-` project-specific namespace contract, and flags any test file under `tests/functional/` that invokes global-registry-backed canvas projector helpers (`create_drawable_element`, `create_projected_drawing`, `create_projected_movement_gizmo`) without a module-level `@pytest.fixture(autouse=True)` / `scope="module"` (or per-test) call to `reset_canvas_projector_registries` or `register_default_canvas_projectors`.
- [x] Rule `P-CDE-QT6-016` (`CanvasStatePreservationRule`) is registered under `rules/compliance/designer/canvas_state_preservation_rule.py` with `category="designer"`, obeys the `P-` project-specific namespace contract, and enforces:
  - `P-CDE-QT6-016-C-01`: Geometry rebuild methods (`_rebuild_geometry` or `_rebuild_*` methods calling `project_geometry_elements`) under `src/pacdesigner/canvaspane/` reference `VertexSelectableElement` / `selected_vertex_indices` and call `restore_selected_vertex_indices`.
  - `P-CDE-QT6-016-C-02`: Visibility callback methods (`_on_*visibility*`, `_update_*visibility*`) under `src/pacdesigner/canvaspane/` mutate visibility in-place and do not call destructive rebuild/replacement methods (`_rebuild_all`, `_rebuild_geometry`, `remove_element`, `add_element`, `clear`).
- [x] Isolated synthetic unit tests in `tests/tools/compliance_rules/test_registry_fixture_rule.py` and `tests/tools/compliance_rules/test_canvas_state_preservation_rule.py` verify namespace registration, positive violation detection (exact `rule_id`, line number, message), and negative compliant cases (zero false positives).
- [x] `poetry run python -m tools.ase_compliance list-rules` lists both `P-CDE-TST-001` and `P-CDE-QT6-016` with zero namespace or duplicate-ID errors.
- [x] `docs/engineering/guidelines/tests.md` and `docs/engineering/guidelines/designer.md` are regenerated via `poetry run python -m tools.ase_compliance docs --output-dir docs/engineering/guidelines --split-categories` and pass `DOC-GDL-001`.
- [x] Both `P-CDE-TST-001` and `P-CDE-QT6-016` report zero violations across the live repository during `poetry run python run_qa.py`.
- [x] `LL-IMP-026` and `LL-IMP-021` are graduated in `docs/engineering/lessons_learned.md` via `manage_lessons.py graduate` referencing `P-CDE-TST-001` and `P-CDE-QT6-016`.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Target Friction / Governance Scope
- **Source / Trigger:** `LL-IMP-026` (5 occurrences across TASK-216, TASK-275, TASK-302, TASK-313, TASK-314) & `LL-IMP-021` (3 occurrences across TASK-234, TASK-235, TASK-314)
- **Affected Skills / Scripts / Rules:**
  - `rules/compliance/framework/registry_fixture_rule.py` (`P-CDE-TST-001`)
  - `rules/compliance/designer/canvas_state_preservation_rule.py` (`P-CDE-QT6-016`)
  - `tests/tools/compliance_rules/test_registry_fixture_rule.py`
  - `tests/tools/compliance_rules/test_canvas_state_preservation_rule.py`
  - Regenerated `docs/engineering/guidelines/tests.md` and `docs/engineering/guidelines/designer.md`
  - `docs/engineering/lessons_learned.md`

- **Data Model Changes:** None.
- **Interface & API Changes:**
  - `rules/compliance/framework/registry_fixture_rule.py`:
    - `class RegistryFixtureIsolationRule(ASTFileRule)` (`id="P-CDE-TST-001"`, `category="tests"`, `default_severity=Severity.ERROR`)
    - Constants: `REGISTRY_BACKED_HELPERS: frozenset[str] = frozenset({"create_drawable_element", "create_projected_drawing", "create_projected_movement_gizmo"})`, `REGISTRY_INIT_CALLS: frozenset[str] = frozenset({"reset_canvas_projector_registries", "register_default_canvas_projectors"})`
    - Methods (keyword-only): `applies_to(self, *, file_path: Path) -> bool`, `check_ast(self, *, context: ASTContext) -> list[Violation]`
    - Check item: `P-CDE-TST-001-C-01` (`Static`, ref `RegistryFixtureIsolationRule`)
  - `rules/compliance/designer/canvas_state_preservation_rule.py`:
    - `class CanvasStatePreservationRule(ASTFileRule)` (`id="P-CDE-QT6-016"`, `category="designer"`, `default_severity=Severity.ERROR`)
    - Constants: `DESTRUCTIVE_VISIBILITY_CALLS: frozenset[str] = frozenset({"_rebuild_all", "_rebuild_geometry", "remove_element", "add_element", "clear"})`
    - Methods (keyword-only): `applies_to(self, *, file_path: Path) -> bool`, `check_ast(self, *, context: ASTContext) -> list[Violation]`
    - Check items:
      - `P-CDE-QT6-016-C-01` (`Static`, ref `CanvasStatePreservationRule`): Geometry rebuild methods preserve vertex handle selection via `VertexSelectableElement` / `restore_selected_vertex_indices`.
      - `P-CDE-QT6-016-C-02` (`Static`, ref `CanvasStatePreservationRule`): Visibility toggle callbacks mutate visibility in-place without calling destructive rebuild/replacement methods.
- **Design Decisions & Patterns:**
  - **Namespace & Category Alignment:** Both rules are project-specific (`P-` prefix under `rules/compliance/`) because they reference PAC-specific registries (`pacdesigner.canvaspane.registries`) and protocols (`VertexSelectableElement`, `SceneProjectionBuilder`). `P-CDE-TST-001` targets `category="tests"` (`tests.md`, alongside `P-CDE-FW-001`), while `P-CDE-QT6-016` targets `category="designer"` (`designer.md`, continuing `P-CDE-QT6-012..015`).
  - **Module Decomposition:** Both rules live in dedicated focused modules rather than appending to `pyside6_lifecycle_rules.py` (already 358 LOC), keeping all files well inside the green zone (`<= 200` LOC).
  - **Zero False Positives on Live Repo:**
    - `P-CDE-TST-001` accepts either a module-level `@pytest.fixture(autouse=True)` / `scope="module"` fixture calling a `REGISTRY_INIT_CALLS` function, OR every test function invoking a `REGISTRY_BACKED_HELPERS` function explicitly calling a `REGISTRY_INIT_CALLS` function (verified against `test_drawable_projection.py`, `test_registries.py`, `test_projection_builder_perspective.py`, `test_editor_pane_movement.py`).
    - `P-CDE-QT6-016` inspects `src/pacdesigner/canvaspane/` only; `_on_item_visibility_changed`'s call to `_rebuild_walkbox_connectivity()` is intentionally excluded from `DESTRUCTIVE_VISIBILITY_CALLS` because it updates only the connectivity overlay, not entity elements.
  - **Naming Hygiene (`LL-IMP-022`):** Rule classes avoid the `Test*` prefix (`RegistryFixtureIsolationRule`, `CanvasStatePreservationRule`), and unit tests live under whitelisted `tests/tools/compliance_rules/`.
- **Declarative Overrides & Behavior Suppression:** None (static AST analysis rules only; no runtime engine or designer behavior changes).
- **Target Files & Work Packages:**
  - [x] **WP1: Implement `P-CDE-TST-001` (`RegistryFixtureIsolationRule`) & Unit Tests**
    - Source: `rules/compliance/framework/registry_fixture_rule.py` (NEW)
    - Tests: `tests/tools/compliance_rules/test_registry_fixture_rule.py` (NEW)
    - Gate: `poetry run pytest tests/tools/compliance_rules/test_registry_fixture_rule.py -v` + `poetry run python -m tools.ase_compliance check --stage qa --rule P-CDE-TST-001` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: Implement `P-CDE-QT6-016` (`CanvasStatePreservationRule`) & Unit Tests**
    - Source: `rules/compliance/designer/canvas_state_preservation_rule.py` (NEW)
    - Tests: `tests/tools/compliance_rules/test_canvas_state_preservation_rule.py` (NEW)
    - Gate: `poetry run pytest tests/tools/compliance_rules/test_canvas_state_preservation_rule.py -v` + `poetry run python -m tools.ase_compliance check --stage qa --rule P-CDE-QT6-016` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: Regenerate Guidelines & Graduate Lessons Learned**
    - Docs: `docs/engineering/guidelines/tests.md`, `docs/engineering/guidelines/designer.md` (regenerated via `ase_compliance docs --split-categories`), `docs/engineering/lessons_learned.md` (updated via `manage_lessons.py graduate`)
    - Gate: `poetry run python -m tools.ase_compliance list-rules` + `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-GDL-001` -> `git commit`
  - [x] **WP4: Compliance, Independent Audit & Full Quality Gate**
    - Verification: `poetry run python run_qa.py` (Full monolithic QA gate) + independent read-only subagent audit against `create-guideline-rule`, `create-compliance-test`, and `TASK-318` ACs -> final atomic commit
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :---: | :---: | :--- |
  | `rules/compliance/framework/registry_fixture_rule.py` | Source (Rule) | 0 (NEW) | ~140 | Keep (Green Zone) |
  | `rules/compliance/designer/canvas_state_preservation_rule.py` | Source (Rule) | 0 (NEW) | ~170 | Keep (Green Zone) |
  | `tests/tools/compliance_rules/test_registry_fixture_rule.py` | Test | 0 (NEW) | ~110 | Keep (Green Zone) |
  | `tests/tools/compliance_rules/test_canvas_state_preservation_rule.py` | Test | 0 (NEW) | ~130 | Keep (Green Zone) |
- **ADR Reference:** None required (extends existing Guideline-as-Code `rules/compliance/` suite).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](../../guidelines/tests.md).
*(If deviations were necessary, document them here explicitly with justification)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Compliance Rules (`rules/compliance/`)**
  - [NEW] [registry_fixture_rule.py](file:///c:/ieu/projects/pointAndClick/rules/compliance/framework/registry_fixture_rule.py) (`P-CDE-TST-001`, `RegistryFixtureIsolationRule`)
  - [NEW] [canvas_state_preservation_rule.py](file:///c:/ieu/projects/pointAndClick/rules/compliance/designer/canvas_state_preservation_rule.py) (`P-CDE-QT6-016`, `CanvasStatePreservationRule`)

#### Test Code Changes (New & Modified Tests)
- [x] **Compliance Rule & Registry Unit Tests**
  - [NEW] [test_registry_fixture_rule.py](file:///c:/ieu/projects/pointAndClick/tests/tools/compliance_rules/test_registry_fixture_rule.py)
  - [NEW] [test_canvas_state_preservation_rule.py](file:///c:/ieu/projects/pointAndClick/tests/tools/compliance_rules/test_canvas_state_preservation_rule.py)
  - [MODIFY] [test_registries.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvaspane/registries/test_registries.py) (added module-level `@pytest.fixture(autouse=True)` calling `reset_canvas_projector_registries()` after `P-CDE-TST-001` caught 3 unisolated registry tests)

### 3. Execution Log / Notes
- **WP1:** Implemented `P-CDE-TST-001` (`RegistryFixtureIsolationRule`) and 5 isolated synthetic unit tests. Running `P-CDE-TST-001` against the live repository immediately surfaced 3 unisolated tests in `test_registries.py`; added an `autouse=True` reset fixture so all 14 tests and `P-CDE-TST-001` pass with 0 violations. Ruff format/lint, Pyright, and Docstring checks all pass in `--preflight` (only expected `DOC-GDL-001` pending WP3 guideline regeneration).
- **WP2:** Implemented `P-CDE-QT6-016` (`CanvasStatePreservationRule`) and 5 isolated synthetic unit tests covering both `P-CDE-QT6-016-C-01` (geometry rebuild selection preservation) and `P-CDE-QT6-016-C-02` (in-place visibility toggle mutation). Live repo check passes with 0 violations.
- **WP3:** Regenerated `docs/engineering/guidelines/{tests,designer}.md` via `ase_compliance docs --split-categories`, graduated `LL-IMP-026 -> P-CDE-TST-001` and `LL-IMP-021 -> P-CDE-QT6-016` in `docs/engineering/lessons_learned.md`, verified `list-rules` shows both rules, and confirmed `run_qa.py --preflight` passes all 8 static checks (including `ASE Static Compliance Check` and `DOC-GDL-001`).
- **WP4 (Independent Audit):** Fresh read-only `research` subagent (`Compliance Rule Auditor`, conversation `4f42c691-14aa-4fa3-892c-f969d8d98355`) audited all 9 changed files across namespace contract, code hygiene, deterministic AST logic, synthetic test quality, and guidelines/lessons sync. Verdict: **PASS** (0 defects).

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/tools/compliance_rules/test_registry_fixture_rule.py tests/tools/compliance_rules/test_canvas_state_preservation_rule.py tests/functional/unit/pacdesigner/canvaspane/registries/test_registries.py -v` (all passed)
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py` (all 15/15 checks passed)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Modified skill, rule, or governance script verified via test or dry-run
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (93.74s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.37s)
  [PASS]  Ruff Lint Check (Framework) (0.30s)
  [PASS]  Pyright Type Check (Framework) (43.37s)
  [PASS]  ASE Static Compliance Check (47.83s)
  [PASS]  Pytest Functional (Framework) (58.18s)
  [PASS]  Pytest E2E (Scene Designer) (18.23s)
  [PASS]  Pytest E2E (Framework) (14.90s)
  [PASS]  Pytest Tools (56.00s)
  [PASS]  Pytest Repository Scripts (14.60s)
  [PASS]  Pytest Agent Skills (73.88s)
  [PASS]  Ruff Format Check (Demo Game) (0.23s)
  [PASS]  Ruff Lint Check (Demo Game) (0.23s)
  [PASS]  Pyright Type Check (Demo Game) (6.81s)
  [PASS]  Pytest Functional (Demo Game) (16.01s)
  [PASS]  Pytest Compliance (Demo Game) (12.10s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 6 user turns / 60 agent steps
- **Phases (Tools & Turns):** Prep: 60 tools (4 user turns) | Impl: 50 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 6 calls (before first code edit) | Prep Orient: 60 calls
- **Total Tool Invocations:** 110
- **Top Tools:** `read_file`: 29 (26.4%), `run_command`: 24 (21.8%), `call_mcp_tool`: 18 (16.4%), `update_focus`: 13 (11.8%), `edit_file`: 13 (11.8%)
- **Code Churn:** +869 / -145 lines (Net: +724, Total: 1014 across 7 files)
- **Read-to-Write Ratio:** 1.50 | **AST-to-View Ratio:** 0.62 | **Targeted Inspection Ratio:** 0.66

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file re-editing detected (3 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- Graduated `LL-IMP-026` (`P-CDE-TST-001`) and `LL-IMP-021` (`P-CDE-QT6-016`); `P-CDE-TST-001` immediately caught 3 unisolated registry tests in `test_registries.py` during live verification.
- Minor skill doc drift noted: `.agents/skills/create-compliance-test/SKILL.md` example references `ASTContext.from_file(file_path=...)`, whereas the canonical signature in `tools/ase_compliance/core/context.py` is `ASTContext.from_file(path=...) -> ASTContext | None`.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-318-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

