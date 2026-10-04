---
id: TASK-154
title: Enforce Upfront Module Size Pre-Flight and Decomposition in Task Planning and Review Skills
type: task
status: validating
task_type: HARNESS_OPTIMIZATION
description: Update create-task and review-task skills to mandate pre-flight line count checks on modified files and require upfront architectural decomposition for modules approaching limits per CDE-PYT-018 and CDE-TST-011.
tags: [task, skills, create-task, review-task, module-size, decomposition, architecture, compliance]
conversation_id: "9b28a7e3-8cf6-4543-acf2-65ac3938459d"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-154: Enforce Upfront Module Size Pre-Flight and Decomposition in Task Planning and Review Skills

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:**
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): null
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `9b28a7e3-8cf6-4543-acf2-65ac3938459d`
  - **Design & Thought Log:** null
  - **Execution Logs Archive:** [TASK-154-logs.zip](./TASK-154-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **AST- & Index-First Code Exploration:** Investigating, navigating, or inspecting symbol signatures, bodies, inheritance, and test mappings must strictly use AST inspection tools (`inspect-ast` / `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py`) and indices (`code_index.json`, `test_index.json`). Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Eliminate module size compliance friction (`AssertionError: Module size violations detected`) during implementation turns by adding a binding pre-flight line count evaluation to both `create-task` and `review-task` skills. While the hard compliance ceiling is 400 LOC (per `CDE-PYT-018` for source files and `CDE-TST-011` for test files), tasks must evaluate module sizes during planning: if any target source or test file already reaches $\ge 200$ LOC, or the planned feature introduces extensive logic/UI that could drive the file $>250$–$300$ LOC, the task design in Section I.3 must decompose the solution upfront into dedicated submodules (e.g., builders, handlers, renderers, coordinators) before the task can be approved.

### 2. Functional & Technical Acceptance Criteria
- [ ] Update `.agents/skills/create-task/SKILL.md`:
  - Enhance Section I.3 WP Heuristic and planning guidelines with a mandatory "Module Size Pre-Flight Check".
  - Specify the 400 LOC hard ceiling per `CDE-PYT-018` (source) and `CDE-TST-011` (tests).
  - If a target module is already $\ge 200$ LOC or a new component is estimated to push total lines $>250$ LOC, the author must proactively design the feature with sub-components/builders across separate files in the Work Packages.
- [ ] Update `.agents/skills/review-task/SKILL.md`:
  - Add an explicit gate step "Module Sizing & Proactive Decomposition Review" in Step 4/5.
  - Reviewers must check current line counts of all target source and test files.
  - Mandate rejecting or returning tasks for redesign when target files are $\ge 200$–$250$ LOC without an upfront decomposition plan.
- [ ] Cross-check and update `.agents/AGENTS.md` (Section 2 / Section 6) to highlight upfront module size evaluation during task refinement and planning.
- [ ] Verify full QA check passes: `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Work Packages:**
  - **WP1: Update create-task Guidelines & Template**
    - Target: `.agents/skills/create-task/SKILL.md`
  - **WP2: Update review-task Gate & Checklists**
    - Target: `.agents/skills/review-task/SKILL.md`
  - **WP3: Update Agent Directives in AGENTS.md**
    - Target: `.agents/AGENTS.md`
  - **WP4: Verification & QA Gate**
    - Verification: `poetry run python run_qa.py`

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Skill & Constitution Changes
- [x] `.agents/skills/create-task/SKILL.md` (Added Mandatory Module Size Pre-Flight Check with $\ge 200$ LOC trigger and template instructions)
- [x] `.agents/skills/review-task/SKILL.md` (Added Step 6 Module Sizing & Proactive Decomposition Review gate)
- [x] `.agents/AGENTS.md` (Added upfront pre-flight check and proactive decomposition rule in Section 6)

### 3. Execution Log / Notes
- Verified that both `create-task` and `review-task` skills enforce line count pre-flight checks against `CDE-PYT-018` (source modules $\le 400$ LOC) and `CDE-TST-011` (test modules $\le 400$ LOC).
- Defined clear trigger threshold ($\ge 200$ LOC or expansion beyond $250$–$300$ LOC) requiring upfront decomposition into submodules.
- Updated `.agents/AGENTS.md` Section 6 to anchor the pre-flight rule in the core constitution.
- Validated English language policy and all formatting/linting/typing rules via `test_language_policy.py` and `run_qa.py`.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Static Code Analysis & Tests:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] All skills and constitution docs pass linter, format, and compliance rules.

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure - FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (82.51s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
  [PASS]  Pytest Repository Scripts
  [PASS]  Pytest Agent Skills
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
  [PASS]  Pytest Functional (Demo Game)
  [PASS]  Pytest Compliance (Demo Game)
========================================================================
  Full log saved to: C:\ieu\projects\pointAndClick\build\qa_last_run.log
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-154-logs.zip`.
- [ ] Update `Execution Logs Archive` metadata.
- [ ] Archive completed task.
