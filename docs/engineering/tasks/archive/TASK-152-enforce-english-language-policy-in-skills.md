---
id: TASK-152
title: Enforce English Language Policy Across All Skills and Migrate Legacy German Templates
type: task
status: COMPLETED
task_type: HARNESS_OPTIMIZATION
description: Audit and update skill guidelines, skills documentation, and local SKILL.md templates to strictly enforce English across all agent skills, eliminating German prompt/response drift.
tags: [task, skills, language-policy, english, localization, constitution]
conversation_id: "32d842f5-fa20-41b6-a0a0-bca9f9fab064"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-152: Enforce English Language Policy Across All Skills and Migrate Legacy German Templates

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:**
  - Active Guidelines: [docs/engineering/guidelines/document/general_guideline.md](../../guidelines/document/general_guideline.md) (DOC-GEN-003)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `32d842f5-fa20-41b6-a0a0-bca9f9fab064`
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
- [x] Update `init-session/SKILL.md` output template from German (`### 🧭 Projekt-Status & Orientierung...`) to English (`### 🧭 Project Status & Orientation...`).
- [x] Update `analyze-task-efficiency/SKILL.md` output template from German (`### 📊 Task-Effizienz-Analyse...`) to English (`### 📊 Task Efficiency Analysis...`).
- [x] Update `skill-creator/SKILL.md` to explicitly state that all new skills, descriptions, and markdown output templates must be written exclusively in English, and output templates must mandate English responses.
- [x] Update interactive skills (`review-task`, `compliance-check`, `query-task-history`) to explicitly specify providing reports and summaries in English.
- [x] Update `docs/engineering/guidelines/document/general_guideline.md` under `DOC-GEN-003` to encompass `.agents/skills/**/SKILL.md`.
- [x] Update compliance test `tests/compliance/document/test_language_policy.py` to assert that all `SKILL.md` files under `.agents/skills/` comply with the English language policy outside trigger phrase descriptions.
- [x] Full QA test suite passes via `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Layer Allocation:** Compliance tests (`tests/compliance/document/`), guidelines (`docs/engineering/guidelines/document/`), agent skills (`.agents/skills/`). No production source code (`src/pacframework/`) changes.
- **Work Packages:**
  - **WP1: Audit and Migrate Existing Skill Templates**
    - Target files:
      - `.agents/skills/init-session/SKILL.md`
      - `.agents/skills/analyze-task-efficiency/SKILL.md`
      - `.agents/skills/query-task-history/SKILL.md`
      - `.agents/skills/review-task/SKILL.md`
      - `.agents/skills/compliance-check/SKILL.md`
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
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Documentation / Skill Changes
- [x] `.agents/skills/init-session/SKILL.md`
- [x] `.agents/skills/analyze-task-efficiency/SKILL.md`
- [x] `.agents/skills/query-task-history/SKILL.md`
- [x] `.agents/skills/review-task/SKILL.md`
- [x] `.agents/skills/compliance-check/SKILL.md`
- [x] `.agents/skills/skill-creator/SKILL.md`
- [x] `docs/engineering/guidelines/document/general_guideline.md`

#### Test Code Changes
- [x] `tests/compliance/document/test_language_policy.py`

### 3. Execution Log / Notes
- WP1: Migrated `init-session` and `analyze-task-efficiency` response templates to English. Migrated `query-task-history` template. Added explicit English response directives to `review-task` (Step 6) and `compliance-check` (Step 4).
- WP2: Added mandatory English Language Policy section and output template rule to `skill-creator/SKILL.md`. Updated `DOC-GEN-003` in `docs/engineering/guidelines/document/general_guideline.md` with checklist rule `DOC-GEN-003-C-02`.
- WP3: Implemented `test_all_skills_are_in_english()` in `tests/compliance/document/test_language_policy.py` decorated with `@pytest.mark.compliance("DOC-GEN-003-C-02")`. Updated test index. Ran full QA suite successfully.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Static Code Analysis & Compliance:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] All `SKILL.md` files pass language checks.

### 3. Test & Verification Output
```
========================================================================
  Point & Click Adventure FULL QA CHECK
========================================================================
  SUMMARY (76.40s elapsed)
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
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-152-logs.zip` and place it in the task directory.
- [ ] Update `Execution Logs Archive` metadata.
- [ ] Archive completed task.
