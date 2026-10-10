---
id: TASK-184
title: document-pacdesigner-architecture-and-expand-pyside6-skill
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-184: Document pacdesigner in architecture specifications and tools guide, and expand pyside6-guide skill with Qt best practices and inspection commands."
tags: [task, harness_optimization, documentation, pacdesigner, pyside6, skills]
---

# TASK-184: Document pacdesigner Architecture and Expand PySide6 Skill

## metadata
- **Status:** PLANNED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: [docs/product/requirements/](file:///c:/ieu/projects/pointAndClick/docs/product/requirements/)
  - Bug Report: None
  - ADR (Architecture Decision Record): [docs/product/architecture/adr/](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/)
  - Active Guidelines: [docs/engineering/guidelines/document/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/document/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `0b9c6be2-ca6f-42ea-a9ca-52cdee1e393e`
  - **Design & Thought Log:** [TASK-184-thoughts.md](file:///c:/ieu/projects/pointAndClick/scratch/TASK-184-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-184-logs.zip](./TASK-184-logs.zip) (Created during archiving)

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
Complete missing architectural documentation for `pacdesigner` and expand the local `pyside6-guide` skill. Provide comprehensive guidance on coordinate conversion (Arcade Y-up vs. Qt Y-down), DocumentContext state flow, subprocess preview execution, and Qt signal/slot best practices for agents and developers.

### 2. Functional & Technical Acceptance Criteria
- [ ] Create `docs/product/architecture/subsystems/scene_designer.md` describing:
  - DocumentContext state container and change event flow
  - Coordinate system mapping (Game space bottom-left origin vs. Qt GraphicsView top-left origin)
  - 3-panel layout (Hierarchy Tree, Canvas Viewport, Inspector Panel)
  - Subprocess simulation and game preview execution
- [ ] Update `docs/product/architecture/tools.md` with a dedicated section on `pacdesigner`, detailing launch commands, arguments (`--project`, `--scene`), and workflow.
- [ ] Expand `.agents/skills/pyside6-guide/SKILL.md` with:
  - Coordinate inversion best practices (`to_qt_coords`, `to_game_coords`)
  - Signal/slot connection patterns and lifetime rules
  - Headless test execution patterns with `pytest-qt` (`qapp`, `qtbot`)
  - Rules against widget teardown in signal handlers (preventing C++ memory faults)

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Documentation Alignment:**
  - Standard frontmatter on all markdown documents (`id`, `title`, `type`, `status`).
  - No broken links; embed ASCII or valid SVG diagrams following AGENTS.md SVG embedding rules.
- **Target Files & Work Packages:**
  - **WP1: Subsystem Architecture Specification**
    - Target: `docs/product/architecture/subsystems/scene_designer.md`
  - **WP2: Developer Tools Documentation**
    - Target: `docs/product/architecture/tools.md`
  - **WP3: PySide6 Agent Guide Expansion**
    - Target: `.agents/skills/pyside6-guide/SKILL.md`
  - **WP4: Verification & Quality Gate**
    - Verification: `poetry run python run_qa.py --preflight`

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Documentation Changes
- [ ] **Architecture Subsystem Docs**
  - [NEW] [scene_designer.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/subsystems/scene_designer.md)
  - [MODIFY] [tools.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/tools.md)
- [ ] **Skills & Guides**
  - [MODIFY] [SKILL.md](file:///c:/ieu/projects/pointAndClick/.agents/skills/pyside6-guide/SKILL.md)

### 3. Execution Log / Notes
*(To be recorded during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Static Code Analysis & Compliance:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Markdown files pass formatting and link checks.
- [ ] No empty lines in SVG tags if diagrams are included.

### 3. Test & Verification Output
```bash
# Terminal output will be pasted here upon task completion
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **Turns & Steps:** [Turns / Tool Calls]
- **Tool Distribution:** [Tool Percentages]
- **Code Churn:** [Lines added/deleted/net]

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:** None
- **Inspection Loops:** None

### 3. Detected Recurrences & Lessons Evaluated
- None

### 4. Actionable Lessons Learned for Repository
- None

---

## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-184-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
