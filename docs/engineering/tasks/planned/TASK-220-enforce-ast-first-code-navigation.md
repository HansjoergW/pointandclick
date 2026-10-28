---
id: TASK-220
title: Enforce AST-First Code Navigation via Loop Detector Hard Gate and Tool Ergonomics
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Eliminate repetitive exploratory view_file loops on large Python modules by converting loop_detector advisories into hard execution gates and improving AST-first tool ergonomics."
tags: [task, harness_optimization, loop_detector, inspect_ast, token_efficiency]
---

# TASK-220: Enforce AST-First Code Navigation via Loop Detector Hard Gate and Tool Ergonomics

## metadata
- **Status:** PLANNED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:**
  - Active Guidelines:
    - [python_code_style_guideline.md](../../../engineering/guidelines/code/python_code_style_guideline.md)
  - Preceding Tasks:
    - [TASK-209: AST-Based Structural Codebase Inspection](../../archive/TASK-209-ast-based-structural-codebase-inspection.md)
    - [TASK-214: Support Embedded Hotspot Definitions on Scenery Drawings](../../archive/TASK-214-support-embedded-hotspots-on-scenery-drawings.md)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `107667fa-f154-400a-a2b7-e9cd92e6b7f8`
  - **Implementation Conversation ID:** None
  - **Retrospective Conversation ID:** None
  - **Execution Logs Archive:**
    - Preparation Logs: None
    - Implementation Logs: None
    - Retrospective Logs: None

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or execute `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py map [package]` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation:** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites strictly via `inspect_ast.py` (`modules`, `symbol`, `find`, `tests`, `signature`, `body`, `imports`, `impact`, `subclasses`, `callers`) or indices (`code_index.json`, `test_index.json`).
  3. **Targeted View Only:** Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited. `view_file` is reserved exclusively for pinpointing exact line ranges immediately before applying edits with `replace_file_content`.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md`.
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Despite explicit 3-stage orientation funnel rules in `.agents/AGENTS.md` and the addition of `inspect_ast.py` in TASK-209, agents persistently default to heavy `view_file` calls (40%+ of all tools, 9–11 views per large file). This occurs because `view_file` is a native tool, while soft warnings in `scripts/loop_detector.py` (`[ADVISORY: BROAD_VIEW]`, `[ADVISORY: MULTI_VIEW]`) still allow execution (`decision: allow`), and running `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py` via `run_command` has higher mental friction for LLMs.

This task explores and implements automated enforcement and improved tool ergonomics to permanently eliminate exploratory `view_file` loops on large Python files.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Hard Enforcement in Loop Detector:**
  - `scripts/loop_detector.py` transitions broad `view_file` inspections on large Python files ($\ge 120$ LOC) from passive advisories to hard execution blocks (`"decision": "deny"`) when the slice exceeds a configurable line limit (e.g. $>50$ lines).
  - The deny reason provides the exact corrective command line:
    `"DENIED: Broad view_file (>50 lines) on large Python files is prohibited. Use 'poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py outline <path>' or 'inspect_ast.py symbol <path> <name>'."`
- [ ] **Repeated View Anti-Thrashing Gate:**
  - Repeated `view_file` calls ($\ge 3$) on the same Python file without an intervening code edit (`replace_file_content`, `write_to_file`) return a hard `deny`.
- [ ] **Exemptions for Pre-Edit Pinpointing:**
  - Small targeted views ($\le 40$ lines) remain allowed to let the agent pinpoint exact replacement ranges immediately prior to `replace_file_content`.
  - Non-Python files (Markdown, YAML, JSON, Schemas) retain their existing flexible view thresholds.
- [ ] **Option: Native Tool Ergonomics (MCP / Custom Agent Tool):**
  - Evaluate or introduce a direct helper tool so AST exploration does not require crafting verbose `poetry run python ...` shell commands.
- [ ] **Comprehensive Test Verification:**
  - `tests/scripts/test_loop_detector.py` covers the new hard-deny scenarios and ensures legitimate pre-edit slices ($\le 40$ lines) pass uninterrupted.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Candidate Approaches:
1. **Approach A (Hook Hard-Gate - Core):**
   - Update `_check_broad_view_advisory` and `_check_multi_view_advisory` in `scripts/loop_detector.py`.
   - If target is a Python file (`.py`) in `src/` or `demo_game/` with $>120$ LOC and requested span $>50$ lines (or full read with no range), return `{"decision": "deny", "reason": ...}` instead of `{"decision": "allow", "advisory": ...}`.
2. **Approach B (Pre-Edit Window Allowance):**
   - Allow spans $\le 40$ lines on Python files unconditionally, enabling the agent to view context lines right before editing.
   - If an agent attempts 3 views of the same `.py` file without an intervening edit, deny execution and prompt the agent to apply edits or consult AST.
3. **Approach C (Ergonomic Shell Shortcut / Native Wrapper):**
   - Provide a lightweight root alias or custom hook helper (e.g. `python scripts/ast.py <cmd>`) or an IDE customization tool to lower token and command-line friction.

#### Target Files & Work Packages:
- **WP1: Loop Detector Hard Gate & Policy Configuration**
  - Source: `scripts/loop_detector.py`
  - Tests: `tests/scripts/test_loop_detector.py`
  - Gate: `poetry run pytest tests/scripts/test_loop_detector.py -v` -> `git commit`
- **WP2: Documentation & AGENTS.md Constitution Alignment**
  - Source: `.agents/AGENTS.md`, `docs/engineering/guidelines/architecture/architecture_design_guideline.md`
  - Gate: `poetry run pytest tests/compliance/document/ -v` -> `git commit`
- **WP3: Full QA Gate & Verification**
  - Verification: `poetry run python run_qa.py` -> final commit

#### Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011)
| Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
| :--- | :--- | :--- | :--- | :--- |
| `scripts/loop_detector.py` | Script | 305 | +30 | Keep under 400 LOC ceiling |
| `tests/scripts/test_loop_detector.py` | Test | 201 | +45 | Keep under 400 LOC ceiling |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] Aligned with design specifications.

### 2. Implementation Checklist & Files Changed
- [ ] `scripts/loop_detector.py`
- [ ] `tests/scripts/test_loop_detector.py`
- [ ] `.agents/AGENTS.md`

### 3. Execution Log / Notes
*(To be populated during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] `poetry run pytest tests/scripts/test_loop_detector.py`
- [ ] `poetry run python run_qa.py`

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
*(To be populated upon finalization)*

### 2. File Inspection Hotspots & Friction Loops
*(To be populated upon finalization)*

### 3. Detected Recurrences & Lessons Evaluated
*(To be populated upon finalization)*

### 4. Actionable Lessons Learned for Repository
- None

---

## V. Post-Implementation & Archiving
- [ ] Zip conversation log to `TASK-220-logs.zip`.
- [ ] Commit completed task file and logs.
