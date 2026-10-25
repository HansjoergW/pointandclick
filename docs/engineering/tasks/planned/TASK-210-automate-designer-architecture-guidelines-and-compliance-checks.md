---
id: TASK-210
title: automate-designer-architecture-guidelines-and-compliance-checks
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-210: Convert Agent-only checklist items in designer_architecture_guideline.md to automated compliance tests."
tags: [task, harness_optimization, compliance, pacdesigner, guidelines, ast]
---

# TASK-210: Automate Designer Architecture Guidelines and Compliance Checks

## metadata
- **Status:** PLANNED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:**
  - Active Guidelines: [docs/engineering/guidelines/architecture/designer_architecture_guideline.md](../../guidelines/architecture/designer_architecture_guideline.md)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `162f74cb-0baf-492d-85c2-aeed51540dd8`
  - **Implementation Conversation ID:** None
  - **Retrospective Conversation ID:** None
  - **Design & Thought Log:** None
  - **Execution Logs Archive:**
    - Preparation Logs: None
    - Implementation Logs: None
    - Retrospective Logs: None

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Currently, `docs/engineering/guidelines/architecture/designer_architecture_guideline.md` contains checklist rules marked mostly as `Type: Agent` (`DES-ARC-001-C-01`, `DES-ARC-002-C-01`, `DES-ARC-003-C-01`, `DES-ARC-004-C-01`, `DES-ARC-004-C-02`), which cannot be verified automatically in the CI pipeline or pre-flight checks. This task implements automated compliance tests in `tests/compliance/` (e.g. AST inspection of direct scene mutation, layer boundary checks, and layout delegation) and updates the guideline to `Type: Test` / `Type: Tool`.

### 2. Functional & Technical Acceptance Criteria
- [ ] Layer isolation rule `DES-ARC-001` is strictly tested: no module in `src/pacframework/` or `demo_game/` imports `pacdesigner`.
- [ ] State decoupling rule `DES-ARC-002` is tested via AST: UI components in `src/pacdesigner/` do not directly mutate scene models (`SceneModel`, `SceneryModel`, etc.) without routing via `DocumentContext` or `QUndoCommand`.
- [ ] Framework layout reuse rule `DES-ARC-004` is tested via AST: `pacdesigner.canvaspane` elements delegate bounding box and placement calculations to `pacframework.rendering.layout`.
- [ ] `docs/engineering/guidelines/architecture/designer_architecture_guideline.md` checklist items are updated from `Type: Agent` to `Type: Test`, linking to their concrete compliance test files.
- [ ] All new tests pass under `poetry run pytest tests/compliance/`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Target Files & Work Packages:**
  - **WP1: Compliance Test Implementations**
    - Tests: `tests/compliance/architecture/test_designer_architecture_compliance.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - **WP2: Guideline Documentation Synchronization**
    - Document: `docs/engineering/guidelines/architecture/designer_architecture_guideline.md`
    - Verification: Full QA run -> `git commit`
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `docs/engineering/guidelines/architecture/designer_architecture_guideline.md` | Doc | 54 | +20 | Keep (<100 LOC) |
  | `tests/compliance/architecture/test_designer_architecture_compliance.py` | Test | 0 (New) | +150 | Keep (<250 LOC) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed
*(To be populated during implementation)*

### 3. Execution Log / Notes
*(To be populated during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] Compliance Tests: `poetry run pytest tests/compliance/architecture/test_designer_architecture_compliance.py`
- [ ] Monolithic Quality Gate: `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] All checklist items have valid compliance test decorators `@pytest.mark.compliance(...)`.

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **Turns & Steps:** TBD
- **Tool Distribution:** TBD
- **Code Churn:** TBD

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:** TBD
- **Inspection Loops:** TBD

### 3. Detected Recurrences & Lessons Evaluated
- TBD

### 4. Actionable Lessons Learned for Repository
- None

---

## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-210-logs.zip`.
- [ ] Update the `Execution Logs Archive` link.
- [ ] Commit the completed task markdown file and the zipped logs archive.
