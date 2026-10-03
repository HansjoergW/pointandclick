---
id: TASK-154
title: Enforce Upfront Module Size Pre-Flight and Decomposition in Task Planning and Review Skills
type: task
status: planned
task_type: REFACTORING
description: Update create-task and review-task skills to mandate pre-flight line count checks on modified files and require upfront architectural decomposition for modules approaching the 300 LOC limit.
tags: [task, skills, create-task, review-task, module-size, decomposition, architecture, compliance]
conversation_id: "59dd77c5-ec91-4fbc-a4e1-a724b99c76e4"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-154: Enforce Upfront Module Size Pre-Flight and Decomposition in Task Planning and Review Skills

## metadata
- **Status:** PLANNED
- **Task Type:** REFACTORING
- **References:**
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): null
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `59dd77c5-ec91-4fbc-a4e1-a724b99c76e4`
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
Eliminate module size compliance friction (`AssertionError: Module size violations detected`) during implementation turns by adding a binding pre-flight line count evaluation to both `create-task` and `review-task` skills. If any target file already exceeds 200 lines or the planned feature introduces extensive logic/UI, the task design in Section I.3 must decompose the solution upfront into dedicated submodules (e.g. builders, handlers, renderers) before the task can be approved.

### 2. Functional & Technical Acceptance Criteria
- [ ] Update `.agents/skills/create-task/SKILL.md`:
  - Enhance Section I.3 WP Heuristic and planning guidelines with a mandatory "Module Size Pre-Flight Check".
  - If a target module is already $\ge 200$ LOC or a new component is estimated to exceed 200 LOC, the author must split the feature into sub-components/builders across separate files in the Work Packages.
- [ ] Update `.agents/skills/review-task/SKILL.md`:
  - Add an explicit gate step "Module Sizing & Proactive Decomposition Review" in Step 4/5.
  - Reviewers must check current line counts of all target files via `code_index.json` or AST tooling.
  - Explicitly mandate rejecting or sending back tasks where target files are close to 250 LOC without an upfront decomposition plan.
- [ ] Cross-check and update `.agents/AGENTS.md` (Section 2 / Section 6) to highlight upfront module size evaluation during task refinement.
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
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Skill & Constitution Changes
- [ ] `.agents/skills/create-task/SKILL.md`
- [ ] `.agents/skills/review-task/SKILL.md`
- [ ] `.agents/AGENTS.md`

### 3. Execution Log / Notes

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Static Code Analysis & Tests:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] All skills and constitution docs pass linter, format, and compliance rules.

### 3. Test & Verification Output
```bash
# Output of successful QA run
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-154-logs.zip`.
- [ ] Update `Execution Logs Archive` metadata.
- [ ] Archive completed task.
