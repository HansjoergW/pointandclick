---
id: TASK-309
title: Add Built-in DOC-GEN-004 Relative Markdown Link Integrity Rule
type: task
status: validating
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-309: Add Built-in DOC-GEN-004 Relative Markdown Link Integrity Rule."
tags: [task, harness_optimization]
---

# TASK-309: Add Built-in DOC-GEN-004 Relative Markdown Link Integrity Rule

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:**
  - Trigger Retrospective: [TASK-308](../archive/TASK-308-author-framework-user-documentation-from-complete-fw-spec-catalog.md)
  - Active Guidelines: [docs.md](../../guidelines/docs.md)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `c4debf99-b0f3-40a8-911e-a012a9616a4d`
  - **Implementation Conversation ID:** `c4debf99-b0f3-40a8-911e-a012a9616a4d`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-309-thoughts.md](../../../scratch/TASK-309-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-309-preparation-logs.zip](./TASK-309-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-309-logs.zip](./TASK-309-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-309-retro-logs.zip](./TASK-309-retro-logs.zip) (Optional)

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
Add a built-in `ase_compliance` rule `DOC-GEN-004` (`MarkdownRelativeLinkRule`, `TextFileRule`, category `docs`) that statically verifies relative internal Markdown links across `README.md` and permanent living documentation under `docs/**/*.md` (excluding lifecycle/snapshot folders such as `tasks/`, `specs/` sessions, `reports/`, `archive/`, and `templates/`, as well as fenced code blocks and inline code spans). Remediate the 14 pre-existing broken relative links in `docs/product/` so the rule passes cleanly on `main` and catches broken relative path depths deterministically during `run_qa.py --preflight`.

