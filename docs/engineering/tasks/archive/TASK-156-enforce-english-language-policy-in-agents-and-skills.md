---
id: TASK-156
title: Enforce English Language Policy in AGENTS.md and Interactive Skills
type: task
status: validating
task_type: HARNESS_OPTIMIZATION
description: Reinforce the English language policy prominently in AGENTS.md and interactive skills to prevent conversational language drift.
tags: [task, harness, agent-constitution, skills, language-policy, english]
conversation_id: "ec04f9df-ef37-464a-be16-683a53102134"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-156: Enforce English Language Policy in AGENTS.md and Interactive Skills

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:**
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): null
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `ec04f9df-ef37-464a-be16-683a53102134`
  - **Design & Thought Log:** null
  - **Execution Logs Archive:** [TASK-156-logs.zip](./TASK-156-logs.zip) (Created during archiving)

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
Agents occasionally experience conversational language drift and reply in German when users prompt in German, despite the guideline in AGENTS.md Section 5. This task reinforces the English-only response rule at the top of `.agents/AGENTS.md` and explicitly embeds an unyielding directive into all interactive and conversational workflow skills (`init-session`, `review-task`, `grill-me`, `grill-with-docs`, `create-task`, `implement-task`).

### 2. Functional & Technical Acceptance Criteria
- [ ] Prominently elevate the language policy in `.agents/AGENTS.md` so that it is visible immediately in the Agent's identity / core directives, reiterating that regardless of prompt language (German or English), all agent responses must strictly be in English.
- [ ] Update interactive skills (`init-session`, `review-task`, `grill-me`, `grill-with-docs`, `create-task`, `implement-task`) with an explicit instruction mandating English output and conversational handling.
- [ ] Ensure all compliance tests (specifically `test_language_policy.py`) and static checks pass via `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **WP1: AGENTS.md Core Constitution Update**
  - Elevate language policy directive to the top introduction / Section 0 & Section 5.
- **WP2: Interactive Skills Directive Injection**
  - Update `init-session/SKILL.md`
  - Update `review-task/SKILL.md`
  - Update `grill-me/SKILL.md`
  - Update `grill-with-docs/SKILL.md`
  - Update `create-task/SKILL.md`
  - Update `implement-task/SKILL.md`
- **WP3: Verification & Compliance Check**
  - Verify via `poetry run python run_qa.py`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Constitution & Skills Changes
- [x] `.agents/AGENTS.md` (Added top-level mandatory language policy directive; prohibited mirroring in Section 5)
- [x] `.agents/skills/init-session/SKILL.md` (Added explicit language directive)
- [x] `.agents/skills/review-task/SKILL.md` (Added explicit language directive)
- [x] `.agents/skills/grill-me/SKILL.md` (Added explicit language directive)
- [x] `.agents/skills/grill-with-docs/SKILL.md` (Added explicit language directive)
- [x] `.agents/skills/create-task/SKILL.md` (Added explicit language directive)
- [x] `.agents/skills/implement-task/SKILL.md` (Added explicit language directive)

### 3. Execution Log / Notes
- Verified that all modified skill files and `AGENTS.md` enforce non-mirroring behavior.
- Verified compliance via `tests/compliance/document/test_language_policy.py`.
- Verified preflight static checks via `run_qa.py --preflight`.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Static Code Analysis & Tests:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Language policy compliance passes (`test_language_policy.py`).

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure - FULL QA CHECK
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
- [ ] Zip the conversation log folder to `TASK-156-logs.zip`.
- [ ] Update `Execution Logs Archive`.
- [ ] Archive completed task.
