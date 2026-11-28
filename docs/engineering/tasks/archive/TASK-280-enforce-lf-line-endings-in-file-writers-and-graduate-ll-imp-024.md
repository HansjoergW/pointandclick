---
id: TASK-280
title: Enforce LF Line Endings in File Writers and Graduate LL-IMP-024
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-280: Enforce LF Line Endings in File Writers and Graduate LL-IMP-024."
tags: [task, harness_optimization]
---

# TASK-280: Enforce LF Line Endings in File Writers and Graduate LL-IMP-024

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Lesson Learned: [docs/engineering/lessons_learned.md](../../lessons_learned.md) (`LL-IMP-024`, Count: 4, `[ESCALATE]`)
  - Git Config: [.gitattributes](../../../../.gitattributes)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `258afcb9-51e3-420c-93cd-e305affd5bc4`
  - **Implementation Conversation ID:** `258afcb9-51e3-420c-93cd-e305affd5bc4`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-280-thoughts.md](../../../scratch/TASK-280-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-280-preparation-logs.zip](./TASK-280-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-280-logs.zip](./TASK-280-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-280-retro-logs.zip](./TASK-280-retro-logs.zip) (Optional)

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
Graduate recurring lesson `LL-IMP-024` (4 occurrences, `[ESCALATE]`) by eliminating CRLF writes on Windows at the source: add a root `.editorconfig` enforcing `end_of_line = lf`, introduce a static AST compliance rule in `tools/ase_compliance` requiring explicit `newline="\n"` on `Path.write_text(...)` and text-mode `open(..., "w"/"a")` calls across `tools/`, `scripts/`, and `.agents/`, fix existing non-compliant file writers (e.g., `create_task.py`, `finalize_*.py`), and graduate `LL-IMP-024` in `docs/engineering/lessons_learned.md`.

### 2. Functional & Technical Acceptance Criteria
- [x] Root `.editorconfig` is created enforcing `end_of_line = lf`, `charset = utf-8`, and `insert_final_newline = true` for repository text files (`*.py`, `*.md`, `*.yaml`, `*.yml`, `*.json`, `*.toml`, `*.ink`, `*.sh`).
- [x] Built-in compliance rule `CDE-PYT-022` (`ExplicitLfLineEndingRule` in `tools/ase_compliance/builtin_rules/code/line_endings.py`) scans all Python modules under `tools/`, `scripts/`, and `.agents/` and flags:
  - Any `*.write_text(...)` call missing `newline="\n"` (or passing a non-LF value like `"\r\n"`).
  - Any text-mode `open(..., mode)` / `*.open(..., mode)` write/append call (`w`, `a`, `x` without `b`) missing `newline="\n"` (allowing `newline=""` for `csv` writers).
- [x] All 22 existing non-compliant text file write call sites across 18 files in `.agents/`, `scripts/`, and `tools/` are updated to pass `newline="\n"`.
- [x] Unit tests in `tests/tools/ase_compliance/test_line_endings_rule.py` verify pass/fail detection for `write_text()`, text-mode `open()`, binary-mode `open("wb")` exemption, read-mode `open("r")` exemption, and `csv` `newline=""` exemption.
- [x] Generated guideline documentation (`docs/engineering/guidelines/code.md`) is regenerated to include `CDE-PYT-022` (`DOC-GDL-001`).
- [x] `LL-IMP-024` in `docs/engineering/lessons_learned.md` is graduated (`[GRADUATED]`) referencing `CDE-PYT-022`.
- [x] Full QA gate (`poetry run python run_qa.py`) passes with zero `CDE-PYT-022` violations and zero `DuplicateRuleIdError` collisions.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Target Friction / Governance Scope
- **Source / Trigger:** `LL-IMP-024` (Enforce LF Line Endings in File Generators on Windows — Count 5, `[ESCALATE]`). Although `.gitattributes` enforces `eol=lf` at Git commit/checkout time, Python's `Path.write_text()` and `open(..., "w")` still write CRLF to the working tree on Windows unless `newline="\n"` is passed.
- **Affected Skills / Scripts / Rules:**
  - Root `.editorconfig` (new)
  - `tools/ase_compliance/builtin_rules/code/line_endings.py` (new, `CDE-PYT-022` — verified collision-free via `ase_compliance list-rules --category code`)
  - 18 existing script/tool files across `.agents/skills/*/scripts/`, `scripts/`, and `tools/` (22 call sites total)
  - `docs/engineering/guidelines/code.md` (regenerated) and `docs/engineering/lessons_learned.md` (`LL-IMP-024` graduated)

