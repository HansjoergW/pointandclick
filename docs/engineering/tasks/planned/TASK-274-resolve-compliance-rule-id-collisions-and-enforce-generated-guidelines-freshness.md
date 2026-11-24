---
id: TASK-274
title: Resolve Compliance Rule ID Collisions and Enforce Generated Guidelines Freshness
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-274: Resolve Compliance Rule ID Collisions and Enforce Generated Guidelines Freshness."
tags: [task, harness_optimization]
---

# TASK-274: Resolve Compliance Rule ID Collisions and Enforce Generated Guidelines Freshness

## metadata
- **Status:** PLANNED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: None
  - Bug Report: Silent rule ID collisions in `tools/ase_compliance/core/registry.py` (`DOC-GEN-001`, `DOC-TSK-001`, `DOC-SPC-002` in `doc_rules.py` overwritten by `markdown_rules.py`, `task_rules.py`, `spec_drift_rule.py`) and stale generated guideline docs under `docs/engineering/guidelines/`.
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `42e8850a-aa81-4759-99db-cc88bcaca1cc`
  - **Implementation Conversation ID:** `None`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-274-thoughts.md](../../../scratch/TASK-274-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-274-preparation-logs.zip](./TASK-274-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-274-logs.zip](./TASK-274-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-274-retro-logs.zip](./TASK-274-retro-logs.zip) (Optional)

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
Eliminate silent compliance rule ID collisions in `tools/ase_compliance` and guarantee that generated guideline documentation under `docs/engineering/guidelines/` stays permanently synchronized with registered rules. Specifically:
1. Audit all built-in and project-specific compliance rules for duplicate rule IDs and resolve the collisions in `tools/ase_compliance/builtin_rules/docs/doc_rules.py` (`DOC-GEN-001` LanguagePolicyRule vs. `markdown_rules.py` MarkdownSvgProhibitionRule, `DOC-TSK-001` TaskWorkflowRule vs. `task_rules.py`, and `DOC-SPC-002` SpecTestCoverageRule vs. `spec_drift_rule.py`).
2. Add a strict duplicate-ID guard in `RuleRegistry.register_rule_class` (`tools/ase_compliance/core/registry.py`) so duplicate rule IDs fail fast instead of silently overwriting previously registered rules.
3. Introduce a built-in compliance rule that verifies whether generated guideline files under `docs/engineering/guidelines/` are up to date with `ase_compliance docs` output and flags stale or missing guideline docs.
4. Regenerate `docs/engineering/guidelines/*.md` so all active rules (including `DOC-SPC-003`, `DOC-SPC-004`, and the resolved `DOC-GEN-*` rules) are accurately documented.

### 2. Functional & Technical Acceptance Criteria
- [ ] **AC1 (Zero Duplicate Rule IDs):** Every built-in (`tools/ase_compliance/builtin_rules/`) and custom (`rules/compliance/`) compliance rule has a unique rule ID; superseded duplicate classes in `doc_rules.py` are cleanly removed or reassigned distinct IDs without losing active checks (such as English language policy).
- [ ] **AC2 (Fail-Fast Duplicate Guard in `RuleRegistry`):** Registering a second rule with an already-registered `rule_id` raises an explicit error (or deterministic failure) instead of silently overwriting the first rule.
- [ ] **AC3 (Built-in Guideline Freshness Rule):** A built-in `ase_compliance` rule detects when generated markdown files in `docs/engineering/guidelines/` differ from what `ase_compliance docs` would render (missing rules, stale content, or extra stale files) and instructs regeneration.
- [ ] **AC4 (Synchronized Guidelines & QA Gate):** `docs/engineering/guidelines/*.md` are regenerated cleanly, unit tests cover the registry guard and freshness rule, an independent read-only subagent audit passes, and `poetry run python run_qa.py` passes with ≥90% coverage.

