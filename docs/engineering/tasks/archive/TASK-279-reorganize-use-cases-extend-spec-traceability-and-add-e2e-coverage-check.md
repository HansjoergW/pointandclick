---
id: TASK-279
title: Reorganize Use Cases, Extend Spec Traceability, and Add E2E Coverage Check
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-279: Reorganize Use Cases, Extend Spec Traceability, and Add E2E Coverage Check."
tags: [task, harness_optimization]
---

# TASK-279: Reorganize Use Cases, Extend Spec Traceability, and Add E2E Coverage Check

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Specifications: [docs/product/specs/dsn/README.md](../../../product/specs/dsn/README.md) (8 active `DSN-*` specs, 57 Features)
  - Use Case Template: [docs/product/usecases/usecase_template.md](../../../product/usecases/usecase_template.md)
  - Skills: [implement-e2e-test](../../../../.agents/skills/implement-e2e-test/SKILL.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (`GDL-SPEC`, `GDL-PYTHON-PYSIDE6-E2E`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `258afcb9-51e3-420c-93cd-e305affd5bc4`
  - **Implementation Conversation ID:** `258afcb9-51e3-420c-93cd-e305affd5bc4`
  - **Retrospective Conversation ID:** `258afcb9-51e3-420c-93cd-e305affd5bc4`
  - **Design & Thought Log:** [TASK-279-thoughts.md](../../../scratch/TASK-279-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-279-preparation-logs.zip](./TASK-279-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-279-logs.zip](./TASK-279-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-279-retro-logs.zip](./TASK-279-retro-logs.zip) (Optional)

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
Reorganize E2E Use Case documents under `docs/product/usecases/` into context-scoped subdirectories (`dsn/`, mirroring `docs/product/specs/`), standardize `usecase_template.md` with multi-scenario Action-State DSL subsections, align all existing Scene Designer use cases (including documenting the two undocumented E2E test suites), and establish `docs/product/usecases/<ctx>/e2e_coverage.yaml` as the hash-verified Single Source of Truth (SSOT) for Spec-to-E2E coverage (`covered`, `implicit`, `skipped`), backed by an automated E2E Coverage Check (`DOC-SPC-004` + CLI report) so Phase 2 E2E expansion can be driven by an exact gap report.

### 2. Functional & Technical Acceptance Criteria
- [x] All Scene Designer use cases (`UC-DSN-001` through `UC-DSN-007`) reside under `docs/product/usecases/dsn/`, mirroring `docs/product/specs/dsn/`, with `docs/product/usecases/usecase_template.md` retained at the root of `usecases/`.
- [x] `usecase_template.md` supports multiple `### Scenario <X>` Action-State DSL tables for complex multi-flow use cases, keeps frontmatter lean (`test_file` + `test_marker` only; no duplicated spec IDs in UC frontmatter), and documents `e2e_coverage.yaml` as the SSOT for Spec-to-E2E coverage mapping.
- [x] All existing `UC-DSN-001`..`UC-DSN-005` documents are aligned with the updated template (including converting `UC-DSN-003` to multi-scenario Action-State DSL tables).
- [x] Existing E2E tests `test_workspace_lifecycle_e2e.py` (currently `@pytest.mark.usecase("UC-DSN-PROJECT-IO")`) and `test_lpc_sprite_creator_e2e.py` (currently `@pytest.mark.usecase("UC-DSN-001")`) have corresponding `UC-DSN-006` and `UC-DSN-007` documents under `docs/product/usecases/dsn/`, with their stale/wrong markers **replaced** by `@pytest.mark.usecase("UC-DSN-006")` and `@pytest.mark.usecase("UC-DSN-007")`.
- [x] `docs/product/usecases/dsn/e2e_coverage.yaml` is created as the SSOT mapping Spec Features/Constraints (`F-DSN-*`, `F-DSN-*-C-*`) into `covered` (`hash` + `by: [UC-DSN-...]`), `implicit` (`hash` + `by: UC-DSN-...` + non-empty `reason`), and `skipped` (`hash` + non-empty `reason`), with strict schema & contradiction validation (only `covered`/`implicit`/`skipped` top-level keys; no Spec ID in multiple buckets).
- [x] An E2E Coverage Check engine (`tools/ase_compliance/governance/spec/e2e_coverage.py`) compares all `F-*` Features and `F-*-C-*` Constraints (and their 5-char SHA hashes) in `docs/product/specs/<ctx>/` against `docs/product/usecases/<ctx>/e2e_coverage.yaml`, `docs/product/usecases/<ctx>/UC-*.md`, and `@pytest.mark.usecase(...)` markers in `tests/functional/e2e/`.
- [x] Feature status rolls up automatically from constraints (`COVERED`, `PARTIAL`, `IMPLICIT`, `SKIPPED`, `UNCOVERED`): listing a parent Feature ID in `covered` does **not** auto-cover its constraints; Features with no constraints are marked `COVERED` directly when listed.
- [x] Compliance rule `DOC-SPC-004` emits `Severity.ERROR` on `SPEC_HASH_MISMATCH` (spec drift on any `covered`, `implicit`, or `skipped` entry), unknown Spec IDs, invalid `e2e_coverage.yaml` schema/contradictions, unknown `by` UC references, or `status: approved` UCs missing a matching `@pytest.mark.usecase(...)` test (`status: draft` UCs are allowed without tests), and emits **at most 1 compact `Severity.WARNING` advisory summary line per context** (avoiding `run_qa.py` log spam).
- [x] CLI command `poetry run python -m tools.ase_compliance e2e-coverage [--context dsn] [--format text|json] [--only-uncovered]` outputs a clear per-spec coverage summary and uncovered item list.
- [x] `.agents/skills/implement-e2e-test/SKILL.md` and `.agents/skills/create-spec-doc/resources/spec_template.md` are updated to reference `docs/product/usecases/<ctx>/`, and a new `.agents/skills/create-usecase/SKILL.md` skill is provided for authoring context-scoped Use Cases and updating `e2e_coverage.yaml`.
- [x] Generated guideline docs (`docs/engineering/guidelines/spec.md`) are regenerated and pass `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Target Friction / Governance Scope
- **Source / Trigger:** Lack of Spec-to-E2E traceability and coverage visibility across `docs/product/specs/dsn/` (57 Features across 8 specs), flat `docs/product/usecases/` layout, and 2 undocumented E2E test suites (`test_workspace_lifecycle_e2e.py`, `test_lpc_sprite_creator_e2e.py`).
- **Affected Skills / Scripts / Rules:**
  - `docs/product/usecases/usecase_template.md` & `docs/product/usecases/dsn/*`
  - `tools/ase_compliance/governance/spec/e2e_coverage.py` (new)
  - `tools/ase_compliance/builtin_rules/docs/e2e_coverage_rule.py` (new, `DOC-SPC-004`)
  - `tools/ase_compliance/cli.py` (new `e2e-coverage` subcommand)
  - `.agents/skills/create-usecase/SKILL.md` (new), `.agents/skills/implement-e2e-test/SKILL.md`, `.agents/skills/create-spec-doc/resources/spec_template.md`

- **Data Model Changes:**
  - **Use Case YAML Frontmatter (`traceability` — lean, no duplicated spec IDs):**
    ```yaml
    traceability:
      test_file: tests/functional/e2e/pacdesigner/test_e2e_...py
      test_marker: UC-DSN-XXX
    ```
  - **Context Coverage SSOT Manifest (`docs/product/usecases/<ctx>/e2e_coverage.yaml`):**
    ```yaml
    covered:
      F-DSN-CANVAS-001-C-001:
        hash: "a1b2c"
        by: [UC-DSN-001, UC-DSN-004]
    implicit:
      F-DSN-SHELL-001-C-001:
        hash: "d3e4f"
        by: UC-DSN-001
        reason: "Main window and dock layout are bootstrapped in every E2E scenario."
    skipped:
      F-DSN-PROJECT-IO-003-C-002:
        hash: "98abc"
        reason: "Pure YAML flow-style serialization invariant; verified by unit tests."
    ```
  - **Coverage Engine Dataclasses (`e2e_coverage.py`, frozen, keyword-only):**
    - `UseCaseRecord(uc_id, context, status, path, test_file, test_marker)`
    - `CoverageManifestEntry(spec_id, kind, spec_hash, by_ucs, reason)` (`kind` in `covered | implicit | skipped`)
    - `CoverageItemStatus(spec_id, spec_doc, item_type, status, covered_by, reason)` (`status` in `COVERED | PARTIAL | IMPLICIT | SKIPPED | UNCOVERED`)
    - `IntegrityIssue(code, path, message)` (hard errors: `UNKNOWN_SPEC_ID`, `SPEC_HASH_MISMATCH`, `UNKNOWN_UC_ID`, `MISSING_E2E_TEST_MARKER`, `ORPHAN_TEST_MARKER`, `INVALID_COVERAGE_SCHEMA`, `CONFLICTING_COVERAGE_ENTRY`)
    - `E2ECoverageReport(context, items, issues, summary_by_spec)`

- **Interface & API Changes:**
  - `tools/ase_compliance/governance/spec/e2e_coverage.py`:
    - `scan_usecases(*, usecases_dir: Path, context: str | None = None) -> list[UseCaseRecord]`
    - `load_coverage_manifest(*, usecases_dir: Path, context: str) -> tuple[dict[str, CoverageManifestEntry], list[IntegrityIssue]]`
    - `scan_e2e_usecase_markers(*, e2e_tests_dir: Path) -> dict[str, list[Path]]`
    - `compute_e2e_coverage(*, specs_dir: Path, usecases_dir: Path, e2e_tests_dir: Path, context: str | None = None) -> E2ECoverageReport`
    - `format_coverage_report(*, report: E2ECoverageReport, fmt: str = "text", only_uncovered: bool = False) -> str`
  - `tools/ase_compliance/cli.py`:
    - Add `e2e-coverage` subcommand (`--context`, `--format text|json`, `--only-uncovered`).
  - `tools/ase_compliance/builtin_rules/docs/e2e_coverage_rule.py`:
    - `E2ECoverageRule(ProjectRule)` with `rule_id = "DOC-SPC-004"`, category `spec`, stage `qa`. Emits `Severity.ERROR` for each `IntegrityIssue` and at most 1 compact `Severity.WARNING` advisory summary per context when uncovered items exist.

- **Design Decisions & Patterns:**
  - Reuse `scan_specification_items()` from `tools/ase_compliance/governance/spec/drift.py` as the single source of truth for parsing `F-*` Features, `F-*-C-*` Constraints, and their 5-char SHA hashes (no duplicate regex or hashing logic).
  - **SSOT & Hash Drift Protection:** Keep `docs/product/specs/` completely free of E2E-specific annotations and keep `UC-*.md` frontmatter free of duplicated Spec IDs. All Spec-to-E2E mappings (`covered`, `implicit`, `skipped`) live solely in `docs/product/usecases/<ctx>/e2e_coverage.yaml`, and every entry carries `hash: "<5-char>"` verified against `scan_specification_items()` so spec edits immediately trigger `SPEC_HASH_MISMATCH` drift errors (including on `implicit` and `skipped` entries).
  - **Strict Manifest Validation:** Only `covered`, `implicit`, and `skipped` top-level keys are allowed; `covered` requires `hash` + non-empty `by` list of existing `UC-*` IDs; `implicit` requires `hash` + valid `by` UC ID + non-empty `reason`; `skipped` requires `hash` + non-empty `reason`; no Spec ID may appear in more than one bucket.
  - **Roll-up & Status Semantics:** For Features that define constraints, listing the parent Feature ID in `covered` does not auto-cover its constraints; all constraints must be covered or disposed for the Feature to roll up to `COVERED` (otherwise `PARTIAL`). Features without constraints roll up directly to `COVERED` when listed. `@pytest.mark.usecase(...)` linkage is enforced strictly for `status: approved` UCs (`status: draft` UCs may exist before test implementation).
  - Keep Action-State DSL tables as the standard in `usecase_template.md`, allowing multiple `### Scenario <X>` subsections for multi-flow UCs (e.g., `UC-DSN-003`) and intent-level action names.
  - Enforce LF line endings on all generated/modified markdown and YAML files (`LL-IMP-024`).

- **Declarative Overrides & Behavior Suppression:** Not applicable (no runtime game/designer engine overrides).

- **Target Files & Work Packages:**
  - [x] **WP1: Use Case Hierarchy Reorganization, Template & Skills**
    - Docs / Skills:
      - Move `docs/product/usecases/UC-DSN-001..005*.md` -> `docs/product/usecases/dsn/`
      - Update `docs/product/usecases/usecase_template.md`
      - Update `.agents/skills/implement-e2e-test/SKILL.md`
      - Update `.agents/skills/create-spec-doc/resources/spec_template.md`
      - Create `.agents/skills/create-usecase/SKILL.md`
    - Gate: Verify markdown frontmatter & links via `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: Align Existing DSN Use Cases, Document Missing E2E Suites & Author `e2e_coverage.yaml` SSOT**
    - Docs:
      - Update `docs/product/usecases/dsn/UC-DSN-001..005*.md` (convert `UC-DSN-003` to multi-scenario Action-State DSL; keep frontmatter lean)
      - Create `docs/product/usecases/dsn/UC-DSN-006-workspace-lifecycle-and-preview-staging.md`
      - Create `docs/product/usecases/dsn/UC-DSN-007-lpc-sprite-creator-export-and-assignment.md`
      - Create `docs/product/usecases/dsn/e2e_coverage.yaml` (populate hash-verified `covered`, `implicit`, and `skipped` entries for `UC-DSN-001..007`)
    - Tests:
      - Update `tests/functional/e2e/pacdesigner/test_workspace_lifecycle_e2e.py` (replace `@pytest.mark.usecase("UC-DSN-PROJECT-IO")` with `@pytest.mark.usecase("UC-DSN-006")`)
      - Update `tests/functional/e2e/pacdesigner/test_lpc_sprite_creator_e2e.py` (replace `@pytest.mark.usecase("UC-DSN-001")` with `@pytest.mark.usecase("UC-DSN-007")`)
    - Gate: `poetry run pytest tests/functional/e2e/pacdesigner/test_workspace_lifecycle_e2e.py tests/functional/e2e/pacdesigner/test_lpc_sprite_creator_e2e.py -v` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: E2E Coverage Check Engine, CLI, Compliance Rule (`DOC-SPC-004`) & Tests**
    - Source:
      - Create `tools/ase_compliance/governance/spec/e2e_coverage.py`
      - Create `tools/ase_compliance/builtin_rules/docs/e2e_coverage_rule.py`
      - Update `tools/ase_compliance/cli.py` (add `e2e-coverage` subcommand)
      - Regenerate `docs/engineering/guidelines/spec.md`
    - Tests:
      - Create `tests/tools/ase_compliance/test_e2e_coverage.py`
    - Gate: `poetry run pytest tests/tools/ase_compliance/test_e2e_coverage.py tests/tools/ase_compliance/test_registry_uniqueness.py tests/tools/ase_compliance/test_guideline_freshness.py -v` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP4: Full Quality Gate & Baseline `dsn` Coverage Report**
    - Verification: `poetry run python -m tools.ase_compliance e2e-coverage --context dsn` + `poetry run python run_qa.py` -> final atomic commit

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `tools/ase_compliance/governance/spec/e2e_coverage.py` | Source (New) | 0 | ~240 | Keep (green zone) |
  | `tools/ase_compliance/builtin_rules/docs/e2e_coverage_rule.py` | Source (New) | 0 | ~85 | Keep (green zone) |
  | `tools/ase_compliance/cli.py` | Source | 293 | ~35 | Keep (~328 LOC, green zone) |
  | `tests/tools/ase_compliance/test_e2e_coverage.py` | Test (New) | 0 | ~220 | Keep (green zone) |
  | `tests/functional/e2e/pacdesigner/test_workspace_lifecycle_e2e.py` | Test | 63 | ~5 | Keep (~68 LOC, green zone) |
  | `tests/functional/e2e/pacdesigner/test_lpc_sprite_creator_e2e.py` | Test | 88 | ~5 | Keep (~93 LOC, green zone) |
- **ADR Reference:** None (extends existing `tools/ase_compliance/governance/spec/` governance pattern).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](../../guidelines/).
*(Deviation documented in Section II.3: compliance rule ID assigned `DOC-SPC-006` instead of `DOC-SPC-004` to avoid collision with existing `DOC-SPC-004`/`DOC-SPC-005` rules.)*

### 2. Implementation Checklist & Files Changed

#### Source Code & Documentation Changes
- [x] **WP1: Use Case Hierarchy, Template & Skills**
  - [MOVE] `docs/product/usecases/UC-DSN-001..005*.md` -> `docs/product/usecases/dsn/`
  - [MODIFY] `docs/product/usecases/usecase_template.md`
  - [MODIFY] `.agents/skills/implement-e2e-test/SKILL.md`
  - [MODIFY] `.agents/skills/create-spec-doc/resources/spec_template.md`
  - [NEW] `.agents/skills/create-usecase/SKILL.md`
- [x] **WP2: DSN Use Case Alignment & Coverage SSOT**
  - [MODIFY] `docs/product/usecases/dsn/UC-DSN-003-property-inspector-editing-and-component-lifecycle.md`
  - [NEW] `docs/product/usecases/dsn/UC-DSN-006-workspace-lifecycle-and-preview-staging.md`
  - [NEW] `docs/product/usecases/dsn/UC-DSN-007-lpc-sprite-creator-export-and-assignment.md`
  - [NEW] `docs/product/usecases/dsn/e2e_coverage.yaml`
- [x] **WP3: E2E Coverage Engine, CLI, Rule (`DOC-SPC-006`) & Guidelines**
  - [NEW] `tools/ase_compliance/governance/spec/e2e_coverage.py`
  - [NEW] `tools/ase_compliance/builtin_rules/docs/e2e_coverage_rule.py`
  - [MODIFY] `tools/ase_compliance/cli.py`
  - [MODIFY] `docs/engineering/guidelines/spec.md`

#### Test Code Changes (New & Modified Tests)
- [x] **WP2 E2E Marker Fixes**
  - [MODIFY] `tests/functional/e2e/pacdesigner/test_workspace_lifecycle_e2e.py`
  - [MODIFY] `tests/functional/e2e/pacdesigner/test_lpc_sprite_creator_e2e.py`
- [x] **WP3 Unit Tests**
  - [NEW] `tests/tools/ase_compliance/test_e2e_coverage.py`

### 3. Execution Log / Notes
- **WP1:** Moved `UC-DSN-001`..`UC-DSN-005` into `docs/product/usecases/dsn/`, updated `usecase_template.md` for multi-scenario Action-State DSL & `e2e_coverage.yaml` SSOT, updated `implement-e2e-test` and `spec_template.md`, and created `.agents/skills/create-usecase/SKILL.md`. `run_qa.py --preflight` passed (8/8 checks).
- **WP2:** Converted `UC-DSN-003` to multi-scenario Action-State DSL, authored `UC-DSN-006` and `UC-DSN-007`, replaced stale `@pytest.mark.usecase` markers in `test_workspace_lifecycle_e2e.py` and `test_lpc_sprite_creator_e2e.py`, and seeded `docs/product/usecases/dsn/e2e_coverage.yaml` with hash-verified `covered`, `implicit`, and `skipped` entries. Targeted E2E tests (2/2) and `--preflight` (8/8) passed.
- **WP3:** Implemented `e2e_coverage.py`, `E2ECoverageRule`, CLI `e2e-coverage` subcommand, regenerated `docs/engineering/guidelines/spec.md`, and added `test_e2e_coverage.py`. **Rule ID Deviation:** Assigned `DOC-SPC-006` instead of `DOC-SPC-004` because `DOC-SPC-004` (`SpecFeatureDescriptionRule`) and `DOC-SPC-005` (`SpecTestCoverageRule`) are already registered (`DuplicateRuleIdError` guard). Targeted tests (14/14), live `e2e-coverage --context dsn`, and `--preflight` (8/8) passed.
- **Independent Subagent Audit (`f2f68878-d843-4654-9735-de3aa875ffc7`):** Verdict `PASS` (0 blocking defects; verified SSOT schema, hash drift across all 3 buckets, feature/constraint roll-up, `DOC-SPC-006` rule, CLI exit codes, and skill/template consistency).

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/tools/ase_compliance/test_e2e_coverage.py tests/tools/ase_compliance/test_registry_uniqueness.py tests/tools/ase_compliance/test_guideline_freshness.py -v` -> 14 passed
- [x] **Static Code Analysis & Full Suite:** `poetry run python run_qa.py` -> 14/14 checks passed (64.72s)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Modified skill, rule, or governance script verified via test or dry-run
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```bash
========================================================================
  SUMMARY (64.72s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.30s)
  [PASS]  Ruff Lint Check (Framework) (0.27s)
  [PASS]  Pyright Type Check (Framework) (32.90s)
  [PASS]  ASE Static Compliance Check (23.82s)
  [PASS]  Pytest Functional (Framework) (55.00s)
  [PASS]  Pytest E2E (Scene Designer) (4.81s)
  [PASS]  Pytest Tools (29.15s)
  [PASS]  Pytest Repository Scripts (15.16s)
  [PASS]  Pytest Agent Skills (62.55s)
  [PASS]  Ruff Format Check (Demo Game) (0.25s)
  [PASS]  Ruff Lint Check (Demo Game) (0.22s)
  [PASS]  Pyright Type Check (Demo Game) (7.35s)
  [PASS]  Pytest Functional (Demo Game) (16.50s)
  [PASS]  Pytest Compliance (Demo Game) (9.88s)
========================================================================
  All checks passed!

E2E Coverage Report (context: dsn)
========================================================================
Spec Document              | Features (Cov/Part/Imp/Skip/Unc) | Constraints (Cov/Imp/Skip/Unc)
------------------------------------------------------------------------
DSN-CANVAS                 | 1/4/0/0/11 (of 16)               | 9/0/0/91 (of 100)
DSN-COMMAND-UNDO           | 1/0/0/0/3 (of 4)                 | 2/0/0/6 (of 8)
DSN-HIERARCHY              | 0/1/0/0/4 (of 5)                 | 1/0/0/27 (of 28)
DSN-INSPECTOR              | 0/3/0/0/10 (of 13)               | 5/0/0/40 (of 45)
DSN-LPC-SPRITE-CREATOR     | 0/2/0/0/3 (of 5)                 | 2/0/0/12 (of 14)
DSN-PREVIEW-RUNNER         | 0/0/0/0/5 (of 5)                 | 0/0/0/11 (of 11)
DSN-PROJECT-IO             | 0/3/0/0/3 (of 6)                 | 3/0/1/20 (of 24)
DSN-SHELL                  | 0/0/1/0/2 (of 3)                 | 0/1/0/11 (of 12)
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 11 user turns / 80 agent steps
- **Phases (Tools & Turns):** Prep: 81 tools (9 user turns) | Impl: 96 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 28 calls (before first code edit) | Prep Orient: 81 calls
- **Total Tool Invocations:** 177
- **Top Tools:** `edit_file`: 46 (26.0%), `run_command`: 36 (20.3%), `read_file`: 35 (19.8%), `update_focus`: 22 (12.4%), `call_mcp_tool`: 19 (10.7%)
- **Code Churn:** +888 / -335 lines (Net: +553, Total: 1223 across 16 files)
- **Read-to-Write Ratio:** 1.70 | **AST-to-View Ratio:** 0.54 | **Targeted Inspection Ratio:** 0.57

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (28 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json', 'test_index.json', or MCP tools to map symbols and tests rapidly.
- 💡 Frequent file re-editing detected (6 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (35 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- Run `poetry run python -m tools.ase_compliance list-rules --category <cat>` during task planning/review before choosing a new compliance rule ID so built-in (`tools/ase_compliance/builtin_rules/`) and custom (`rules/compliance/`) rule IDs never collide (`DuplicateRuleIdError`).


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-279-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

