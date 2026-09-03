---
id: TASK-002
title: Guideline Compliance Workflow
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: Implement a strict, automatable guideline and compliance workflow. This includes adding a meta-compliance coverage test that enforces all guideline checks are backed by tests, an AST-based module depe.
tags: [task, feature_implementation, guideline, compliance, workflow]
conversation_id: 59f3154d-0a1f-4be4-a2c7-a5d4a0befa1c
---

# TASK-002: Guideline Compliance Workflow

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [.agents/AGENTS.md](file:///c:/ieu/projects/pointAndClick/.agents/AGENTS.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `59f3154d-0a1f-4be4-a2c7-a5d4a0befa1c`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:** `n/a`

---

## I. WHAT (Definition & Scope)

### 1. Goal
Implement a strict, automatable guideline and compliance workflow. This includes adding a meta-compliance coverage test that enforces all guideline checks are backed by tests, an AST-based module dependency test for the layers, and update global/agent rules.

### 2. Functional & Technical Acceptance Criteria
- [x] `.agents/AGENTS.md` and `.rules/global_rules.md` specify the mandatory guideline creation workflow.
- [x] A new test `tests/compliance/test_guideline_coverage.py` parses all `docs/engineering/guidelines/` markdown files, extracts checklist items, and asserts that a corresponding compliance test is implemented in pytest.
- [x] A new test `tests/compliance/architecture/test_layers.py` parses Python files in `src/` to statically check that `framework` does not import `game` and that submodules follow allowed dependencies.
- [x] All QA checks (`poetry run python run_qa.py`) pass.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Meta-Test Design:**
  - Read guidelines markdown files.
  - Parse lines matching `| ID-C-XX | ... | Type | Reference |`.
  - Filter checklist items of `Type: Test` or `Type: Tool`.
  - Assert that at least one test in `tests/compliance/` is decorated with `@pytest.mark.compliance("ID-C-XX")` or has a test case/docstring containing it.
- **AST Parser Design:**
  - Read files under `src/framework` and `src/game`.
  - Use `ast.parse` and check `Import` / `ImportFrom` nodes.
  - Fail if framework code imports from `game`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Global Rules Update**
  - [MODIFY] [.agents/AGENTS.md](file:///c:/ieu/projects/pointAndClick/.agents/AGENTS.md)
  - [MODIFY] [.rules/global_rules.md](file:///c:/ieu/projects/pointAndClick/.rules/global_rules.md)
- [x] **Component: Compliance Verification Tests**
  - [NEW] [test_guideline_coverage.py](file:///c:/ieu/projects/pointAndClick/tests/compliance/test_guideline_coverage.py)
  - [NEW] [test_layers.py](file:///c:/ieu/projects/pointAndClick/tests/compliance/architecture/test_layers.py)

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/`
- [x] **Static Code Analysis:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Verification tests are in place.

### 3. Test & Verification Output
```bash
27 files already formatted
All checks passed!
============================= 13 passed in 0.17s ==============================
  [PASS]  Ruff Format Check
  [PASS]  Ruff Lint Check
  [PASS]  Pyright Type Check
  [PASS]  Pytest + Coverage
```

---

## IV. Post-Implementation & Archiving
- [x] Zip the conversation log folder to `TASK-002-logs.zip`.
- [x] Move the completed task markdown file to archive directory.
