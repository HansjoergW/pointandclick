---
id: TASK-307
title: Remediate FW Spec Gaps and Add Spec-Surface Anti-Drift Compliance Rule
type: task
status: active
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-307: Remediate FW Spec Gaps and Add Spec-Surface Anti-Drift Compliance Rule."
tags: [task, harness_optimization]
---

# TASK-307: Remediate FW Spec Gaps and Add Spec-Surface Anti-Drift Compliance Rule

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Prerequisite Audit: [TASK-306](../archive/TASK-306-audit-framework-public-surface-and-fw-spec-completeness.md) ([fw_spec_completeness_audit.md](../../reports/fw_spec_completeness_audit.md))
  - Specifications: [fw/README.md](../../../product/specs/fw/README.md) (all `docs/product/specs/fw/FW-*.md`)
  - Follow-Up Task: [TASK-308](../planned/TASK-308-author-framework-user-documentation-from-complete-fw-spec-catalog.md)
  - Active Guidelines: [docs.md](../../guidelines/docs.md), [spec.md](../../guidelines/spec.md), [code.md](../../guidelines/code.md), [tests.md](../../guidelines/tests.md), [architecture.md](../../guidelines/architecture.md)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `08ef9fe3-8e85-47d1-ab1f-fcea14c47b85`
  - **Implementation Conversation ID:** `08ef9fe3-8e85-47d1-ab1f-fcea14c47b85`
  - **Retrospective Conversation ID:** `08ef9fe3-8e85-47d1-ab1f-fcea14c47b85`
  - **Design & Thought Log:** [TASK-307-thoughts.md](../../../scratch/TASK-307-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-307-preparation-logs.zip](./TASK-307-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-307-logs.zip](./TASK-307-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-307-retro-logs.zip](./TASK-307-retro-logs.zip) (Optional)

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
Close all framework specification gaps identified by `TASK-306` ([fw_spec_completeness_audit.md](../../reports/fw_spec_completeness_audit.md)) — creating the missing `FW-TESTING` specification document for `src/pacframework/testing/` and remediating all 13 feature/contract/drift gaps across the existing `FW-*` specs — so `docs/product/specs/fw/` forms a complete, 100%-coverage inventory of user-facing framework functionality ready for `TASK-308`.

In addition, implement an automated anti-drift compliance rule (`P-DOC-SPC-007` under `rules/compliance/spec/surface_ownership_rule.py` with isolated unit tests in `tests/tools/compliance_rules/test_surface_ownership_rule.py` and SSOT ownership manifest `docs/product/specs/fw/surface_ownership.yaml`) so future public `pacframework`/`paccli` packages or framework CLI entrypoints cannot be introduced without being mapped to a valid `FW-*` spec or explicitly marked `internal`. Finally, remove stale `data/schemas/` references from `README.md` and `.agents/AGENTS.md` (schemas are dynamically exported via `pac schema export`).

