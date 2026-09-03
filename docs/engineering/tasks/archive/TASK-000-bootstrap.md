---
id: TASK-000
title: Initialize ASE Framework
type: task
status: completed
task_type: REFACTORING
description: Initialize the repository with the Agentic Software Engineering (ASE) Framework folder structures, configuration files, and standard templates.
tags: [task, refactoring, bootstrap]
conversation_id: 59f3154d-0a1f-4be4-a2c7-a5d4a0befa1c
---

# TASK-000: Initialize ASE Framework

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** None
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `59f3154d-0a1f-4be4-a2c7-a5d4a0befa1c`
  - **Execution Logs Archive:** `n/a`

---

## I. WHAT (Definition & Scope)

### 1. Goal
Initialize the repository with the Agentic Software Engineering (ASE) Framework folder structures, configuration files, and standard templates.

### 2. Functional & Technical Acceptance Criteria
- [x] Folder structures (`docs/`, `.agents/skills/`, `.rules/`, `tests/compliance/`) are created.
- [x] Merged `.agents/AGENTS.md` is deployed.
- [x] Global rules `.rules/global_rules.md` is deployed.
- [x] Core task loop skills are provisioned in `.agents/skills/`.

### 3. Architecture & Design Specification (The "Design-Freeze")
We deploy standard configuration templates and copy existing skills from the framework skill catalog.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] Followed standard ASE directory guidelines (using `docs/` instead of `doc/` to align with the pre-existing structure).

### 2. Implementation Checklist & Files Changed
- [x] **Component: Architecture Configuration**
  - [NEW] `.agents/AGENTS.md` (Merged with previous directives)
  - [NEW] `.rules/global_rules.md`
  - [NEW] `docs/engineering/tasks/task_template.md`
  - [NEW] `docs/product/requirements/requirement_template.md`
  - [NEW] `docs/engineering/adr/adr_template.md`
  - [NEW] `docs/domain/glossary.md`
  - [NEW] `docs/domain/domain_rules.md`

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
Manual checking that all files are in place.

### 2. Compliance Check
- [x] Checked directories.
- [x] Placed TASK-000 under `docs/engineering/tasks/archive/`.
