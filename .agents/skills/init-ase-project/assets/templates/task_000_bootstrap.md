# TASK-000: Initialize ASE Framework

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** None
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `n/a`
  - **Execution Logs Archive:** `n/a`

---

## I. WHAT (Definition & Scope)

### 1. Goal
Initialize the repository with the Agentic Software Engineering (ASE) Framework folder structures, configuration files, and standard templates.

### 2. Functional & Technical Acceptance Criteria
- [x] Folder structures (`doc/`, `.agents/skills/`, `.rules/`, `tests/compliance/`) are created.
- [x] `AGENT.md` is deployed in the project root.
- [x] Global rules `.rules/global_rules.md` is deployed.
- [x] Core task loop skills are provisioned in `.agents/skills/`.

### 3. Architecture & Design Specification (The "Design-Freeze")
We deploy standard configuration templates and copy existing skills from the framework skill catalog.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] Followed standard ASE directory guidelines.

### 2. Implementation Checklist & Files Changed
- [x] **Component: Architecture Configuration**
  - [NEW] `AGENT.md`
  - [NEW] `.rules/global_rules.md`
  - [NEW] `doc/engineering/tasks/task_template.md`
  - [NEW] `doc/product/requirements/requirement_template.md`
  - [NEW] `doc/engineering/adr/adr_template.md`
  - [NEW] `doc/domain/glossary.md`
  - [NEW] `doc/domain/domain_rules.md`

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
Manual checking that all files are in place.

### 2. Compliance Check
- [x] Checked directories.
- [x] Placed TASK-000 under `doc/engineering/tasks/archive/`.