### 2. Functional & Technical Acceptance Criteria
- [x] `docs/product/specs/fw/FW-TESTING.md` (`SPEC-FW-TESTING`) exists with features `F-FW-TESTING-001` through `F-FW-TESTING-004`, valid 5-char hashes, `Status: IMPLEMENTED`, `Tested: true`, and matching `@pytest.mark.spec(...)` markers in `tests/functional/unit/pacframework/testing/`.
- [x] All 13 specification gaps and drift findings from `fw_spec_completeness_audit.md` (Section 3.2 & 4.2) are remediated across `FW-ENGINE-BOOTSTRAP.md`, `FW-UI-HUD.md`, `FW-NARRATIVE-CUTSCENES.md`, `FW-SCENE-RENDERING.md`, `FW-INTERACTION-INVENTORY.md`, `FW-SAVEGAME.md`, `FW-I18N.md`, and `FW-LPC-CLI.md`, with valid hashes and matching `@pytest.mark.spec(...)` markers in existing test suites.
- [x] `docs/product/specs/fw/README.md` (and `docs/product/specs/README.md`) is regenerated to include `FW-TESTING` and updated feature counts/dependency edges, and `docs/product/usecases/fw/e2e_coverage.yaml` registers every newly added `F-FW-*` constraint with matching hashes (0 drift, 0 uncovered gaps under `DOC-SPC-006`).
- [x] `docs/product/specs/fw/surface_ownership.yaml` maps 100% of packages under `src/pacframework/` and `src/paccli/` plus framework CLI entrypoints in `pyproject.toml` `[project.scripts]` to valid `FW-*` spec IDs or explicit `internal` exclusions.
- [x] Project-specific compliance rule `P-DOC-SPC-007` (`FrameworkSurfaceOwnershipRule` in `rules/compliance/spec/surface_ownership_rule.py`) passes isolated unit tests (`tests/tools/compliance_rules/test_surface_ownership_rule.py`) verifying: (a) `P-` namespace registration, (b) unmapped package detection, (c) stale/orphan package & invalid `FW-*` spec ID detection, (d) unmapped `[project.scripts]` framework entrypoint detection, and (e) clean pass on compliant synthetic fixtures.
- [x] Generated guideline Markdown under `docs/engineering/guidelines/` is regenerated via `poetry run python -m tools.ase_compliance docs --output-dir docs/engineering/guidelines --split-categories` and passes `DOC-GDL-001`.
- [x] Stale `data/schemas/` references are removed from `README.md` and `.agents/AGENTS.md` and replaced with accurate `pac schema export` / Pydantic schema references.
- [x] Full QA suite (`poetry run python run_qa.py`) and independent read-only subagent audit pass with 0 violations and 0 specification drift (`DOC-SPC-002`, `DOC-SPC-006`, `P-DOC-SPC-007`).

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Target Friction / Governance Scope
- **Source / Trigger:** `TASK-306` FW Spec Completeness Audit ([fw_spec_completeness_audit.md](../../reports/fw_spec_completeness_audit.md)) — preventing user-facing framework packages, CLI commands, and pytest plugins from silently drifting outside `docs/product/specs/fw/`.
- **Affected Skills / Scripts / Rules:**
  - New spec: `docs/product/specs/fw/FW-TESTING.md` (`SPEC-FW-TESTING`)
  - Updated specs: `FW-ENGINE-BOOTSTRAP.md`, `FW-UI-HUD.md`, `FW-NARRATIVE-CUTSCENES.md`, `FW-SCENE-RENDERING.md`, `FW-INTERACTION-INVENTORY.md`, `FW-SAVEGAME.md`, `FW-I18N.md`, `FW-LPC-CLI.md`
  - Spec overviews & E2E coverage SSOT: `docs/product/specs/fw/README.md`, `docs/product/specs/README.md`, `docs/product/usecases/fw/e2e_coverage.yaml`
  - New SSOT manifest: `docs/product/specs/fw/surface_ownership.yaml`
  - New project compliance rule: `rules/compliance/spec/surface_ownership_rule.py` (`P-DOC-SPC-007`)
  - New isolated unit tests: `tests/tools/compliance_rules/test_surface_ownership_rule.py`
  - Regenerated guidelines: `docs/engineering/guidelines/spec.md` (and any updated category files)
  - Stale doc cleanup: `README.md`, `.agents/AGENTS.md`

- **Data Model Changes:**
  - None in `src/pacframework/`.
  - New YAML SSOT manifest `docs/product/specs/fw/surface_ownership.yaml` with top-level mappings:
    - `packages: dict[str, list[str] | Literal["internal"]]` — relative POSIX package paths under `src/pacframework/` and `src/paccli/` mapped to valid `FW-*` spec Context IDs (or `"internal"`).
    - `entrypoints: dict[str, list[str] | Literal["internal"]]` — `[project.scripts]` names from `pyproject.toml` mapped to valid `FW-*` spec Context IDs (or `"internal"`, e.g. `pac-designer: internal` since `pac-designer` is governed by `DSN-*` specs).
- **Interface & API Changes:**
  - **Compliance Rule (`rules/compliance/spec/surface_ownership_rule.py`):**
    - `class FrameworkSurfaceOwnershipRule(ProjectRule)` with `RuleMetadata(id="P-DOC-SPC-007", category="spec", ...)` and 3 `CheckItem`s:
      - `P-DOC-SPC-007-C-01`: Every package directory (containing `__init__.py`) under `src/pacframework/` and `src/paccli/` is declared in `docs/product/specs/fw/surface_ownership.yaml`.
      - `P-DOC-SPC-007-C-02`: Every `surface_ownership.yaml` entry references an existing package directory and valid `FW-*` spec file(s) under `docs/product/specs/fw/` (or `"internal"`).
      - `P-DOC-SPC-007-C-03`: Every `[project.scripts]` CLI entrypoint in `pyproject.toml` is declared in `surface_ownership.yaml` under `entrypoints:` mapped to valid `FW-*` spec ID(s) or `"internal"`.
    - Keyword-only `check_project(self, *, context: ProjectContext) -> list[Violation]` using `tomllib` (stdlib) and `yaml.safe_load`.