- **Data Model Changes:** None.
- **Interface & API Changes:**
  - `tools/ase_compliance/builtin_rules/code/line_endings.py`:
    - `class ExplicitLfLineEndingRule(ProjectRule)`:
      - `metadata.id = "CDE-PYT-022"`, `category = "code"`, `default_severity = Severity.ERROR`, `stages = (LifecycleStage.QA,)`
      - `check_project(self, *, context: ProjectContext) -> list[Violation]`
      - Private AST helper `_inspect_python_file(*, py_file: Path) -> list[Violation]`
- **Design Decisions & Patterns:**
  - Implement as a dedicated module `tools/ase_compliance/builtin_rules/code/line_endings.py` rather than appending to `python_rules.py` (which is already at 497 LOC, near the 500 LOC advisory boundary).
  - Use `ProjectRule` (scanning `context.workspace_root / d` for `d in ("tools", "scripts", ".agents")`) so dot-directories like `.agents/skills/*/scripts/` are guaranteed to be inspected deterministically regardless of default `ASTFileRule` file filters.
  - Accept `newline="\n"` on `write_text()`, and `newline="\n"` or `newline=""` (standard `csv.writer` convention) on text-mode `open()`. Ignore binary modes (`"wb"`, `"ab"`, `"xb"`) and read-only modes (`"r"`, omitted mode).
- **Declarative Overrides & Behavior Suppression:** Not applicable.
- **Target Files & Work Packages:**
  - [x] **WP1: Rule `CDE-PYT-022`, `.editorconfig` & Unit Tests (Rule-First)**
    - Source:
      - Create `.editorconfig`
      - Create `tools/ase_compliance/builtin_rules/code/line_endings.py`
      - Regenerate `docs/engineering/guidelines/code.md`
    - Tests:
      - Create `tests/tools/ase_compliance/test_line_endings_rule.py`
    - Gate: `poetry run pytest tests/tools/ase_compliance/test_line_endings_rule.py tests/tools/ase_compliance/test_registry_uniqueness.py tests/tools/ase_compliance/test_guideline_freshness.py -v` -> `git commit`
  - [x] **WP2: Fix All 22 Non-LF Call Sites Across 18 Files & Graduate `LL-IMP-024`**
    - Source / Scripts (add `newline="\n"`):
      - `.agents/skills/finalize-preparation-task/scripts/finalize_preparation.py` (1)
      - `.agents/skills/finalize-retro/scripts/finalize_retro.py` (1)
      - `.agents/skills/finalize-spec-session/scripts/finalize_spec_session.py` (1)
      - `.agents/skills/finalize-task/scripts/finalize_task.py` (2)
      - `.agents/skills/lpcg-builder/scripts/build_lpc_character.py` (1)
      - `.agents/skills/manage-lessons-learned/scripts/manage_lessons.py` (3)
      - `scripts/build_player_spritesheet.py` (1), `scripts/generate_changelog.py` (1), `scripts/generate_compliance_report.py` (1), `scripts/generate_traceability_audit.py` (2), `scripts/loop_detector.py` (1), `scripts/migrate_docs_frontmatter.py` (1)
      - `tools/arch_graph/dependency_graph.py` (1), `tools/arch_graph/interactive_graph.py` (1), `tools/docstring_judge/cache.py` (1), `tools/task_efficiency/cli.py` (1), `tools/task_efficiency/dashboard/builder.py` (1), `tools/task_efficiency/db.py` (1)
    - Docs:
      - Update `docs/engineering/lessons_learned.md` (graduate `LL-IMP-024` -> `CDE-PYT-022`)
    - Gate: `poetry run python -m tools.ase_compliance check --stage qa --rule CDE-PYT-022` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: Independent Subagent Audit & Full Quality Gate**
    - Verification: Read-only `research` subagent audit (`HRN-TSK-001`) + `poetry run python run_qa.py` -> final atomic commit

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `tools/ase_compliance/builtin_rules/code/line_endings.py` | Source (New) | 0 | ~110 | Keep (green zone; avoids pushing `python_rules.py` over 500 LOC) |
  | `tests/tools/ase_compliance/test_line_endings_rule.py` | Test (New) | 0 | ~120 | Keep (green zone) |
  | `.agents/skills/finalize-task/scripts/finalize_task.py` | Script | 517 | 0 (in-place kwarg) | Keep (advisory zone, 0 net lines added) |
  | `.agents/skills/manage-lessons-learned/scripts/manage_lessons.py` | Script | 341 | 0 (in-place kwarg) | Keep (green zone) |
  | `tools/task_efficiency/dashboard/builder.py` | Source | 206 | 0 (in-place kwarg) | Keep (green zone) |
- **ADR Reference:** None (graduates `LL-IMP-024` into existing `tools/ase_compliance` rule architecture).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](../../guidelines/).
*(If deviations were necessary, document them here explicitly with justification)*

