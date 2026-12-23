---
id: TASK-317
title: Include tools in Ruff QA checks and orientation file classification
type: task
status: validating
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-317: Include tools in Ruff QA checks and orientation file classification."
tags: [task, harness_optimization]
---

# TASK-317: Include tools in Ruff QA checks and orientation file classification

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:**
  - Trigger Retrospective: [TASK-316](../archive/TASK-316-decompose-transcriptanalyzer-and-fix-batched-edit-file-churn-counting.md)
  - Active Guidelines: [architecture.md](../../guidelines/architecture.md), [code.md](../../guidelines/code.md) (`CDE-PYT-018`), [tests.md](../../guidelines/tests.md) (`CDE-TST-011`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `8a3cf584-89b9-41cf-8d33-d589fdd49339`
  - **Implementation Conversation ID:** `c3e7c155-1d4c-4203-b1a3-d66c985c69ae`
  - **Retrospective Conversation ID:** `c3e7c155-1d4c-4203-b1a3-d66c985c69ae`
  - **Design & Thought Log:** [TASK-317-thoughts.md](../../../scratch/TASK-317-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-317-preparation-logs.zip](./TASK-317-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-317-logs.zip](./TASK-317-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-317-retro-logs.zip](./TASK-317-retro-logs.zip) (Optional)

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
Extend `run_qa.py` (`tools/runqa/runner.py`) to include `tools/` in both Ruff formatting and Ruff linting checks (resolving or scoping the 236 pre-existing Ruff violations across `tools/`), and include `tools/` in `is_source_or_test_file()` (`tools/task_efficiency/parsers/tool_extractors.py`) so `HARNESS_OPTIMIZATION` tasks accurately terminate `impl_orientation_calls` on the first tooling edit.

### 2. Functional & Technical Acceptance Criteria
- [x] `is_source_or_test_file()` returns `True` for paths under `tools/` (e.g. `tools/runqa/runner.py`, `c:/.../tools/task_efficiency/parsers/event_stream.py`) while preserving exact behavior for `src/`, `tests/`, `demo_game/src/`, `demo_game/tests/`, and non-code paths (`docs/`, `README.md`).
- [x] `poetry run ruff check tools/` and `poetry run ruff format --check tools/` exit with code `0` and `0` errors across all Python modules in `tools/`.
- [x] `pyproject.toml` includes `"tools"` in `[tool.ruff].src` and declares narrow `E501` per-file ignores solely for embedded HTML/JS/CSS template-string modules (`tools/task_efficiency/dashboard/{scripts,sections,chart_scripts,styles}.py`, `tools/arch_graph/html_templates.py`).
- [x] `tools/runqa/runner.py` includes `"tools/"` in both `Ruff Format Check (Framework)` and `Ruff Lint Check (Framework)` commands so both `run_qa.py --preflight` and full `run_qa.py` enforce Ruff on `tools/`.
- [x] Unit tests in `tests/tools/task_efficiency/test_phases.py` and `tests/tools/runqa/test_runner.py` verify `tools/` classification and `run_qa.py` Ruff command targets, and all existing `tests/tools/` suites pass with zero regressions.

### 3. Architecture & Design Specification (The "Design-Freeze")
<!-- 
Architecture and design decisions must be clarified during the review phase. 
This prevents the agent or developer from making ad-hoc structural decisions during implementation.
If a decision affects the global architecture, write an ADR first or update the global Guidelines.
-->
#### Target Friction / Governance Scope
- **Source / Trigger:** `TASK-316` retrospective revealed two harness gaps: (1) `tools/runqa/runner.py` only passes `src/ tests/` to Ruff, allowing 7 complexity/nesting errors in `tools/task_efficiency/parsers/event_stream.py` to pass `--preflight` until caught by the WP3 independent audit (baseline: 236 pre-existing Ruff lint errors across `tools/`, 0 format errors); (2) `is_source_or_test_file()` excludes `tools/`, causing `impl_orientation_calls` to over-count on `HARNESS_OPTIMIZATION` tasks until the first `tests/` edit.
- **Affected Skills / Scripts / Rules:** `tools/runqa/runner.py`, `tools/task_efficiency/parsers/tool_extractors.py`, `tools/` (Ruff lint remediation), `tests/tools/task_efficiency/test_phases.py`.

- **Data Model Changes:** None.
- **Interface & API Changes:**
  - `tools/task_efficiency/parsers/tool_extractors.py`:
    - `is_source_or_test_file(*, path: str) -> bool`: add `"tools/"` to the recognized code directory prefixes `("src/", "tests/", "tools/", "demo_game/src/", "demo_game/tests/")`.
  - `tools/runqa/runner.py`:
    - `Ruff Format Check (Framework)`: `[sys.executable, "-m", "ruff", "format", "--check", "src/", "tests/", "tools/"]`
    - `Ruff Lint Check (Framework)`: `[sys.executable, "-m", "ruff", "check", "src/", "tests/", "tools/"]`
  - `pyproject.toml`:
    - `[tool.ruff]`: `src = ["src", "tests", "tools"]`
    - `[tool.ruff.lint.per-file-ignores]`: add `E501` exemption exclusively for embedded HTML/JS/CSS template modules (`tools/task_efficiency/dashboard/scripts.py`, `sections.py`, `chart_scripts.py`, `styles.py`, `tools/arch_graph/html_templates.py`).
  - Internal `PLR0917` fixes in `tools/`: enforce keyword-only `*` on internal helpers where flagged and update any internal/test call sites cleanly (no compatibility shims).
- **Design Decisions & Patterns:**
  - Fix all real Python Ruff violations (`E501`, `PLR0917`, `C901`, `PLR0912`, `PLR0915`, `PLR1702`, `SIM*`, `RUF*`, `W291`) via targeted helper extraction and clean formatting rather than broad rule suppression; use `per-file-ignores` strictly for inline HTML/JS/CSS template literals.
- **Declarative Overrides & Behavior Suppression:** None.
- **Target Files & Work Packages:**
  - [x] **WP1: Orientation File Classification (`tools/`) & Ruff Configuration**
    - Source: `tools/task_efficiency/parsers/tool_extractors.py`, `pyproject.toml`
    - Tests: `tests/tools/task_efficiency/test_phases.py`
    - Gate: `poetry run pytest tests/tools/task_efficiency/ -q` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: Remediate Ruff Lint Violations in `tools/ase_compliance/`**
    - Source: `tools/ase_compliance/builtin_rules/` (`code/shims.py`, `code/python_rules.py`, `code/tool_config.py`, `code/signature_rules.py`, `code/keyword_only.py`, `code/line_endings.py`, `code/naming_rules.py`, `code/packaging.py`, `code/ui_complexity.py`, `docs/guideline_freshness.py`, `docs/doc_rules.py`, `docs/frontmatter.py`, `docs/yaml_rules.py`, `docs/markdown_rules.py`, `tests/test_hygiene.py`, `tests/test_assertion_rules.py`, `tests/test_isolation.py`, `tests/test_rules.py`, `tests/test_structure.py`) and `tools/ase_compliance/governance/` (`spec/e2e_coverage.py`, `task/validator.py`, `task/archive_checks.py`)
    - Tests: `tests/tools/ase_compliance/` (verify zero regressions; adapt any call sites for keyword-only `*` fixes)
    - Gate: `poetry run ruff check tools/ase_compliance/` + `poetry run pytest tests/tools/ase_compliance/ -q` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: Remediate Remaining `tools/` Ruff Violations & Enable `tools/` in `run_qa.py`**
    - Source: `tools/docstring_judge/cache.py`, `tools/indexing/` (`ast_common.py`, `code_index.py`, `module_map.py`, `__init__.py`, `__main__.py`), `tools/arch_graph/` (`extractor.py`, `dependency_graph.py`, `interactive_graph.py`, `__init__.py`), `tools/ast_mcp/tools.py`, `tools/task_efficiency/` (`dashboard/builder.py`, `dashboard/__main__.py`, `parsers/telemetry.py`), `tools/runqa/` (`parsers.py`, `cli.py`, `runner.py`)
    - Tests: `tests/tools/runqa/test_runner.py` (assert `tools/` included in Ruff Format & Ruff Lint `CheckSpec`), regression run on `tests/tools/`
    - Gate: `poetry run ruff check tools/` + `poetry run ruff format --check tools/` + `poetry run pytest tests/tools/ -q` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP4: Compliance, Independent Audit & Full Quality Gate**
    - Verification: Independent read-only `research` subagent audit (`HRN-TSK-001`) + `poetry run python run_qa.py` -> final atomic commit
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `pyproject.toml` | Config | 292 | +6 | Keep (~298 LOC, green zone) |
  | `tools/runqa/runner.py` | Source | 322 | +0 | Keep (~322 LOC, green zone) |
  | `tools/runqa/parsers.py` | Source | 266 | +5 | Keep (~271 LOC, green zone) |
  | `tools/runqa/cli.py` | Source | 173 | +2 | Keep (~175 LOC, green zone) |
  | `tools/task_efficiency/parsers/tool_extractors.py` | Source | 216 | +0 | Keep (~216 LOC, green zone) |
  | `tools/task_efficiency/parsers/telemetry.py` | Source | 294 | +0 | Keep (~294 LOC, green zone) |
  | `tools/task_efficiency/dashboard/builder.py` | Source | 300 | +5 | Keep (~305 LOC, green zone) |
  | `tools/docstring_judge/cache.py` | Source | 255 | +10 | Keep (~265 LOC, green zone) |
  | `tools/indexing/code_index.py` | Source | 229 | +5 | Keep (~234 LOC, green zone) |
  | `tools/ase_compliance/builtin_rules/code/shims.py` | Source | 237 | +25 | Keep (~262 LOC, green zone) |
  | `tools/ase_compliance/builtin_rules/code/python_rules.py` | Source | 497 | +15 | Cohesive rule module (~512 LOC, soft advisory zone) |
  | `tools/ase_compliance/builtin_rules/code/tool_config.py` | Source | 229 | +10 | Keep (~239 LOC, green zone) |
  | `tools/ase_compliance/builtin_rules/tests/test_hygiene.py` | Source | 198 | +10 | Keep (~208 LOC, green zone) |
  | `tools/ase_compliance/governance/spec/e2e_coverage.py` | Source | 561 | +5 | Cohesive governance module (~566 LOC, soft advisory zone) |
  | `tools/ase_compliance/governance/task/validator.py` | Source | 467 | +10 | Keep (~477 LOC, green zone) |
  | `tests/tools/task_efficiency/test_phases.py` | Test | 184 | +5 | Keep (~189 LOC, green zone) |
  | `tests/tools/runqa/test_runner.py` | Test | 74 | +20 | Keep (~94 LOC, green zone) |
- **ADR Reference:** None (internal QA and tooling lint enforcement).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code.md).
*(If deviations were necessary, document them here explicitly with justification)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **WP1: Orientation File Classification & Ruff Config**
  - [MODIFY] [tool_extractors.py](file:///c:/ieu/projects/pointAndClick/tools/task_efficiency/parsers/tool_extractors.py) — added `"tools/"` to `is_source_or_test_file()`.
  - [MODIFY] [pyproject.toml](file:///c:/ieu/projects/pointAndClick/pyproject.toml) — added `"tools"` to `[tool.ruff].src` and narrow `E501` per-file ignores for embedded HTML/JS/CSS template modules.
- [x] **WP2: `tools/ase_compliance/` Ruff Remediation (72 violations -> 0)**
  - [MODIFY] `tools/ase_compliance/builtin_rules/code/` (`keyword_only.py`, `line_endings.py`, `naming_rules.py`, `packaging.py`, `python_rules.py`, `shims.py`, `signature_rules.py`, `tool_config.py`, `ui_complexity.py`) — refactored `_ShimsAndHandlersVisitor` to keyword-only AST traversal, extracted `_valid_open_mode` and `_check_lint_limits`, switched mutable sets to `frozenset`, collapsed nested `if`s, wrapped long lines.
  - [MODIFY] `tools/ase_compliance/builtin_rules/docs/` (`doc_rules.py`, `frontmatter.py`, `guideline_freshness.py`, `markdown_rules.py`, `yaml_rules.py`) — enforced keyword-only `parse_frontmatter(*, content)`, simplified boolean returns, wrapped long lines.
  - [MODIFY] `tools/ase_compliance/builtin_rules/tests/` (`test_assertion_rules.py`, `test_hygiene.py`, `test_isolation.py`, `test_rules.py`, `test_structure.py`) — collapsed nested `if`s and wrapped long lines.
  - [MODIFY] `tools/ase_compliance/governance/` (`spec/e2e_coverage.py`, `task/archive_checks.py`, `task/validator.py`) — extracted `_parse_manifest_bucket_entries`, `_validate_manifest_and_markers`, `_validate_archive_feature_implementation`, `_validate_ready_feature_implementation`; enforced keyword-only `main(*, argv)`.
- [x] **WP3: Remaining `tools/` Ruff Remediation & `run_qa.py` Enforcement**
  - [MODIFY] `tools/arch_graph/` (`__init__.py`, `dependency_graph.py`, `extractor.py`, `html_templates.py`, `interactive_graph.py`) — extracted `_extract_file_imports` and `_resolve_edges`, switched to `enumerate()`, stripped trailing whitespace, added `# ruff: ignore[PLR0917]` for PEP 562 `__getattr__`.
  - [MODIFY] `tools/ast_mcp/tools.py` — wrapped long description string.
  - [MODIFY] `tools/docstring_judge/cache.py` — enforced keyword-only `*` on internal and public helpers.
  - [MODIFY] `tools/indexing/` (`__init__.py`, `__main__.py`, `ast_common.py`, `code_index.py`, `module_map.py`) — extracted `_extract_explicit_all`, enforced keyword-only `*` on helpers and `main`, wrapped long line, added `# ruff: ignore[PLR0917]` for PEP 562 `__getattr__`.
  - [MODIFY] `tools/runqa/` (`cli.py`, `parsers.py`, `runner.py`) — extracted `_parse_compliance_failure_line`, enforced keyword-only `main(*, args)`, and added `"tools/"` to both Ruff Format and Ruff Lint `CheckSpec` commands.
  - [MODIFY] `tools/task_efficiency/` (`dashboard/__main__.py`, `dashboard/builder.py`, `parsers/telemetry.py`) — extracted `_record_item_status` and `_parse_spec_document_stats`, switched to `itertools.pairwise()`, enforced keyword-only `main(*, argv)`.
- [x] **WP4: Audit Fix**
  - [MODIFY] [audit_docstrings.py](file:///c:/ieu/projects/pointAndClick/scripts/audit_docstrings.py) — updated `chunk_docstrings(docstrings=...)` (L52) and `hash_docstring(docstring=...)` (L121) call sites for keyword-only signatures.

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests (WP1)**
  - [MODIFY] [test_phases.py](file:///c:/ieu/projects/pointAndClick/tests/tools/task_efficiency/test_phases.py) — added assertions for `tools/` paths in `test_is_source_or_test_file()`.
- [x] **Unit Tests (WP2)**
  - [MODIFY] [test_task_governance.py](file:///c:/ieu/projects/pointAndClick/tests/tools/ase_compliance/test_task_governance.py) — updated `main(argv=...)` call site for keyword-only signature.
- [x] **Unit Tests (WP3)**
  - [MODIFY] [test_docstring_cache.py](file:///c:/ieu/projects/pointAndClick/tests/tools/docstring_judge/test_docstring_cache.py) — updated `normalize_docstring`, `hash_docstring`, and `chunk_docstrings` call sites for keyword-only signatures.
  - [MODIFY] [test_runner.py](file:///c:/ieu/projects/pointAndClick/tests/tools/runqa/test_runner.py) — added `test_build_check_suite_includes_tools_in_ruff_checks()`.

### 3. Execution Log / Notes
- **WP1 Complete:** Updated `is_source_or_test_file()` and `pyproject.toml`. Targeted tests (63/63) and preflight verified. Committed (`098f21e0`).
- **WP2 Complete:** Resolved all 72 Ruff violations across `tools/ase_compliance/` (52 files formatted, 0 lint errors). Targeted tests (114/114) and preflight verified. Committed (`c9ce060d`).
- **WP3 Complete:** Resolved all remaining 37 Ruff violations across `tools/` (107 files formatted, 0 lint errors) and added `"tools/"` to Ruff Format/Lint checks in `tools/runqa/runner.py`. All 332 `tests/tools/` tests and `--preflight` passed. Committed (`54185f68`).
- **WP4 Independent Audit & Resolution:** Independent read-only `research` subagent (`cfc071db-80ee-43cd-90ae-d876f937c8a8`) verified all 4 primary criteria as PASS and identified 1 defect: 2 positional call sites in `scripts/audit_docstrings.py` (L52 `chunk_docstrings`, L121 `hash_docstring`) after `tools/docstring_judge/cache.py` keyword-only changes. Both call sites were updated to keyword-only and verified with `pyright scripts/audit_docstrings.py` (0 errors).

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** Targeted `tests/tools/` (332 passed) + full `run_qa.py` suite (Framework, E2E, Tools, Scripts, Skills, Demo Game) -> all passed.
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py` -> all passed (including `tools/` in Ruff Format & Ruff Lint).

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
  SUMMARY (89.70s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.39s)
  [PASS]  Ruff Lint Check (Framework) (0.36s)
  [PASS]  Pyright Type Check (Framework) (44.14s)
  [PASS]  ASE Static Compliance Check (45.72s)
  [PASS]  Pytest Functional (Framework) (57.04s)
  [PASS]  Pytest E2E (Scene Designer) (17.08s)
  [PASS]  Pytest E2E (Framework) (12.81s)
  [PASS]  Pytest Tools (48.36s)
  [PASS]  Pytest Repository Scripts (14.92s)
  [PASS]  Pytest Agent Skills (49.83s)
  [PASS]  Ruff Format Check (Demo Game) (0.27s)
  [PASS]  Ruff Lint Check (Demo Game) (0.25s)
  [PASS]  Pyright Type Check (Demo Game) (7.46s)
  [PASS]  Pytest Functional (Demo Game) (17.75s)
  [PASS]  Pytest Compliance (Demo Game) (13.87s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 4 user turns / 66 agent steps
- **Phases (Tools & Turns):** Prep: 13 tools (2 user turns) | Impl: 173 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 12 calls (before first code edit) | Prep Orient: 13 calls
- **Total Tool Invocations:** 186
- **Top Tools:** `read_file`: 72 (38.7%), `edit_file`: 59 (31.7%), `run_command`: 19 (10.2%), `call_mcp_tool`: 18 (9.7%), `update_focus`: 11 (5.9%)
- **Code Churn:** +1858 / -1544 lines (Net: +314, Total: 3402 across 48 files)
- **Read-to-Write Ratio:** 1.20 | **AST-to-View Ratio:** 0.25 | **Targeted Inspection Ratio:** 0.26

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `python_rules.py` (4 views): `c:/ieu/projects/pointAndClick/tools/ase_compliance/builtin_rules/code/python_rules.py`
  - `shims.py` (4 views): `c:/ieu/projects/pointAndClick/tools/ase_compliance/builtin_rules/code/shims.py`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (4x on 'python_rules.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'shims.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file re-editing detected (6 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- When converting helper functions in `tools/` to keyword-only signatures (`*`), always query `ast_get_callers` across `scripts/` in addition to `tools/` and `tests/` (and verify with `pyright scripts/`) so repository scripts outside `tools/` are not missed prior to independent audit.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-317-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