- **Design Decisions & Patterns:**
  - **Rule ID Allocation (`P-DOC-SPC-007`):** `P-DOC-SPC-001`, `P-DOC-SPC-003`, `P-DOC-SPC-004` already exist in `rules/compliance/spec/spec_rules.py`, and built-ins `DOC-SPC-002`, `DOC-SPC-005`, `DOC-SPC-006` exist in `tools/ase_compliance/`. Using `P-DOC-SPC-007` in a dedicated module `rules/compliance/spec/surface_ownership_rule.py` obeys the `P-` project namespace contract (`create-guideline-rule`) and keeps `spec_rules.py` cohesive.
  - **E2E Coverage Disposition:** Newly documented constraints in `FW-TESTING` and the 8 updated `FW-*` specs represent already-implemented developer/testing/config/exception contracts verified by unit tests. They will be registered in `docs/product/usecases/fw/e2e_coverage.yaml` (under `covered:` where already exercised by an existing `UC-FW-*`, or under `excluded:` with explicit unit-test rationale matching existing `F-FW-I18N-004-C-*` entries) — no new E2E test suites are authored in `TASK-307`.
  - **`FW-LPC-CLI` Drift Fix:** Fix obsolete `src/pacframework/cli/` → `src/paccli/commands/` and `pac editor sprite` / `pac lpc creator` → `pac lpc-creator`; promote `F-FW-LPC-CLI-002-C-002` to `IMPLEMENTED` with `@pytest.mark.spec` marker while keeping `F-FW-LPC-CLI-001` (`pac lpc setup`) as `DRAFT` (deferred to `TASK-249`).
- **Declarative Overrides & Behavior Suppression:** N/A (no runtime engine behavior modified).
- **Target Files & Work Packages:**
  - [x] **WP1: Anti-Drift Rule (`P-DOC-SPC-007`), Surface Ownership SSOT & Unit Tests (Rule-First)**
    - Source: `rules/compliance/spec/surface_ownership_rule.py` (NEW), `docs/product/specs/fw/surface_ownership.yaml` (NEW)
    - Tests: `tests/tools/compliance_rules/test_surface_ownership_rule.py` (NEW)
    - Gate: `poetry run pytest tests/tools/compliance_rules/test_surface_ownership_rule.py -v` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: Author `FW-TESTING.md` (`SPEC-FW-TESTING`) & Link `@pytest.mark.spec` Markers**
    - Docs: `docs/product/specs/fw/FW-TESTING.md` (NEW)
    - Tests: Add `@pytest.mark.spec("F-FW-TESTING-...")` markers to existing unit tests under `tests/functional/unit/pacframework/testing/`
    - Gate: `poetry run pytest tests/functional/unit/pacframework/testing/ -q` + `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-SPC-002` -> `git commit`
  - [x] **WP3: Remediate 13 Gaps Across 8 Existing `FW-*` Specs & Link `@pytest.mark.spec` Markers**
    - Docs: `docs/product/specs/fw/FW-ENGINE-BOOTSTRAP.md`, `FW-UI-HUD.md`, `FW-NARRATIVE-CUTSCENES.md`, `FW-SCENE-RENDERING.md`, `FW-INTERACTION-INVENTORY.md`, `FW-SAVEGAME.md`, `FW-I18N.md`, `FW-LPC-CLI.md`
    - Tests: Add `@pytest.mark.spec("F-FW-...")` markers to existing mirrored unit test suites covering each remediated constraint
    - Gate: Targeted pytest on modified test files + `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-SPC-002` -> `git commit`
  - [x] **WP4: Sync E2E Coverage SSOT, Spec Overviews, Generated Guidelines & Stale `data/schemas/` Docs**
    - Docs: `docs/product/usecases/fw/e2e_coverage.yaml`, `docs/product/specs/fw/README.md`, `docs/product/specs/README.md`, `docs/engineering/guidelines/spec.md`, `README.md`, `.agents/AGENTS.md`
    - Gate: `poetry run python -m tools.ase_compliance docs --output-dir docs/engineering/guidelines --split-categories` + `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-GDL-001 --rule DOC-SPC-002 --rule DOC-SPC-006 --rule P-DOC-SPC-007` -> `git commit`
  - [x] **WP5: Compliance, Independent Audit & Full Quality Gate**
    - Verification: Independent read-only `research` subagent audit against `fw_spec_completeness_audit.md` and `P-DOC-SPC-007` + `poetry run python run_qa.py` (Full monolithic QA gate) -> final atomic commit
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :---: | :---: | :--- |
  | `rules/compliance/spec/surface_ownership_rule.py` | Source (NEW) | 0 | ~160 | Keep (Green Zone <= 500) |
  | `tests/tools/compliance_rules/test_surface_ownership_rule.py` | Test (NEW) | 0 | ~180 | Keep (Green Zone <= 500) |
  | `docs/product/specs/fw/FW-TESTING.md` | Spec (NEW) | 0 | ~140 | Keep |
  | `docs/product/specs/fw/surface_ownership.yaml` | Config (NEW) | 0 | ~40 | Keep |
  | `docs/product/specs/fw/FW-ENGINE-BOOTSTRAP.md` | Spec | 105 | +45 | Keep |
  | `docs/product/specs/fw/FW-UI-HUD.md` | Spec | 94 | +25 | Keep |
  | `docs/product/specs/fw/FW-NARRATIVE-CUTSCENES.md` | Spec | 99 | +20 | Keep |
  | `docs/product/specs/fw/FW-SCENE-RENDERING.md` | Spec | 106 | +30 | Keep |
  | `docs/product/specs/fw/FW-INTERACTION-INVENTORY.md` | Spec | 110 | +15 | Keep |
  | `docs/product/specs/fw/FW-SAVEGAME.md` | Spec | 81 | +10 | Keep |
  | `docs/product/specs/fw/FW-I18N.md` | Spec | 78 | +10 | Keep |
  | `docs/product/specs/fw/FW-LPC-CLI.md` | Spec | 50 | +10 | Keep |
  | `docs/product/usecases/fw/e2e_coverage.yaml` | Config | 547 | +90 | Keep (YAML SSOT manifest) |
  | `README.md` | Docs | 35 | ~0 | Keep |
  | `.agents/AGENTS.md` | Docs | 243 | ~0 | Keep |
