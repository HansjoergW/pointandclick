---
id: TASK-282
title: Migrate Remaining Compliance Rules with Generic Built-ins and Project Rules
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-282: Migrate Remaining Compliance Rules with Generic Built-ins and Project Rules."
tags: [task, harness_optimization]
---

# TASK-282: Migrate Remaining Compliance Rules with Generic Built-ins and Project Rules

## metadata
- **Status:** VALIDATING
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Migration Report: [compliance_migration_final_report.md](../../reports/compliance_migration_final_report.md)
  - Legacy Traceability Table: [traceability_table.md](../../../../tools/ase_compliance/docs/traceability_table.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (`tests.md`, `designer.md`, `architecture.md`, `code.md`, `game.md`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `b2eaa8a8-e0ba-46bd-8490-2e04d085e32e`
  - **Implementation Conversation ID:** `b2eaa8a8-e0ba-46bd-8490-2e04d085e32e`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-282-thoughts.md](../../../scratch/TASK-282-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-282-preparation-logs.zip](./TASK-282-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-282-logs.zip](./TASK-282-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-282-retro-logs.zip](./TASK-282-retro-logs.zip) (Optional)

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
Audit and migrate all remaining unimplemented compliance rules identified in `compliance_migration_final_report.md` and `traceability_table.md` (including `CDE-TST-007`, `CDE-E2E-006`, `CDE-TST-004`/`006`/`012`, `CDE-QT6-002`/`003`/`006`/`009`/`010`, `DES-ARC-004`, `ARC-GAM-002..004`, `ARC-LAY-003`/`004`/`006`/`007`/`008`/`010`/`014`, `CDE-INK-002`/`003`, `CDE-PYT-013`/`021`, `DOC-AST-002`/`003`).
Prioritize implementing rules generically as **built-in rules** under `tools/ase_compliance/builtin_rules/` (for example, enforcing that functional/unit/integration/E2E tests only define and reference resources located under `tests/functional/` or synthetic `tmp_path` rather than `demo_game/` or external directories), and place only rules with genuine project-specific dependencies under `rules/compliance/`. Ensure all migrated rules are documented in `docs/engineering/guidelines/*.md` via `ase-compliance docs` and covered by unit tests under `tests/tools/ase_compliance/`.

### 2. Functional & Technical Acceptance Criteria
- [ ] All missing compliance rules from `compliance_migration_final_report.md` are classified and implemented with explicit Rule IDs:
  - **Built-in Rules (`tools/ase_compliance/builtin_rules/`):** `CDE-TST-007`, `CDE-TST-004`, `CDE-TST-006`, `CDE-TST-012`, `CDE-PYT-013`, `CDE-PYT-021`, `ARC-LAY-007`, `DOC-AST-003`.
  - **Project Rules (`rules/compliance/`):** `CDE-E2E-004`, `CDE-E2E-005`, `CDE-E2E-006`, `DES-ARC-004`, `CDE-QT6-002`, `CDE-QT6-003`, `CDE-QT6-006`, `CDE-QT6-009`, `CDE-QT6-010`, `ARC-GAM-002`, `ARC-GAM-003`, `ARC-GAM-004`, `ARC-LAY-003`, `ARC-LAY-004`, `ARC-LAY-008`, `ARC-LAY-010`, `ARC-LAY-014`, `CDE-INK-002`, `CDE-INK-003`, `DOC-AST-002`.
  - **Superseded / Consolidated:** `ARC-LAY-006` explicitly mapped as superseded by `CDE-PYT-018` in `compliance_migration_final_report.md`.
- [ ] `CDE-TST-007` (*Test Resource Isolation*) is implemented generically in `tools/ase_compliance/builtin_rules/tests/` and verifies that tests under `tests/functional/` only define/reference resources under `tests/functional/` or `tmp_path` (forbidding `demo_game/`, `localtools/`, etc. via configurable `[tool.ase-compliance.rules."CDE-TST-007"]`).
- [ ] Every newly implemented rule has unit tests under `tests/tools/ase_compliance/` (testing both compliant and violating fixtures).
- [ ] `poetry run python -m tools.ase_compliance docs` regenerates `docs/engineering/guidelines/*.md` with zero freshness drift (`DOC-GDL-001`), and `poetry run python run_qa.py` passes with 0 errors.

### 3. Architecture & Design Specification (The "Design-Freeze")
<!-- 
Architecture and design decisions must be clarified during the review phase. 
This prevents the agent or developer from making ad-hoc structural decisions during implementation.
If a decision affects the global architecture, write an ADR first or update the global Guidelines.
-->
#### Target Friction / Governance Scope
- **Source / Trigger:** Gap audit of [compliance_migration_final_report.md](../../reports/compliance_migration_final_report.md) vs. active rules in `tools.ase_compliance list-rules` (missing `CDE-TST-007`, `CDE-E2E-006`, and ~25+ legacy rules).
- **Affected Skills / Scripts / Rules:** `tools/ase_compliance/builtin_rules/`, `rules/compliance/`, `docs/engineering/guidelines/*.md`, `tests/tools/ase_compliance/`.

- **Data Model Changes:** None (extends `RuleMetadata` / `pyproject.toml` `[tool.ase-compliance.rules]` configuration entries only).
- **Interface & API Changes:**
  - Configurable rule options in `pyproject.toml` for generic built-in rules:
    - `[tool.ase-compliance.rules."CDE-TST-007"]`: `test_roots = ["tests/functional"]`, `forbidden_prefixes = ["demo_game", "localtools"]`, `allowed_resource_roots = ["tests/functional", "tests/support"]`.
    - `[tool.ase-compliance.rules."ARC-LAY-007"]`: `suffix_mappings` for configurable semantic class suffix checks.
    - `[tool.ase-compliance.rules."DOC-AST-003"]`: `yaml_globs` and `coordinate_keys` for flow-sequence formatting.
- **Design Decisions & Patterns:**
  - **Built-in First:** Rules without hardcoded `pacframework`/`pacdesigner`/`demo_game`/`bink` dependencies are implemented as generic configurable rules under `tools/ase_compliance/builtin_rules/`.
  - **Project Rules Only When Coupled:** Rules inspecting `pacframework` layers, `PySide6`/`QGraphicsItem` contracts, `Ink`/`bink` knots, or `demo_game/assets/` layout live under `rules/compliance/`.
  - **Module Size Compliance (`CDE-PYT-018`):** Because `tools/ase_compliance/builtin_rules/code/python_rules.py` is already 497 LOC, new Python coding rules (`CDE-PYT-013`, `CDE-PYT-021`, `ARC-LAY-007`) are placed in dedicated new submodules rather than appended to `python_rules.py`.
- **Declarative Overrides & Behavior Suppression:** N/A (static compliance analysis only).
- **Target Files & Work Packages:**
  - [ ] **WP1: Generic Test Isolation & Hygiene Built-in Rules (`CDE-TST-007`, `CDE-TST-004`, `CDE-TST-006`, `CDE-TST-012`)**
    - Source: `tools/ase_compliance/builtin_rules/tests/test_isolation.py`, `tools/ase_compliance/builtin_rules/tests/test_structure.py`, `tools/ase_compliance/builtin_rules/tests/test_hygiene.py`, `pyproject.toml`
    - Tests: `tests/tools/ase_compliance/test_test_isolation_rule.py`, `tests/tools/ase_compliance/test_test_hygiene_rules.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [ ] **WP2: Generic Code & YAML Built-in Rules (`CDE-PYT-013`, `CDE-PYT-021`, `ARC-LAY-007`, `DOC-AST-003`)**
    - Source: `tools/ase_compliance/builtin_rules/code/signature_rules.py`, `tools/ase_compliance/builtin_rules/code/ui_complexity.py`, `tools/ase_compliance/builtin_rules/code/naming_rules.py`, `tools/ase_compliance/builtin_rules/docs/yaml_rules.py`
    - Tests: `tests/tools/ase_compliance/test_signature_and_naming_rules.py`, `tests/tools/ase_compliance/test_yaml_flow_rule.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [ ] **WP3: Project-Specific E2E & PySide6 Designer Rules (`CDE-E2E-004..006`, `DES-ARC-004`, `CDE-QT6-002/003/006/009/010`)**
    - Source: `rules/compliance/designer/e2e_rules.py`, `rules/compliance/designer/pyside6_rules.py`
    - Tests: `tests/tools/ase_compliance/test_designer_e2e_and_qt_rules.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [ ] **WP4: Project-Specific Architecture, Game, Narrative & Asset Rules (`ARC-LAY-003/004/008/010/014`, `ARC-GAM-002..004`, `CDE-INK-002/003`, `DOC-AST-002`)**
    - Source: `rules/compliance/architecture/layer_boundaries.py`, `rules/compliance/game/game_and_designer_rules.py`, `rules/compliance/game/narrative_rules.py`, `rules/compliance/game/asset_rules.py`
    - Tests: `tests/tools/ase_compliance/test_project_architecture_and_game_rules.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [ ] **WP5: Guideline Regeneration, Report Sync & Full Quality Gate**
    - Source: `docs/engineering/guidelines/*.md` (via `ase-compliance docs`), `docs/engineering/reports/compliance_migration_final_report.md`
    - Verification: `poetry run python run_qa.py` -> final atomic commit
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `tools/ase_compliance/builtin_rules/code/python_rules.py` | Source | 497 | 0 | Do not modify; use new submodules (`signature_rules.py`, `ui_complexity.py`) |
  | `tools/ase_compliance/builtin_rules/tests/test_structure.py` | Source | 82 | ~60 | Keep (142 LOC total) |
  | `tools/ase_compliance/builtin_rules/tests/test_isolation.py` | Source | 0 (new) | ~120 | New cohesive module |
  | `rules/compliance/designer/e2e_rules.py` | Source | 155 | ~150 | Keep (~305 LOC total) |
  | `rules/compliance/designer/pyside6_rules.py` | Source | 188 | ~220 | Keep (~408 LOC total) |
  | `rules/compliance/game/game_and_designer_rules.py` | Source | 150 | ~150 | Keep (~300 LOC total) |
  | `rules/compliance/architecture/layer_boundaries.py` | Source | 0 (new) | ~220 | New cohesive module |
  | `tests/tools/ase_compliance/test_*.py` | Test | 0 (new) | ~150–250 each | Split per WP (<300 LOC each) |
- **ADR Reference:** [Link to ADR if a complex/wide-reaching architecture change is introduced]

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///path/to/guidelines).
*(If deviations were necessary, document them here explicitly with justification)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **WP1: Generic Test Isolation & Hygiene Rules**
  - [NEW] `tools/ase_compliance/builtin_rules/tests/test_isolation.py` (`TestResourceIsolationRule` / `CDE-TST-007`)
  - [NEW] `tools/ase_compliance/builtin_rules/tests/test_hygiene.py` (`UnitTestTargetImportRule` / `CDE-TST-004`, `IntegrationTestDocstringRule` / `CDE-TST-006`, `ScriptTestSeparationRule` / `CDE-TST-012`)
- [x] **WP2: Generic Code & YAML Built-in Rules**
  - [NEW] `tools/ase_compliance/builtin_rules/code/signature_rules.py` (`AbstractInputCollectionsRule` / `CDE-PYT-013`)
  - [NEW] `tools/ase_compliance/builtin_rules/code/ui_complexity.py` (`UiMethodDecompositionRule` / `CDE-PYT-021`)
  - [NEW] `tools/ase_compliance/builtin_rules/code/naming_rules.py` (`SemanticClassSuffixRule` / `ARC-LAY-007`)
  - [NEW] `tools/ase_compliance/builtin_rules/docs/yaml_rules.py` (`YamlFlowCoordinateRule` / `DOC-AST-003`)
- [x] **WP3: Project-Specific E2E & PySide6 Designer Rules**
  - [MODIFY] `rules/compliance/designer/e2e_rules.py` (`CDE-E2E-004`, `CDE-E2E-005`, `CDE-E2E-006`)
  - [MODIFY] `rules/compliance/designer/pyside6_rules.py` (`DES-ARC-004`, `CDE-QT6-002`, `CDE-QT6-003`, `CDE-QT6-006`, `CDE-QT6-009`, `CDE-QT6-010`)
- [x] **WP4: Project-Specific Architecture, Game, Narrative & Asset Rules**
  - [NEW] `rules/compliance/architecture/layer_boundaries.py` (`ARC-LAY-003`, `ARC-LAY-004`, `ARC-LAY-008`, `ARC-LAY-010`, `ARC-LAY-014`)
  - [MODIFY] `rules/compliance/game/game_and_designer_rules.py` (`ARC-GAM-002`, `ARC-GAM-003`, `ARC-GAM-004`)
  - [NEW] `rules/compliance/game/narrative_rules.py` (`CDE-INK-002`, `CDE-INK-003`)
  - [NEW] `rules/compliance/game/asset_rules.py` (`DOC-AST-002`)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] `tests/tools/ase_compliance/test_test_isolation_rule.py`
  - [NEW] `tests/tools/ase_compliance/test_test_hygiene_rules.py`
  - [MOVE] `tests/functional/unit/tools/task_efficiency/dashboard/test_spec_stats.py` -> `tests/tools/task_efficiency/test_dashboard_spec_stats.py` (`CDE-TST-012`)
  - [NEW] `tests/tools/ase_compliance/test_signature_and_naming_rules.py`
  - [NEW] `tests/tools/ase_compliance/test_yaml_flow_rule.py`
  - [NEW] `tests/tools/ase_compliance/test_designer_e2e_and_qt_rules.py`
  - [NEW] `tests/tools/ase_compliance/test_project_architecture_and_game_rules.py`

