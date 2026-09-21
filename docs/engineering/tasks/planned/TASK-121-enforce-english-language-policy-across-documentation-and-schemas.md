---
id: TASK-121
title: Enforce English Language Policy Across Documentation and Schemas
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: Establish automated compliance checks and guideline enforcement to ensure all architectural, engineering, and domain documentation under docs/ is written consistently in English.
tags: [task, documentation, compliance, language-policy, english]
conversation_id: "a4e48218-13dc-4cf4-9b93-068430368ab5"
references:
  requirement: null
  bug_report: null
  adr: null
  guidelines: docs/engineering/guidelines/documentation/documentation_guideline.md
---

# TASK-121: Enforce English Language Policy Across Documentation and Schemas

## metadata
- **Status:** PLANNED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: null
  - Bug Report: null
  - ADR: null
  - Active Guidelines: [docs/engineering/guidelines/documentation/documentation_guideline.md](../../../engineering/guidelines/documentation/documentation_guideline.md)
  - Notes Reference: [notes.txt](../../../notes.txt)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a4e48218-13dc-4cf4-9b93-068430368ab5`
  - **Design & Thought Log:** null
  - **Execution Logs Archive:** [TASK-121-logs.zip](./TASK-121-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures.
- 🔒 **Zero Positional Arguments Policy:** Enforce keyword-only arguments.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md`.
- 🧪 **Test-First & QA Gate:** Pass `poetry run python run_qa.py`.

---

## I. WHAT (Definition & Scope)

### 1. Goal
As identified in project directives and `notes.txt`, all documentation under `docs/` must strictly be in English. However, there are occasional German fragments or unverified files. This task introduces an automated compliance check and a review sweep across all markdown files under `docs/` to guarantee that all non-archive documentation is 100% in English.

### 2. Functional & Technical Acceptance Criteria
- [ ] Language policy rule documented in documentation guidelines.
- [ ] Compliance test `tests/compliance/documentation/test_language_policy.py` checks markdown files under `docs/product/`, `docs/domain/`, and `docs/engineering/` (excluding archived task chat transcripts if designated bilingual) for German vocabulary keywords or uses standard language detection.
- [ ] All existing non-compliant sections in `docs/` are translated to concise, professional English.
- [ ] 100% pass on `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Work Packages:**
  - **WP1: Language Policy Compliance Test & Guideline Rule**
  - **WP2: Documentation Audit & Translation Sweep**
  - **WP3: Quality Gate Verification**

---

## II. HOW (Implementation Log)
<!-- Populated during implementation -->

---

## III. QA (Validation & Quality Gate)
<!-- Populated during QA -->

---

## IV. Post-Implementation & Archiving
<!-- Populated during archiving -->