### 2. Functional & Technical Acceptance Criteria
- [x] `DOC-GEN-004` (`MarkdownRelativeLinkRule`) is registered as a built-in `TextFileRule` in category `docs` (ID `DOC-GEN-004`, CheckItem `DOC-GEN-004-C-01`, no `P-` prefix, stage `LifecycleStage.QA`) and executes automatically in `run_qa.py --preflight` and `run_qa.py`.
- [x] `MarkdownRelativeLinkRule.applies_to` targets `README.md` and `docs/**/*.md`, excluding lifecycle/snapshot paths (`archive`, `templates`, `reports`, `IdeasGathering`, `docs/engineering/tasks/`, and `docs/engineering/specs/`), with optional config override support.
- [x] Standard Markdown inline links `[text](target)` and image links `![alt](target)` (including `<target>` angle brackets and optional `"title"` / `'title'`) are resolved relative to the source file's parent directory after stripping `#fragment` and `?query`; non-existent targets emit an `ERROR` `Violation` with exact 1-based line number, column, and unresolved target path.
- [x] External URLs (`http://`, `https://`, `mailto:`, `file://`, `data:`, `conversation://`), pure same-file anchors (`#heading`), empty targets, links inside fenced code blocks (```` ``` ```` / `~~~`), and links inside inline code spans (`` `...` ``) are ignored without false positives.
- [x] All 14 pre-existing broken relative links in `docs/product/` (`docs/product/architecture/README.md`, `docs/product/architecture/subsystems/scene_designer.md`, and `docs/product/specs/dsn/DSN-*.md`) are repaired so `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-GEN-004` reports 0 violations.
- [x] `docs/engineering/guidelines/docs.md` is regenerated via `poetry run python -m tools.ase_compliance docs --output-dir docs/engineering/guidelines --split-categories` and passes `DOC-GDL-001`.
- [x] Isolated unit tests in `tests/tools/ase_compliance/test_markdown_links.py` verify built-in namespace registration, broken-link detection, compliant links (files, directories, `#fragment`/`?query`, `<path>`, titles), and all exclusion/ignore cases using synthetic `tmp_path` fixtures.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Target Friction / Governance Scope
- **Source / Trigger:** `TASK-308` retrospective — 55 broken relative spec links across 11 nested persona guides (`../../product/specs/fw/` instead of `../../../product/specs/fw/`) were only caught during the final subagent audit instead of failing fast at `--preflight`.
- **Affected Skills / Scripts / Rules:**
  - `tools/ase_compliance/builtin_rules/docs/markdown_links.py` (new built-in rule `DOC-GEN-004`)
  - `tests/tools/ase_compliance/test_markdown_links.py` (new isolated compliance unit tests)
  - `docs/engineering/guidelines/docs.md` (regenerated via `ase_compliance docs --split-categories`)
  - `docs/product/` (14 pre-existing broken relative links repaired in WP2)

- **Data Model Changes:** None.
- **Interface & API Changes:**
  - New class `MarkdownRelativeLinkRule(TextFileRule)` in `tools/ase_compliance/builtin_rules/docs/markdown_links.py`:
    - `metadata: RuleMetadata` (`id="DOC-GEN-004"`, `category="docs"`, `default_severity=Severity.ERROR`, `stages=(LifecycleStage.QA,)`, `checks=[CheckItem(id="DOC-GEN-004-C-01", ...)]`)
    - `applies_to(self, *, file_path: Path) -> bool`
    - `check_text(self, *, context: FileContext) -> list[Violation]`
  - Decomposed private helper methods (keeping complexity well within Ruff `C901`/`PLR0912` limits):
    - `_is_excluded_path(self, *, norm_path: str, parts: tuple[str, ...]) -> bool`
    - `_iter_link_matches(self, *, lines: Sequence[str]) -> Iterator[tuple[int, int, str]]` (handles fenced code blocks and inline code stripping)
    - `_extract_relative_path(self, *, raw_target: str) -> str | None` (strips optional title, `<...>`, `#fragment`, `?query`, and ignores external/anchor/empty targets)
- **Design Decisions & Patterns:**
  - **Built-in Rule Auto-Discovery:** Placing `MarkdownRelativeLinkRule` in `tools/ase_compliance/builtin_rules/docs/markdown_links.py` automatically registers it via `RuleRegistry` as a built-in rule (no `P-` prefix) active in `LifecycleStage.QA` (executed by both `run_qa.py --preflight` and `run_qa.py`).
  - **File/Directory Existence Only:** Strips `#fragment` and `?query` and checks `(context.file_path.parent / target_path).resolve().exists()`, avoiding brittle Markdown heading-slug mismatches while catching all wrong relative depths, typos, and moved files.
  - **Lifecycle Folder Exclusions:** Excludes `archive`, `templates`, `reports`, `IdeasGathering`, `docs/engineering/tasks/`, and `docs/engineering/specs/` because task/spec-session/audit-report files contain transient lifecycle paths or optional ungenerated log links.
  - **Layer Boundaries:** Pure tooling rule under `tools/ase_compliance/builtin_rules/docs/`; zero imports from `src/pacframework/` or `src/pacdesigner/`.
- **Declarative Overrides & Behavior Suppression:** Optional rule configuration via `[tool.ase-compliance.rules."DOC-GEN-004"]` supporting `exclude_segments: list[str]` and `exclude_prefixes: list[str]` (merged with or overriding defaults if explicitly configured).
- **Target Files & Work Packages:**
  - [x] **WP1: Implement `DOC-GEN-004` Built-in Rule & Isolated Unit Tests**
    - Source: `tools/ase_compliance/builtin_rules/docs/markdown_links.py`
    - Tests: `tests/tools/ase_compliance/test_markdown_links.py`
    - Gate: `poetry run pytest tests/tools/ase_compliance/test_markdown_links.py -v` + `poetry run python -m tools.ase_compliance list-rules` -> `git commit`
  - [x] **WP2: Remediate Pre-Existing `docs/product/` Broken Links & Regenerate Guidelines**
    - Docs: `docs/product/architecture/README.md`, `docs/product/architecture/subsystems/scene_designer.md`, `docs/product/specs/dsn/DSN-CANVAS.md`, `docs/product/specs/dsn/DSN-COMMAND-UNDO.md`, `docs/product/specs/dsn/DSN-CUTSCENE-EDITOR.md`, `docs/product/specs/dsn/DSN-HIERARCHY.md`, `docs/product/specs/dsn/DSN-INSPECTOR.md`, `docs/product/specs/dsn/DSN-PREVIEW-RUNNER.md`, `docs/product/specs/dsn/DSN-PROJECT-IO.md`, `docs/product/specs/dsn/DSN-SHELL.md`, and regenerated `docs/engineering/guidelines/docs.md`
    - Gate: `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-GEN-004` + `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-GDL-001` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: Compliance, Independent Audit & Full Quality Gate**
    - Verification: Independent read-only subagent audit against `TASK-309` ACs and compliance rule contracts + `poetry run python run_qa.py` (Full monolithic QA gate) -> final atomic commit
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `tools/ase_compliance/builtin_rules/docs/markdown_links.py` | Source | 0 (new) | ~150 | Keep (green zone <= 500 LOC) |
  | `tests/tools/ase_compliance/test_markdown_links.py` | Test | 0 (new) | ~170 | Keep (green zone <= 500 LOC) |
- **ADR Reference:** None required (follows existing built-in `TextFileRule` pattern in `tools/ase_compliance/builtin_rules/docs/`).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/docs.md).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: `ase_compliance` Built-in Docs Rules**
  - [NEW] [markdown_links.py](file:///c:/ieu/projects/pointAndClick/tools/ase_compliance/builtin_rules/docs/markdown_links.py) — `MarkdownRelativeLinkRule` (`DOC-GEN-004`, `DOC-GEN-004-C-01`)
- [x] **Component: Documentation & Generated Guidelines**
  - [MODIFY] [docs.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/docs.md) — Regenerated via `ase_compliance docs --split-categories`
  - [MODIFY] [README.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/README.md) — Replaced dead `ADR-001` link with `[All Architecture Decision Records](adr/)`
  - [MODIFY] [scene_designer.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/subsystems/scene_designer.md) — Fixed relative depth to `../../specs/dsn/DSN-COMMAND-UNDO.md`
  - [MODIFY] [DSN-CANVAS.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-CANVAS.md), [DSN-COMMAND-UNDO.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-COMMAND-UNDO.md), [DSN-HIERARCHY.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-HIERARCHY.md), [DSN-INSPECTOR.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-INSPECTOR.md), [DSN-PREVIEW-RUNNER.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-PREVIEW-RUNNER.md), [DSN-PROJECT-IO.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-PROJECT-IO.md), [DSN-SHELL.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-SHELL.md) — Fixed `../../usecases/UC-DSN-*` to `../../usecases/dsn/UC-DSN-*`
  - [MODIFY] [DSN-CUTSCENE-EDITOR.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-CUTSCENE-EDITOR.md) — Fixed archived SpecSession link to `../../../engineering/specs/archive/SPEC-SESSION-016-designer-cutscene-authoring.md`

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] [test_markdown_links.py](file:///c:/ieu/projects/pointAndClick/tests/tools/ase_compliance/test_markdown_links.py) — Isolated `tmp_path` unit tests covering namespace registration, path filtering, broken links/images, valid links (`#fragment`, `?query`, titles, `<...>`, `%20`, dirs), and ignore cases (external schemes, anchors, fenced/inline code)

### 3. Execution Log / Notes
- **WP1 Completed:** Implemented `MarkdownRelativeLinkRule` (`DOC-GEN-004`) and 5 isolated unit tests in `test_markdown_links.py`. Verified `list-rules` auto-discovery (`[DOC-GEN-004] (docs | stages: qa) [built-in]`), Ruff (0 errors), Pyright (0 errors), and pytest (`5 passed`).
- **WP2 Completed:** Remediated all 14 pre-existing broken relative links in `docs/product/`, regenerated `docs/engineering/guidelines/docs.md`, and verified `DOC-GEN-004` (`0 violations`), `DOC-GDL-001` (`0 violations`), and `run_qa.py --preflight` (`8/8 PASS`).
- **WP3 Independent Audit:** Read-only `research` subagent (`Compliance Audit Reviewer`, `1a2f7d27-da5b-41d8-b26d-20cb84b0a046`) returned **PASS (Zero Defects)** across rule metadata/namespace, link-parsing/exclusion logic, interoperability with `DOC-GEN-001..003`, isolated `tmp_path` tests, regenerated `docs.md`, and `docs/product/` link repairs (zero hashed spec prose modified).

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** Isolated compliance unit tests -> `poetry run pytest tests/tools/ase_compliance/test_markdown_links.py -v` (`5 passed`)
- [x] **Static Code Analysis (Linting/Formatting):** Full QA gate -> `poetry run python run_qa.py`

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
  SUMMARY (87.76s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.32s)
  [PASS]  Ruff Lint Check (Framework) (0.32s)
  [PASS]  Pyright Type Check (Framework) (43.68s)
  [PASS]  ASE Static Compliance Check (44.03s)
  [PASS]  Pytest Functional (Framework) (55.90s)
  [PASS]  Pytest E2E (Scene Designer) (15.96s)
  [PASS]  Pytest E2E (Framework) (13.49s)
  [PASS]  Pytest Tools (47.13s)
  [PASS]  Pytest Repository Scripts (14.41s)
  [PASS]  Pytest Agent Skills (49.89s)
  [PASS]  Ruff Format Check (Demo Game) (0.23s)
  [PASS]  Ruff Lint Check (Demo Game) (0.25s)
  [PASS]  Pyright Type Check (Demo Game) (6.95s)
  [PASS]  Pytest Functional (Demo Game) (16.00s)
  [PASS]  Pytest Compliance (Demo Game) (12.43s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 6 user turns / 53 agent steps
- **Phases (Tools & Turns):** Prep: 42 tools (4 user turns) | Impl: 62 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 8 calls (before first code edit) | Prep Orient: 42 calls
- **Total Tool Invocations:** 104
- **Top Tools:** `read_file`: 32 (30.8%), `run_command`: 22 (21.2%), `edit_file`: 21 (20.2%), `update_focus`: 13 (12.5%), `update_steps`: 5 (4.8%)
- **Code Churn:** +187 / -65 lines (Net: +122, Total: 252 across 14 files)
- **Read-to-Write Ratio:** 6.40 | **AST-to-View Ratio:** 0.12 | **Targeted Inspection Ratio:** 0.16

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file re-editing detected (4 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- Audited `docs/engineering/lessons_learned.md` for `TASK-309` (0 recurring friction patterns; clean first-pass WP1/WP2/WP3 execution with 0 preflight/QA retries).
- Running a lightweight workspace audit during `/review-task` before authoring a new built-in compliance rule (`DOC-GEN-004`) surfaced 14 pre-existing broken `docs/product/` links and 15 lifecycle-folder links upfront, preventing late preflight surprises and enabling clean WP2 remediation scoping.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-309-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

