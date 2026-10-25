---
id: TASK-211
title: enforce-view-file-interception-hook-and-ast-tooling-discipline
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-211: Implement Antigravity hook / guard to block large raw view_file reads on src/ and tests/ in favor of inspect-ast."
tags: [task, harness_optimization, antigravity, hooks, inspect_ast, efficiency]
---

# TASK-211: Enforce view_file Interception Hook and AST Tooling Discipline

## metadata
- **Status:** PLANNED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:**
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `162f74cb-0baf-492d-85c2-aeed51540dd8`
  - **Implementation Conversation ID:** None
  - **Retrospective Conversation ID:** None
  - **Design & Thought Log:** None
  - **Execution Logs Archive:**
    - Preparation Logs: None
    - Implementation Logs: None
    - Retrospective Logs: None

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts.
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` first to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation:** Map symbol signatures, bodies, inheritance, and test suites strictly via `inspect_ast.py` (`symbol`, `find`, `signature`, `tests`) or indices (`code_index.json`, `test_index.json`).
  3. **Targeted View Only:** Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited.
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Historical analysis across recent tasks (TASK-198 through TASK-208, >1,200 `view_file` calls) reveals that true unbounded file dumps on Python files account for only ~2% of inspections (the agent already specifies line ranges ~98% of the time). The primary source of token consumption and orientation friction is **repetitive slice thrashing**: agents paginate through the same large Python file 10 to 20 times in small ~40-line chunks to locate logic or inspect functions, instead of using AST tools. This task provisions an Antigravity pre-tool hook and validator script that blocks both lazy unconstrained/broad reads (>100 lines) AND detects/intercepts **repeated exploratory paging loops** on the same file, while preserving pinpoint reads (<=80 lines) directly leading to code modifications.

### 2. Functional & Technical Acceptance Criteria
- [ ] An Antigravity pre-tool hook is configured (in `.agents/hooks.json` or `.gemini/config/hooks.json`).
- [ ] The hook intercepts calls to `view_file`:
  - **Exemptions (Always Allowed):**
    - Non-Python files (`.yaml`, `.json`, `.md`, `.txt`, `.toml`, etc.) are completely exempt.
    - Small Python files ($\le 120$ LOC total length on disk) are exempt.
    - Pinpoint edit preparation reads ($\le 80$ lines specified via `StartLine` and `EndLine`) are permitted when followed by modifications.
  - **Interceptions (Blocked with Guidance):**
    1. **Unbounded / Broad Reads:** Exploratory full-file reads (omitting `StartLine`/`EndLine` or requesting >100 lines) on Python files with $>120$ LOC are blocked.
    2. **Repetitive Paging Loop Guard:** If an agent calls `view_file` on the same Python file $\ge 3$ consecutive times without an intervening code edit (`replace_file_content` or `write_to_file`), the hook blocks the 4th read with an anti-loop warning directing the agent to use:
       - `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py body <module> <func>` (to read whole function bodies cleanly)
       - `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py symbol <name>` or `find <name>`
       - Or proceed directly with the planned code modification.
- [ ] A dedicated test suite verifies the hook against permitted pinpoint slices, rejected unbounded reads, and the repetitive paging loop guard.
- [ ] Documented in `.agents/AGENTS.md` and `docs/engineering/guidelines/document/task_workflow_guideline.md`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Guard Mechanism:**
  - Evaluates tool call parameters (`AbsolutePath`, `StartLine`, `EndLine`).
  - Maintains a lightweight in-session call cache (e.g. temporary state in scratch or session state):
    - Resets consecutive count upon any edit tool invocation (`replace_file_content`, `write_to_file`).
    - Increments count on consecutive `view_file` calls targeting the same file.
  - Interception logic:
    - If `AbsolutePath` ends in `.py` and targets `src/` or `tests/`:
      - If total file LOC $>120$:
        - If `StartLine` or `EndLine` is missing, or `(EndLine - StartLine) > 100`: reject (code 1).
        - If consecutive inspections on the same file without edit $\ge 3$: reject (code 1) with anti-loop guidance.
        - Otherwise allow (exit 0).
- **Target Files & Work Packages:**
  - **WP1: Hook Script & Test Suite**
    - Script: `.agents/hooks/intercept_view_file.py`
    - Tests: `tests/functional/unit/skills/test_hook_intercept_view_file.py`
    - Hook config: `.agents/hooks.json`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - **WP2: Documentation & Guidelines Alignment**
    - Guidelines: `docs/engineering/guidelines/document/task_workflow_guideline.md`
    - AGENTS rule: `.agents/AGENTS.md`
    - Verification: Full QA run -> `git commit`
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `.agents/hooks/intercept_view_file.py` | Script | 0 (New) | +80 | Keep (<200 LOC) |
  | `tests/functional/unit/skills/test_hook_intercept_view_file.py` | Test | 0 (New) | +100 | Keep (<200 LOC) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed
*(To be populated during implementation)*

### 3. Execution Log / Notes
*(To be populated during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] Unit Tests: `poetry run pytest tests/functional/unit/skills/test_hook_intercept_view_file.py`
- [ ] Static Code Analysis: `poetry run python run_qa.py --preflight`

### 2. Compliance Check
- [ ] Standard Antigravity hook schema respected.

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **Turns & Steps:** TBD
- **Tool Distribution:** TBD
- **Code Churn:** TBD

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:** TBD
- **Inspection Loops:** TBD

### 3. Detected Recurrences & Lessons Evaluated
- TBD

### 4. Actionable Lessons Learned for Repository
- None

---

## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-211-logs.zip`.
- [ ] Update the `Execution Logs Archive` link.
- [ ] Commit the completed task markdown file and the zipped logs archive.