- **ADR Reference:** None required (extends existing `ase-compliance` `ProjectRule` and `docs/product/specs/` governance architecture).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](../../guidelines/spec.md).
*(If deviations were necessary, document them here explicitly with justification)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Anti-Drift Compliance Rule (`P-DOC-SPC-007`) & Surface Ownership SSOT**
  - [NEW] [surface_ownership_rule.py](file:///c:/ieu/projects/pointAndClick/rules/compliance/spec/surface_ownership_rule.py)
  - [NEW] [surface_ownership.yaml](file:///c:/ieu/projects/pointAndClick/docs/product/specs/fw/surface_ownership.yaml)
  - [MODIFY] [spec.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/spec.md)
- [x] **Component: `FW-TESTING` Specification & Test Traceability**
  - [NEW] [FW-TESTING.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/fw/FW-TESTING.md)
  - [MODIFY] [surface_ownership.yaml](file:///c:/ieu/projects/pointAndClick/docs/product/specs/fw/surface_ownership.yaml)
- [x] **Component: Existing `FW-*` Spec Remediation (13 Gaps Across 8 Specs)**
  - [MODIFY] `docs/product/specs/fw/FW-ENGINE-BOOTSTRAP.md`, `FW-UI-HUD.md`, `FW-NARRATIVE-CUTSCENES.md`, `FW-SCENE-RENDERING.md`, `FW-INTERACTION-INVENTORY.md`, `FW-SAVEGAME.md`, `FW-I18N.md`, `FW-LPC-CLI.md`
- [x] **Component: E2E Coverage SSOT, Overviews, Guidelines & Stale Doc Cleanup**
  - [MODIFY] [e2e_coverage.yaml](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/fw/e2e_coverage.yaml)
  - [MODIFY] [fw/README.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/fw/README.md), [specs/README.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/README.md)
  - [MODIFY] [README.md](file:///c:/ieu/projects/pointAndClick/README.md), [AGENTS.md](file:///c:/ieu/projects/pointAndClick/.agents/AGENTS.md)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] [test_surface_ownership_rule.py](file:///c:/ieu/projects/pointAndClick/tests/tools/compliance_rules/test_surface_ownership_rule.py)
  - [MODIFY] `tests/functional/unit/pacframework/testing/test_*.py` (7 test modules annotated with `@pytest.mark.feature` / `@pytest.mark.constraint` for `F-FW-TESTING-001..004`)
  - [MODIFY] 15 mirrored unit test modules under `tests/functional/unit/pacframework/` and `tests/functional/unit/paccli/` annotated with `@pytest.mark.feature` / `@pytest.mark.constraint` for all 13 remediated gaps

### 3. Execution Log / Notes
- **WP1:** Implemented `FrameworkSurfaceOwnershipRule` (`P-DOC-SPC-007`) in `rules/compliance/spec/surface_ownership_rule.py`, SSOT manifest `docs/product/specs/fw/surface_ownership.yaml`, and 6 isolated unit tests in `tests/tools/compliance_rules/test_surface_ownership_rule.py`. Regenerated `docs/engineering/guidelines/spec.md`. All 6 tests, Ruff, Pyright, `DOC-GDL-001`, and `P-DOC-SPC-007` pass. (Temporarily mapped `src/pacframework/testing: [FW-I18N]` until `FW-TESTING.md` is authored in WP2.)
- **WP2:** Authored `docs/product/specs/fw/FW-TESTING.md` (`F-FW-TESTING-001..004`, 13 constraints, synced 5-char hashes), updated `surface_ownership.yaml` (`src/pacframework/testing: [FW-TESTING, FW-I18N]`), and linked `@pytest.mark.feature`/`@pytest.mark.constraint` markers across all 7 unit test modules under `tests/functional/unit/pacframework/testing/`. 53 tests passed.
- **WP3:** Remediated all 13 audit gaps/drift items across 8 existing `FW-*` specs (3 new features + 20 new/updated constraints with synced 5-char hashes) and linked `@pytest.mark.feature`/`@pytest.mark.constraint` markers across 15 unit test modules. 85 targeted tests passed.
- **WP4:** Normalized `FW-TESTING` constraint IDs to 3-digit format (`-C-001`..`-C-004`), registered all 32 new `FW-*` constraints in `docs/product/usecases/fw/e2e_coverage.yaml` (0 uncovered items, 0 drift), regenerated `docs/product/specs/fw/README.md` + `docs/product/specs/README.md` + `docs/engineering/guidelines/*.md`, and removed all stale `data/schemas/` references from `README.md` and `.agents/AGENTS.md`.
- **WP5 (Independent Audit):** Read-only `research` subagent (`1e00acc8-ba75-448e-aad6-b08d3bfe5a37`) audited all deliverables against `TASK-307` Section I and `fw_spec_completeness_audit.md` — Verdict: **PASS** (0 blocking defects; also cleaned up stale `src/pacframework/cli/main.py` link in `.agents/AGENTS.md` to `src/paccli/main.py`).

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** Targeted unit tests (6 compliance rule tests + 53 `pacframework.testing` tests + 85 remediated spec marker tests) + full suite via `poetry run python run_qa.py`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Modified skill, rule, or governance script verified via test or dry-run
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (88.65s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.28s)
  [PASS]  Ruff Lint Check (Framework) (0.29s)
  [PASS]  Pyright Type Check (Framework) (41.26s)
  [PASS]  ASE Static Compliance Check (43.29s)
  [PASS]  Pytest Functional (Framework) (53.51s)
  [PASS]  Pytest E2E (Scene Designer) (16.75s)
  [PASS]  Pytest E2E (Framework) (12.00s)
  [PASS]  Pytest Tools (49.74s)
  [PASS]  Pytest Repository Scripts (15.93s)
  [PASS]  Pytest Agent Skills (67.73s)
  [PASS]  Ruff Format Check (Demo Game) (0.23s)
  [PASS]  Ruff Lint Check (Demo Game) (0.21s)
  [PASS]  Pyright Type Check (Demo Game) (6.95s)
  [PASS]  Pytest Functional (Demo Game) (16.79s)
  [PASS]  Pytest Compliance (Demo Game) (12.44s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 6 user turns / 88 agent steps
- **Phases (Tools & Turns):** Prep: 37 tools (3 user turns) | Impl: 144 tools (3 user turns)
- **Orientation Overhead:** Impl Orient: 11 calls (before first code edit) | Prep Orient: 37 calls
- **Total Tool Invocations:** 181
- **Top Tools:** `edit_file`: 73 (40.3%), `read_file`: 37 (20.4%), `run_command`: 35 (19.3%), `update_focus`: 13 (7.2%), `update_steps`: 7 (3.9%)
- **Code Churn:** +363 / -129 lines (Net: +234, Total: 492 across 39 files)
- **Read-to-Write Ratio:** 3.80 | **AST-to-View Ratio:** 0.14 | **Targeted Inspection Ratio:** 0.16

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file re-editing detected (17 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- When authoring new `docs/product/specs/` documents, always use 3-digit constraint IDs (`-C-001`..`-C-00N`) rather than 2-digit IDs (`-C-01`) so `e2e_coverage.py` discovers all constraints cleanly alongside `P-DOC-SPC-003`.
- Isolated unit tests for `ase_compliance` `ProjectRule` subclasses must instantiate `ProjectContext(workspace_root=..., all_files=[])`.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-307-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