### 2. Implementation Checklist & Files Changed

#### Source Code & Documentation Changes
- [x] **WP1: `.editorconfig`, `CDE-PYT-022` Rule & Guidelines**
  - [NEW] `.editorconfig`
  - [NEW] `tools/ase_compliance/builtin_rules/code/line_endings.py`
  - [MODIFY] `docs/engineering/guidelines/code.md`
- [x] **WP2: LF Line Ending Fixes & Lesson Graduation**
  - [MODIFY] `.gitattributes` (added `.editorconfig text eol=lf`)
  - [MODIFY] 18 script/tool files across `.agents/`, `scripts/`, `tools/` (22 call sites updated with `newline="\n"`)
  - [MODIFY] `docs/engineering/lessons_learned.md` (`LL-IMP-024` graduated to `CDE-PYT-022`)

#### Test Code Changes (New & Modified Tests)
- [x] **WP1 Unit Tests**
  - [NEW] `tests/tools/ase_compliance/test_line_endings_rule.py`

### 3. Execution Log / Notes
- **WP1:** Created `.editorconfig`, implemented `CDE-PYT-022` (`ExplicitLfLineEndingRule`), regenerated `docs/engineering/guidelines/code.md`, and added unit tests in `test_line_endings_rule.py` (12/12 targeted tests passed).
- **WP2:** Updated all 22 non-LF text file write call sites across 18 files in `.agents/`, `scripts/`, and `tools/`, added `.editorconfig text eol=lf` to `.gitattributes`, and graduated `LL-IMP-024` to `CDE-PYT-022`. `CDE-PYT-022` (0 violations) and `--preflight` (8/8) passed.
- **Independent Subagent Audit (`c698c4b7-2748-4ea9-ad9f-b3eca2833668`):** Caught positional `Path.open("w")` false negative in `_extract_open_mode` and dynamic `LOG_FILE_PATH.open(...)` in `tools/runqa/logging.py`. Both resolved (with `VALID_OPEN_MODE_CHARS` guard against `Image.open("wall.png")` and added unit test coverage).

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/tools/ase_compliance/test_line_endings_rule.py tests/tools/ase_compliance/test_registry_uniqueness.py tests/tools/ase_compliance/test_guideline_freshness.py -v` -> 12 passed
- [x] **Static Code Analysis & Full Suite:** `poetry run python run_qa.py` -> 14/14 checks passed (61.00s)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Modified skill, rule, or governance script verified via test or dry-run
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```bash
========================================================================
  SUMMARY (61.00s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.28s)
  [PASS]  Ruff Lint Check (Framework) (0.28s)
  [PASS]  Pyright Type Check (Framework) (35.13s)
  [PASS]  ASE Static Compliance Check (26.12s)
  [PASS]  Pytest Functional (Framework) (54.15s)
  [PASS]  Pytest E2E (Scene Designer) (4.73s)
  [PASS]  Pytest Tools (28.76s)
  [PASS]  Pytest Repository Scripts (17.20s)
  [PASS]  Pytest Agent Skills (43.74s)
  [PASS]  Ruff Format Check (Demo Game) (0.21s)
  [PASS]  Ruff Lint Check (Demo Game) (0.23s)
  [PASS]  Pyright Type Check (Demo Game) (6.92s)
  [PASS]  Pytest Functional (Demo Game) (16.60s)
  [PASS]  Pytest Compliance (Demo Game) (12.13s)
========================================================================
  All checks passed!
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 20 user turns / 128 agent steps
- **Phases (Tools & Turns):** Prep: 81 tools (9 user turns) | Impl: 189 tools (11 user turns)
- **Orientation Overhead:** Impl Orient: 28 calls (before first code edit) | Prep Orient: 81 calls
- **Total Tool Invocations:** 270
- **Top Tools:** `edit_file`: 90 (33.3%), `run_command`: 56 (20.7%), `read_file`: 39 (14.4%), `update_focus`: 36 (13.3%), `call_mcp_tool`: 21 (7.8%)
- **Code Churn:** +1289 / -523 lines (Net: +766, Total: 1812 across 42 files)
- **Read-to-Write Ratio:** 1.20 | **AST-to-View Ratio:** 0.54 | **Targeted Inspection Ratio:** 0.56

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (28 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 Frequent file re-editing detected (8 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- When writing AST rules inspecting `.open(...)`, remember that builtin `open(file, mode)` puts `mode` at `args[1]` whereas `Path.open(mode)` puts `mode` at `args[0]`, and validate against `VALID_OPEN_MODE_CHARS` so `Image.open("wall.png")` is never misclassified.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-280-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

