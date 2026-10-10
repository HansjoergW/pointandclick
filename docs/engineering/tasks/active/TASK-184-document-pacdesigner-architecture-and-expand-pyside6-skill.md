---
id: TASK-184
title: document-pacdesigner-architecture-and-expand-pyside6-skill
type: task
status: in_progress
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-184: Document pacdesigner in architecture specifications, update dependency graphs, tools guide, and expand pyside6-guide skill with Qt best practices and inspection commands."
tags: [task, harness_optimization, documentation, pacdesigner, pyside6, skills, architecture]
---

# TASK-184: Document pacdesigner Architecture and Expand PySide6 Skill

## metadata
- **Status:** IN_PROGRESS
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: [docs/product/requirements/](file:///c:/ieu/projects/pointAndClick/docs/product/requirements/)
  - Bug Report: [notes.txt: line 16](file:///c:/ieu/projects/pointAndClick/notes.txt#L16)
  - ADR (Architecture Decision Record): [docs/product/architecture/adr/](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/)
  - Active Guidelines: [docs/engineering/guidelines/document/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/document/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `44ac0d66-ee8a-41ab-898a-9ccc3f97b322`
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
Complete missing architectural documentation for `pacdesigner`, update dependency graphs and generators to encompass both `pacframework` and `pacdesigner`, and expand the local `pyside6-guide` skill. Provide comprehensive guidance on coordinate conversion (Arcade Y-up vs. Qt Y-down), DocumentContext state flow, subprocess preview execution, and Qt signal/slot best practices for agents and developers.

### 2. Functional & Technical Acceptance Criteria
- [x] Create `docs/product/architecture/subsystems/scene_designer.md` describing:
  - DocumentContext state container and change event flow
  - Coordinate system mapping (Game space bottom-left origin vs. Qt GraphicsView top-left origin)
  - 3-panel layout (Hierarchy Tree, Canvas Viewport, Inspector Panel)
  - Subprocess simulation and game preview execution
  - Modular Canvas Tool Architecture (`CanvasTool`, `SelectTool`, `AddVertexTool`, `HotspotCreationTool`)
- [x] Update `docs/product/architecture/tools.md` with a dedicated section on `pacdesigner`, detailing launch commands, arguments (`--project`, `--scene`), and workflow.
- [x] Update `docs/product/architecture/tech_stack.md`:
  - Add PySide6 (`pyside6>=6.8`) and pytest-qt (`pytest-qt>=4.4`) to Core and Testing tables.
  - Add `src/pacdesigner/` to Directory Structure diagram.
- [x] Update `docs/product/architecture/README.md`:
  - Remove legacy `pacframework/editor/` layer.
  - Document `pacdesigner` as standalone PySide6 scene editor tooling.
- [x] Update `docs/product/architecture/module_dependencies.md`:
  - Remove legacy `editor` references from Mermaid diagram and descriptions.
  - Add `pacdesigner` subsystem structure and its dependencies on `pacframework.core`.
- [x] Update dependency graph generators and output artifacts:
  - Update `scripts/generate_interactive_graph.py` and `scripts/generate_dependency_graph.py` to support analyzing `pacdesigner` alongside `pacframework`.
  - Regenerate `docs/product/architecture/dependency_graph.html` and `docs/product/architecture/module_dependencies_graph.md` with full `pacdesigner` package representation.
- [x] Expand `.agents/skills/pyside6-guide/SKILL.md` with:
  - Coordinate inversion best practices (`to_qt_coords`, `to_game_coords`)
  - Signal/slot connection patterns and lifetime rules
  - Headless test execution patterns with `pytest-qt` (`qapp`, `qtbot`)
  - Rules against widget teardown in signal handlers (preventing C++ memory faults)

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Documentation Alignment:**
  - Standard frontmatter on all markdown documents (`id`, `title`, `type`, `status`).
  - No broken links; embed ASCII or valid SVG diagrams following AGENTS.md SVG embedding rules.
- **Module Size Pre-Flight Check:**
  | Target File | Current LOC | Est. Post LOC | Decomposition Strategy |
  | :--- | :--- | :--- | :--- |
  | `docs/product/architecture/subsystems/scene_designer.md` | 0 (New) | ~110 | Modular markdown sections |
  | `docs/product/architecture/tools.md` | 84 | ~110 | Section additions |
  | `docs/product/architecture/tech_stack.md` | 83 | ~90 | Table updates |
  | `docs/product/architecture/README.md` | 204 | ~200 | Text cleanup & modernization |
  | `docs/product/architecture/module_dependencies.md` | 356 | ~370 | Mermaid diagram update |
  | `scripts/generate_interactive_graph.py` | 475 | ~500 | Multi-root analysis & pkg filters |
  | `scripts/generate_dependency_graph.py` | 110 | ~110 | Multi-root analysis & clusters |
  | `.agents/skills/pyside6-guide/SKILL.md` | 33 | ~60 | Content expansion |

- **Target Files & Work Packages:**
  - **WP1: Subsystem Architecture Specification**
    - Target: `docs/product/architecture/subsystems/scene_designer.md`
  - **WP2: Developer Tools & Tech Stack Updates**
    - Target: `docs/product/architecture/tools.md`, `docs/product/architecture/tech_stack.md`
  - **WP3: Engine Architecture README & Module Dependencies**
    - Target: `docs/product/architecture/README.md`, `docs/product/architecture/module_dependencies.md`
  - **WP4: Dependency Graph Generators & HTML/Mermaid Updates**
    - Target: `scripts/generate_interactive_graph.py`, `scripts/generate_dependency_graph.py`
    - Artifacts: `docs/product/architecture/dependency_graph.html`, `docs/product/architecture/module_dependencies_graph.md`
  - **WP5: PySide6 Agent Guide Expansion**
    - Target: `.agents/skills/pyside6-guide/SKILL.md`
  - **WP6: Verification & Quality Gate**
    - Verification: `poetry run python run_qa.py --preflight`

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Documentation & Scripts Changes
- [x] **Architecture Subsystem Docs**
  - [NEW] [scene_designer.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/subsystems/scene_designer.md)
  - [MODIFY] [tools.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/tools.md)
  - [MODIFY] [tech_stack.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/tech_stack.md)
  - [MODIFY] [README.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/README.md)
  - [MODIFY] [module_dependencies.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/module_dependencies.md)
- [x] **Dependency Graph Generators & Artifacts**
  - [MODIFY] [generate_interactive_graph.py](file:///c:/ieu/projects/pointAndClick/scripts/generate_interactive_graph.py)
  - [MODIFY] [generate_dependency_graph.py](file:///c:/ieu/projects/pointAndClick/scripts/generate_dependency_graph.py)
  - [REGEN] [dependency_graph.html](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/dependency_graph.html)
  - [REGEN] [module_dependencies_graph.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/module_dependencies_graph.md)
- [x] **Skills & Guides**
  - [MODIFY] [SKILL.md](file:///c:/ieu/projects/pointAndClick/.agents/skills/pyside6-guide/SKILL.md)

### 3. Execution Log / Notes
- **WP1:** Authored `docs/product/architecture/subsystems/scene_designer.md` covering DocumentContext signal flow, coordinate inversion mapping, canvas tool protocol, and subprocess preview architecture. (Commit: `c70c91d`)
- **WP2:** Documented `pacdesigner` CLI invocation in `tools.md` and registered PySide6 / pytest-qt / directory entry in `tech_stack.md`. (Commit: `ae7b002`)
- **WP3:** Cleaned up legacy `editor` layer from `README.md` and `module_dependencies.md`, replacing it with `pacdesigner` tooling layer and dependency arrows. (Commit: `1410d40`)
- **WP4:** Updated `generate_interactive_graph.py` and `generate_dependency_graph.py` to scan `src/pacdesigner` alongside `src/pacframework`, with color palette groups and filter checkboxes, regenerating `dependency_graph.html` and `module_dependencies_graph.md`. (Commit: `d9db03c`)
- **WP5:** Expanded `.agents/skills/pyside6-guide/SKILL.md` with coordinate conversion formulae, pytest-qt headless testing patterns, native dialog mocking, and teardown safety rules. (Commit: `39a5ddd`)
- **WP6:** Executed fast static pre-flight check passing 100% on Ruff format, Ruff lint, and Pyright across framework and demo game.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Static Code Analysis & Compliance:** `poetry run python run_qa.py --preflight`

### 2. Compliance Check
- [x] Markdown files pass formatting and link checks.
- [x] No empty lines in SVG tags if diagrams are included.

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure — PRE-FLIGHT STATIC CHECK
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
========================================================================
  Preflight static checks passed! Ready for targeted tests or full QA gate.
========================================================================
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
