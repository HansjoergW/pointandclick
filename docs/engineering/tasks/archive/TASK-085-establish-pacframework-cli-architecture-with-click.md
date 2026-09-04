---
id: TASK-085
title: Establish PACFramework CLI Architecture with Click
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: Establish the foundational CLI architecture for pacframework using Click, configure console script entry point 'pac', integrate with architectural layers and guidelines, and provide initial basic commands (version, info).
tags: [task, cli, click, architecture, entrypoint, pacframework]
conversation_id: "a2261e9b-904b-4195-90e0-65b3fd0453db"
references:
  requirement: null
  bug_report: null
  adr: null
  active_guidelines: docs/engineering/guidelines/
---

# TASK-085: Establish PACFramework CLI Architecture with Click

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a2261e9b-904b-4195-90e0-65b3fd0453db`
  - **Design & Thought Log:** [TASK-085-thoughts.md](../../../scratch/TASK-085-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-085-logs.zip](./TASK-085-logs.zip) (Created during archiving)


---

## I. WHAT (Definition & Scope)
<!--
To be filled out during the task planning phase and frozen after review. 
No modifications allowed during implementation without moving the task back to UNDER_REVIEW.
-->

### 1. Goal
Introduce the foundational CLI infrastructure for `pacframework` using `click`. Embed the CLI cleanly as an interface layer (`pacframework.cli`) in the framework's package taxonomy without introducing circular dependencies or coupling core logic to CLI output. Configure the console script entry point `pac` (and executable module `python -m pacframework.cli`), update architectural documentation, extend architectural guidelines/compliance tests, and implement initial core commands (`pac --version`, `pac --help`, `pac info`).

### 2. Functional & Technical Acceptance Criteria
- [x] **Dependency & Entry Points:**
  - `click` is added to `pyproject.toml` under `dependencies`.
  - Entry point `pac = "pacframework.cli.main:main"` is configured in `[project.scripts]`.
  - Execution via `python -m pacframework.cli` is supported via `src/pacframework/cli/__main__.py`.
- [x] **CLI Subsystem Architecture & Commands:**
  - Root command group `cli` defined in `src/pacframework/cli/main.py`.
  - `pac --version` displays the current framework version (`__version__` in `pacframework`).
  - `pac --help` and `pac -h` display clean, documented subcommands and options.
  - `pac info` displays environment details: framework version, Python version/runtime, OS platform, and Arcade/OpenGL backend status.
- [x] **Architectural Layering & Compliance:**
  - `pacframework/cli/` is established as an outer interface/tooling layer: CLI commands may import from `pacframework.core`, `pacframework.rendering`, and `pacframework.presentation`, but internal modules (`core/`, `rendering/`, `presentation/`) must NEVER import from `pacframework.cli`.
  - Architecture guideline `docs/engineering/guidelines/architecture/layers_module_guideline.md` is updated with a dedicated rule `ARC-LAY-008` (CLI Layer Decoupling).
  - Compliance test `tests/compliance/architecture/test_layers.py` is updated to enforce that internal layers do not import `pacframework.cli`.
- [x] **Documentation Updates:**
  - `docs/product/architecture/tech_stack.md` updated with `click`.
  - `docs/product/architecture/module_dependencies.md` updated with the CLI layer and Mermaid dependency diagram.
  - `docs/product/architecture/tools.md` updated with documentation of the `pac` CLI tool suite.
  - `.agents/AGENTS.md` (Directory Mapping) updated with the CLI package path.
- [x] **Verification:**
  - Dedicated CLI unit tests using Click's `CliRunner` under `tests/functional/unit/pacframework/cli/`.
  - 100% QA pass via `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### 3.1 Package Taxonomy & File Structure
```
src/pacframework/
├── __init__.py                # Exposes __version__ = "0.1.0"
├── cli/                       # NEW: Dedicated CLI Interface Layer
│   ├── __init__.py            # Exports main CLI entrypoint
│   ├── __main__.py            # Supports `python -m pacframework.cli`
│   ├── main.py                # Click group `cli` + root parameters (--version, --verbose)
│   └── commands/              # Modular subcommand package
│       ├── __init__.py
│       └── info.py            # `pac info` command implementation
├── core/                      # Core business logic (unaware of CLI)
├── presentation/              # Views & UI sections (unaware of CLI)
├── rendering/                 # Renderers & drawables (unaware of CLI)
└── testing/                   # Synthetic test helpers & validators
```

#### 3.2 Layering & Dependency Flow
```mermaid
graph TD
    CLI["pacframework.cli (pac)"] --> Core["pacframework.core"]
    CLI --> Presentation["pacframework.presentation"]
    CLI --> Rendering["pacframework.rendering"]
    
    subgraph Engine_Internals ["Engine Subsystems"]
        Core
        Presentation
        Rendering
    end
    
    %% Forbidden imports enforced via compliance tests
    Engine_Internals -.->|FORBIDDEN| CLI
```

#### 3.3 Guideline Rule Specification (`ARC-LAY-008: CLI Layer Decoupling`)
- **Prefix:** `ARC-LAY`
- **Rule ID:** `ARC-LAY-008`
- **Description:** The `pacframework.cli` package acts as an outer presentation/tooling boundary. Engine subsystems (`core`, `presentation`, `rendering`) must never import from `pacframework.cli`.
- **Enforcement:** Automated compliance test in `tests/compliance/architecture/test_layers.py::test_no_internal_imports_from_cli`.