### 3. Architecture & Design Specification (The "Design-Freeze")
<!-- 
Architecture and design decisions must be clarified during the review phase. 
This prevents the agent or developer from making ad-hoc structural decisions during implementation.
If a decision affects the global architecture, write an ADR first or update the global Guidelines.
-->
#### Target Friction / Governance Scope
- **Source / Trigger:** Discovered `DOC-GEN-001` mismatch (`LanguagePolicyRule` in `doc_rules.py` silently overwritten by `MarkdownSvgProhibitionRule` in `markdown_rules.py`, plus `DOC-TSK-001` and `DOC-SPC-002` collisions) and missing `DOC-SPC-003` / `DOC-SPC-004` in `docs/engineering/guidelines/docs.md`.
- **Affected Skills / Scripts / Rules:** `tools/ase_compliance/core/registry.py`, `tools/ase_compliance/builtin_rules/docs/doc_rules.py`, `tools/ase_compliance/builtin_rules/docs/markdown_rules.py`, `tools/ase_compliance/builtin_rules/docs/` (new guideline freshness rule), `docs/engineering/guidelines/*.md`.

- **Data Model Changes:** [Entities, Database Schema changes, new tables/fields]
- **Interface & API Changes:** [CLI commands, class interfaces, public method signatures]
- **Design Decisions & Patterns:** [e.g., "Using Strategy Pattern for Gateway integration", "Adding new service to DI container"]
- **Declarative Overrides & Behavior Suppression:** [If suppressing/altering standard engine behaviors (e.g. audio, cutscenes, scene transitions), explicitly specify declarative override mechanisms (e.g. config flags, coordinator options) upfront instead of relying on runtime monkey-patching or event mutation]
- **Target Files & Work Packages:**
  - *WP Heuristic:* If touching multiple architectural layers or >2 modules, decompose into sequential Work Packages (`DOC-TSK-003`):
    - *BUG_FIX Rule (DOC-TSK-005):* For tasks where `task_type: BUG_FIX`, **WP1 must be dedicated to authoring/updating tests that reproduce the reported bug(s)** (Unit test preferred, followed by Integration or E2E).
    - [ ] **WP1: [Subsystem / Component Name / Bug Reproduction & Regression Tests]**
      - Source: `src/pacframework/...` (or None for bug reproduction WP1)
      - Tests: `tests/functional/unit/...` (unit test preferred, or integration / E2E)
      - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
    - [ ] **WP2: [Integration / Facade / View / Bug Fix Implementation]**
      - Source: `src/pacframework/...`
      - Tests: `tests/functional/...`
      - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
    - **WP3: [Compliance & Full Quality Gate]**
      - Verification: `poetry run python run_qa.py` (Full monolithic QA gate) -> final atomic commit
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  <!--
  Mandatory line count check for all targeted source AND test files.
  Tiered thresholds: <= 500 lines (green zone), 500-800 lines (advisory zone), > 800 lines (hard ceiling).
  Proactive decomposition: If any target file is >= 500 LOC or new additions will push it > 600-700 LOC,
  evaluate cohesion and decompose into dedicated submodules or split test scenario files upfront.
  -->
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/...` | Source | ... | ... | Keep / Split |
  | `tests/...` | Test | ... | ... | Keep / Split |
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
- [ ] **Component: [Component Name]**
  - [NEW/MODIFY/DELETE] [filename.py](file:///absolute/path/to/file.py)

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [NEW/MODIFY/DELETE] [test_filename.py](file:///absolute/path/to/test_filename.py)
- [ ] **Integration & Smoke Tests**
  - [NEW/MODIFY/DELETE] [test_it_filename.py](file:///absolute/path/to/test_it_filename.py)

### 3. Execution Log / Notes
[Developer/Agent notes on any unexpected behavior, technical hurdles, or insights gained during coding]

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [ ] **Unit Tests:** [Description & Command] -> `poetry run pytest tests/`
- [ ] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets the framework's threshold requirements (90%+).
- [ ] Modified skill, rule, or governance script verified via test or dry-run
- [ ] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```bash
# Copy and paste the terminal output of the successful test runs here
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
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-274-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