### 3. Execution Log / Notes
- **WP1:** Implemented generic test isolation & hygiene built-in rules (`CDE-TST-007`, `CDE-TST-004`, `CDE-TST-006`, `CDE-TST-012`); 5/5 targeted unit tests and `ase_compliance` check passed with 0 violations.
- **WP2:** Implemented generic code & YAML built-in rules (`CDE-PYT-013` as advisory warning in `pyproject.toml`, `CDE-PYT-021`, `ARC-LAY-007`, `DOC-AST-003`); 4/4 targeted unit tests passed.
- **WP3:** Implemented Designer E2E & PySide6 rules (`CDE-E2E-004..006`, `DES-ARC-004`, `CDE-QT6-002/003/006/009/010`); 2/2 targeted unit tests and `--preflight` passed.
- **WP4:** Implemented project architecture, game, narrative & asset rules (`ARC-LAY-003/004/008/010/014`, `ARC-GAM-002..004`, `CDE-INK-002/003`, `DOC-AST-002`); 2/2 targeted unit tests and `--preflight` passed.
- **Audit & WP5:** Independent `research` subagent (`4f4d570f-13cc-46e4-8017-2f99a97bea5c`) identified 3 code defects (`CDE-QT6-010` base class, Section I.3 config-key alignment in `CDE-TST-007`/`ARC-LAY-007`/`DOC-AST-003` + `pyproject.toml`, and `ast.Import` handling in `ARC-GAM-003`/`004`); all defects fixed and `compliance_migration_final_report.md` synced (`ARC-LAY-006` -> `CDE-PYT-018`).

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests (Compliance Rules):** `poetry run pytest tests/tools/ase_compliance/ -q` -> **104 passed** (3.11s)
- [x] **Static Code Analysis & Compliance:** Ruff, Pyright, and `ASE Static Compliance Check` (all 74 rules) -> **PASS**
- [ ] **Full QA Gate (`poetry run python run_qa.py`):** 13/14 checks passed; `Pytest Functional (Framework)` blocked by headless Windows OpenGL driver (`pyglet.gl.lib.MissingFunctionException: wglChoosePixelFormatARB is not exported by the available OpenGL driver`).

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Modified skill, rule, or governance script verified via test or dry-run
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```bash
$ poetry run pytest tests/tools/ase_compliance/ -q
104 passed, 116 warnings in 3.11s

$ poetry run python run_qa.py
  [PASS]  Ruff Format Check (Framework) (0.30s)
  [PASS]  Ruff Lint Check (Framework) (0.29s)
  [PASS]  Pyright Type Check (Framework) (36.70s)
  [PASS]  ASE Static Compliance Check (32.42s)
  [FAIL]  Pytest Functional (Framework) (48.87s)  # MissingFunctionException: wglChoosePixelFormatARB (headless OpenGL driver)
  [PASS]  Pytest E2E (Scene Designer) (9.68s)
  [PASS]  Pytest Tools (30.14s)
  [PASS]  Pytest Repository Scripts (14.19s)
  [PASS]  Pytest Agent Skills (68.79s)
  [PASS]  Ruff Format Check (Demo Game) (0.24s)
  [PASS]  Ruff Lint Check (Demo Game) (0.24s)
  [PASS]  Pyright Type Check (Demo Game) (6.91s)
  [PASS]  Pytest Functional (Demo Game) (11.21s)
  [PASS]  Pytest Compliance (Demo Game) (10.60s)
```

---

## IV. Retrospective & Efficiency Analysis
<!--
Automatically populated by finalize-task or filled out during task closing.
Captures quantitative efficiency metrics, detected hotspots/loops, and actionable learnings.
-->

### 1. Quantitative Metrics
<!-- Rendered from TaskEfficiencyReport (Steps, Turns, Tool Breakdown, Ratios) -->
- **Turns & Steps:** [Turns / Tool Calls]
- **Tool Distribution:** [Tool Percentages]
- **Code Churn:** [Lines added/deleted/net]

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:** [Files inspected >= 4 times]
- **Inspection Loops:** [Repeated identical view ranges or redundant AST queries]

### 3. Detected Recurrences & Lessons Evaluated
- [Known operational friction patterns cross-referenced against docs/engineering/lessons_learned.md]

### 4. Actionable Lessons Learned for Repository
<!-- Candidate learnings to be synchronized with docs/engineering/lessons_learned.md -->
- None

---

## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-282-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

