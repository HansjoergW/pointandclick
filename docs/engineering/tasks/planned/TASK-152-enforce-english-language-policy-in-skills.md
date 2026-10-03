---
id: TASK-152
title: Enforce English Language Policy Across All Skills and Migrate Legacy German Templates
type: task
status: under_review
task_type: REFACTORING
description: Audit and update skill guidelines, skills documentation, and local SKILL.md templates to strictly enforce English across all agent skills, eliminating German prompt/response drift.
tags: [task, skills, language-policy, english, localization, constitution]
conversation_id: "59dd77c5-ec91-4fbc-a4e1-a724b99c76e4"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-152: Enforce English Language Policy Across All Skills and Migrate Legacy German Templates

## metadata
- **Status:** UNDER_REVIEW
- **Task Type:** REFACTORING
- **References:**
  - Active Guidelines: [docs/engineering/guidelines/document/general_guideline.md](../../guidelines/document/general_guideline.md) (DOC-GEN-003)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `59dd77c5-ec91-4fbc-a4e1-a724b99c76e4`
  - **Design & Thought Log:** null
  - **Execution Logs Archive:** [TASK-152-logs.zip](./TASK-152-logs.zip) (Created during archiving)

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
Ensure all skills under `.agents/skills/` are fully written in English and produce English output templates to prevent model language drift. Any skill creation guidelines/skills (`skill-creator`) must mandate English for future skills, and legacy templates containing German section labels (such as in `init-session` and `analyze-task-efficiency`) must be migrated. In addition, the guideline `DOC-GEN-003` and compliance test `tests/compliance/document/test_language_policy.py` must be extended to cover `.agents/skills/` (excluding prompt trigger regexes/user phrases).

### 2. Functional & Technical Acceptance Criteria
- [ ] Update `init-session/SKILL.md` output template from German (`### 🧭 Projekt-Status & Orientierung...`) to English (`### 🧭 Project Status & Orientation...`).
- [ ] Update `analyze-task-efficiency/SKILL.md` output template from German (`### 📊 Task-Effizienz-Analyse...`) to English (`### 📊 Task Efficiency Analysis...`).
- [ ] Update `skill-creator/SKILL.md` to explicitly state that all new skills, descriptions, and markdown output templates must be written exclusively in English.
- [ ] Update `docs/engineering/guidelines/document/general_guideline.md` under `DOC-GEN-003` to encompass `.agents/skills/**/SKILL.md`.
- [ ] Update compliance test `tests/compliance/document/test_language_policy.py` to assert that all `SKILL.md` files under `.agents/skills/` comply with the English language policy outside trigger phrase descriptions.
- [ ] Full QA test suite passes via `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Layer Allocation:** Compliance tests (`tests/compliance/document/`), guidelines (`docs/engineering/guidelines/document/`), agent skills (`.agents/skills/`). No production source code (`src/pacframework/`) changes.
- **Work Packages:**
  - **WP1: Audit and Migrate Existing Skill Templates**
    - Target files:
      - `.agents/skills/init-session/SKILL.md`
      - `.agents/skills/analyze-task-efficiency/SKILL.md`
  - **WP2: Update Skill Creation Directives and Guidelines**
    - Target files:
      - `.agents/skills/skill-creator/SKILL.md`
      - `docs/engineering/guidelines/document/general_guideline.md` (Update `DOC-GEN-003` description and checklist item `DOC-GEN-003-C-02`)
  - **WP3: Compliance Verification & QA Gate**
    - Target files:
      - `tests/compliance/document/test_language_policy.py`: Add test function `test_all_skills_are_in_english()` decorated with `@pytest.mark.compliance("DOC-GEN-003-C-02")`.
    - Verification: `poetry run pytest tests/compliance/document/test_language_policy.py`, then `poetry run python run_qa.py`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Documentation / Skill Changes
- [ ] `.agents/skills/init-session/SKILL.md`
- [ ] `.agents/skills/analyze-task-efficiency/SKILL.md`
- [ ] `.agents/skills/skill-creator/SKILL.md`
- [ ] `docs/engineering/guidelines/document/general_guideline.md`

#### Test Code Changes
- [ ] `tests/compliance/document/test_language_policy.py`

### 3. Execution Log / Notes

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Static Code Analysis & Compliance:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] All `SKILL.md` files pass language checks.

### 3. Test & Verification Output
```bash
# Output of successful QA run
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-152-logs.zip` and place it in the task directory.
- [ ] Update `Execution Logs Archive` metadata.
- [ ] Archive completed task.