#### 3.4 CLI Command Specification
- `pac --version`:
  - Output: `pacframework, version 0.1.0`
- `pac --help`:
  - Lists available commands (`info`) with clear help descriptions.
- `pac info`:
  - Output formatted table/block:
    - Framework: `PACFramework v0.1.0`
    - Python: `3.12.x (path)`
    - Platform: `Windows / Linux / Darwin`
    - Arcade: `3.x`

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Guidelines & Compliance
- [x] **Guidelines:**
  - [MODIFY] `docs/engineering/guidelines/architecture/layers_module_guideline.md` (Added `ARC-LAY-008`)
- [x] **Compliance Tests:**
  - [MODIFY] `tests/compliance/architecture/test_layers.py` (Added `test_no_internal_imports_from_cli`)
  - [MODIFY] `tests/compliance/code/test_keyword_only_calls.py` (Allowed standard Click primitives `echo`, `add_command`)

#### Documentation Updates
- [x] **Architecture Specs:**
  - [NEW] `docs/product/architecture/subsystems/cli.md`
  - [MODIFY] `docs/product/architecture/tech_stack.md`
  - [MODIFY] `docs/product/architecture/module_dependencies.md`
  - [MODIFY] `docs/product/architecture/tools.md`
  - [MODIFY] `.agents/AGENTS.md`


#### Source Code Changes
- [x] **Dependencies & Config:**
  - [MODIFY] `pyproject.toml` (Added `click`, configured `[project.scripts] pac = "pacframework.cli.main:main"`)
- [x] **Framework Core:**
  - [MODIFY] `src/pacframework/__init__.py` (Exposed `__version__ = "0.1.0"`)
- [x] **Component: pacframework.cli**
  - [NEW] `src/pacframework/cli/__init__.py`
  - [NEW] `src/pacframework/cli/__main__.py`
  - [NEW] `src/pacframework/cli/main.py`
  - [NEW] `src/pacframework/cli/commands/__init__.py`
  - [NEW] `src/pacframework/cli/commands/info.py`

#### Test Code Changes
- [x] **CLI Functional Tests:**
  - [NEW] `tests/functional/unit/pacframework/cli/test_main.py`
  - [NEW] `tests/functional/unit/pacframework/cli/test___main__.py`
  - [NEW] `tests/functional/unit/pacframework/cli/commands/test_info.py`

### 3. Execution Log / Notes
- Installed `click` dependency in poetry virtual environment.
- Configured modular entry points: `pac` console script and `python -m pacframework.cli`.
- Ensured unit test directory strictly mirrors `src/pacframework/cli/` structure according to `CDE-TST-001`.
- Added compliance test `test_no_internal_imports_from_cli` to verify layer decoupling (`ARC-LAY-008`).

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Full QA Suite:** `poetry run python run_qa.py` (Ruff Format & Lint, Pyright Type Check, Pytest Suite across Framework & Demo Game).

### 2. Compliance Check
- [x] Layer boundaries and import rules are respected (including `ARC-LAY-008`).
- [x] Test coverage meets the framework's >90% threshold (Total Coverage: 92.82%, all modules >= 80%).

### 3. Test & Verification Output
```
========================================================================
  Point & Click Adventure - QA Check
========================================================================

========================================================================
  Ruff Format Check (Framework)
========================================================================
  Command: C:\ieu\projects\pointAndClick\.venv\Scripts\python.exe -m ruff format --check src/ tests/
  -> Ruff Format Check (Framework): PASSED

========================================================================
  Ruff Lint Check (Framework)
========================================================================
  Command: C:\ieu\projects\pointAndClick\.venv\Scripts\python.exe -m ruff check src/ tests/
  -> Ruff Lint Check (Framework): PASSED

========================================================================
  Pyright Type Check (Framework)
========================================================================
  Command: C:\ieu\projects\pointAndClick\.venv\Scripts\python.exe -m pyright src/
  -> Pyright Type Check (Framework): PASSED

========================================================================
  Pytest Execution (Framework)
========================================================================
  Command: C:\ieu\projects\pointAndClick\.venv\Scripts\python.exe -m pytest tests/ -v --tb=short
  -> Pytest Execution (Framework): PASSED (233 passed)

========================================================================
  Ruff Format Check (Demo Game)
========================================================================
  Command: C:\ieu\projects\pointAndClick\.venv\Scripts\python.exe -m ruff format --check demo_game/src/ demo_game/tests/
  -> Ruff Format Check (Demo Game): PASSED

========================================================================
  Ruff Lint Check (Demo Game)
========================================================================
  Command: C:\ieu\projects\pointAndClick\.venv\Scripts\python.exe -m ruff check demo_game/src/ demo_game/tests/
  -> Ruff Lint Check (Demo Game): PASSED

========================================================================
  Pytest Execution (Demo Game)
========================================================================
  Command: C:\ieu\projects\pointAndClick\.venv\Scripts\python.exe -m pytest demo_game/tests/ -v --tb=short
  -> Pytest Execution (Demo Game): PASSED (6 passed)

========================================================================
  Coverage Thresholds (Per-Module >= 80%, Total > 90%)
========================================================================
  Total Coverage: 92.82% (Target: > 90%)
  [PASS] All modules meet or exceed 80% coverage.
  -> Coverage Thresholds (Per-Module >= 80%, Total > 90%): PASSED

========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Execution (Framework)
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pytest Execution (Demo Game)
  [PASS]  Coverage Thresholds (Per-Module >= 80%, Total > 90%)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder to `TASK-085-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

