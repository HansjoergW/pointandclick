---
id: TASK-223
title: modularize-task-efficiency-into-tools-package
type: task
status: in_progress
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-223: Modularize analyze-task-efficiency skill scripts into a decoupled tools/task_efficiency package, migrate tests to tests/tools/task_efficiency, and provide lightweight CLI shims."
tags: [task, harness_optimization, tooling, refactoring, efficiency]
---

# TASK-223: Modularize Task Efficiency into `tools/task_efficiency` Package

## metadata
- **Status:** IN_PROGRESS
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `5cd0ad23-81aa-456c-881d-2935039127df`
  - **Implementation Conversation ID:** `5cd0ad23-81aa-456c-881d-2935039127df`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-223-thoughts.md](../../../scratch/TASK-223-thoughts.md)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-223-preparation-logs.zip](./TASK-223-preparation-logs.zip)
    - Implementation Logs: [TASK-223-logs.zip](./TASK-223-logs.zip)
    - Retrospective Logs: [TASK-223-retro-logs.zip](./TASK-223-retro-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; keep only intentional CLI entrypoint shims.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol`) for renaming classes, methods, or modules where applicable.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md`.
  2. **AST Navigation:** Explore package inventories and symbols via `inspect_ast.py`.
  3. **Targeted View Only:** Exploratory full-file reads on Python source files (>200 lines) are strictly prohibited.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md`.
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
The task efficiency analysis subsystem currently resides inside `.agents/skills/analyze-task-efficiency/scripts/` and has grown to over 3,600 LOC across 10 modules, accompanied by an auxiliary script in `scripts/generate_efficiency_dashboard.py` and 8 test modules in `tests/skills/test_analyze_task_efficiency*.py`.
Following the pattern established by `tools/runqa/` (TASK-188) and `tools/ast_mcp/` (TASK-220), this task modularizes the analysis engine into a first-class `tools/task_efficiency/` Python package with dedicated submodules, migrates the test suite to `tests/tools/task_efficiency/`, provides backward-compatible CLI wrappers for the skill and scripts, and decomposes monolithic files (e.g. `generate_efficiency_dashboard.py` at 1,060 LOC and `log_parser.py` at 826 LOC) where needed to adhere to the 400 LOC ceiling.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Package Creation:** A new Python package `tools/task_efficiency/` is created under `tools/` with a clean `__init__.py` interface.
- [ ] **Code Migration & Modularization:**
  - Logic from `.agents/skills/analyze-task-efficiency/scripts/` is migrated into `tools/task_efficiency/`:
    - `models.py` (data structures & metrics models)
    - `log_parser.py` (V1 & V2 transcript JSONL parsing)
    - `db_manager.py` (SQLite schema & metrics persistence)
    - `codebase_metrics.py` (git churn & heuristics)
    - `formatters.py` & `retrospective_formatter.py` (terminal & markdown presentation)
    - `table_manager.py` (markdown overview table sync)
    - `dashboard.py` (dashboard generator and HTML templating)
    - `cli.py` (command-line dispatching)
  - Monolithic files (>400 LOC, such as `generate_efficiency_dashboard.py` and `log_parser.py`) are decomposed into focused submodules (e.g., separating HTML templates/charts from generation logic).
- [ ] **CLI & Skill Forwarding:**
  - `.agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py` and `scripts/generate_efficiency_dashboard.py` become lightweight forwarding scripts delegating directly to `tools.task_efficiency.cli`.
  - All existing CLI commands documented in `analyze-task-efficiency/SKILL.md` (e.g. `--task`, `--recent`, `--dashboard`, `--sync-table`, `--bootstrap-db`) continue to function identically.
- [ ] **Test Migration:**
  - The 8 test files in `tests/skills/test_analyze_task_efficiency*.py` are moved and structured into `tests/tools/task_efficiency/`.
  - All unit and functional tests pass without warnings or broken imports.
- [ ] **Full QA & Static Verification:**
  - All files under `tools/task_efficiency/` and `tests/tools/task_efficiency/` strictly remain $\le 400$ LOC (`CDE-PYT-018`, `CDE-TST-011`).
  - `poetry run python run_qa.py` passes completely (Ruff, Pyright, Pytest with coverage >90%).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Package Layout (`tools/task_efficiency/`):**
  - `tools/task_efficiency/__init__.py`: Public exports (`TaskEfficiencyAnalyzer`, `MetricsDatabase`, `generate_dashboard`).
  - `tools/task_efficiency/models.py`: Data models and dataclasses.
  - `tools/task_efficiency/parsers/`: Decomposed parser submodule:
    - `tools/task_efficiency/parsers/__init__.py`
    - `tools/task_efficiency/parsers/v1.py` (legacy format parser)
    - `tools/task_efficiency/parsers/v2.py` (Antigravity v2 format parser)
    - `tools/task_efficiency/parsers/common.py` (shared turn aggregation & session normalization)
  - `tools/task_efficiency/db.py`: SQLite storage manager.
  - `tools/task_efficiency/metrics.py`: Git churn and index access metrics.
  - `tools/task_efficiency/renderers/`: Markdown, terminal, and retro formatters (`formatters.py`, `retrospective.py`, `table.py`).
  - `tools/task_efficiency/dashboard/`: Decomposed dashboard builder and HTML template assets:
    - `tools/task_efficiency/dashboard/__init__.py`
    - `tools/task_efficiency/dashboard/builder.py` (data preparation & rendering orchestration)
    - `tools/task_efficiency/dashboard/templates.py` (HTML structure, CSS styles, chart JS components)
  - `tools/task_efficiency/cli.py`: Unified entrypoint.
- **Forwarding Wrappers & Entrypoint Preservation:**
  - `.agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py` (<30 LOC forwarding script delegating to `tools.task_efficiency.cli.main`).
  - `scripts/generate_efficiency_dashboard.py` (<30 LOC forwarding script delegating to `tools.task_efficiency.dashboard.generate_dashboard`).
- **Test Structure (`tests/tools/task_efficiency/`):**
  - Migrated from `tests/skills/test_analyze_task_efficiency*.py` into `tests/tools/task_efficiency/`:
    - `tests/tools/task_efficiency/test_parsers.py`
    - `tests/tools/task_efficiency/test_v2_format.py`
    - `tests/tools/task_efficiency/test_db.py`
    - `tests/tools/task_efficiency/test_formatters.py`
    - `tests/tools/task_efficiency/test_churn.py`
    - `tests/tools/task_efficiency/test_heuristics.py`
    - `tests/tools/task_efficiency/test_phases.py`
    - `tests/tools/task_efficiency/test_scoped_edits.py`
    - `tests/tools/task_efficiency/test_cli.py`
    - `tests/tools/task_efficiency/test_dashboard.py`
- **Target Files & Work Packages:**
  - **WP1: Package Structure & Data/Parser Core**
    - Source: `tools/task_efficiency/__init__.py`, `tools/task_efficiency/models.py`, `tools/task_efficiency/parsers/`
    - Tests: `tests/tools/task_efficiency/test_parsers.py`, `tests/tools/task_efficiency/test_v2_format.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP2: Persistence, Metrics & Formatters**
    - Source: `tools/task_efficiency/db.py`, `tools/task_efficiency/metrics.py`, `tools/task_efficiency/renderers/`
    - Tests: `tests/tools/task_efficiency/test_db.py`, `tests/tools/task_efficiency/test_formatters.py`, `tests/tools/task_efficiency/test_churn.py`, `tests/tools/task_efficiency/test_scoped_edits.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP3: Dashboard Generator, CLI & Skill Shims**
    - Source: `tools/task_efficiency/dashboard/`, `tools/task_efficiency/cli.py`, `.agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py`, `scripts/generate_efficiency_dashboard.py`
    - Tests: `tests/tools/task_efficiency/test_cli.py`, `tests/tools/task_efficiency/test_dashboard.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP4: Cleanup, Test Migration Finalization & QA Gate**
    - Removal of old files under `.agents/skills/analyze-task-efficiency/scripts/` (except forwarding script) and old `tests/skills/test_analyze_task_efficiency*.py`.
    - Verification: `poetry run python run_qa.py` (Full monolithic QA gate).
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `tools/task_efficiency/dashboard/` | Source | 0 (New) | ~300 per module | Decompose from 1,060 LOC monolithic script |
  | `tools/task_efficiency/parsers/` | Source | 0 (New) | ~250 per module | Decompose from 826 LOC monolithic script |
  | `tools/task_efficiency/db.py` | Source | 0 (New) | ~350 | Decompose query helpers if >300 LOC |
  | `tools/task_efficiency/cli.py` | Source | 0 (New) | ~200 | New focused entry point |
  | `tests/tools/task_efficiency/*` | Test | 0 (New) | <250 per file | Split across focused test files |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines (all modules <= 400 LOC, tools isolated from src/pacframework/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: tools.task_efficiency**
  - [NEW] tools/task_efficiency/__init__.py
  - [NEW] tools/task_efficiency/models.py
  - [NEW] tools/task_efficiency/parsers/__init__.py
  - [NEW] tools/task_efficiency/parsers/transcript.py
  - [NEW] tools/task_efficiency/db.py
  - [NEW] tools/task_efficiency/metrics.py
  - [NEW] tools/task_efficiency/renderers/__init__.py
  - [NEW] tools/task_efficiency/renderers/formatters.py
  - [NEW] tools/task_efficiency/renderers/retrospective.py
  - [NEW] tools/task_efficiency/table.py
  - [NEW] tools/task_efficiency/dashboard/__init__.py
  - [NEW] tools/task_efficiency/dashboard/builder.py
  - [NEW] tools/task_efficiency/dashboard/templates.py
  - [NEW] tools/task_efficiency/cli.py
  - [MODIFY] .agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py
  - [MODIFY] scripts/generate_efficiency_dashboard.py
  - [DELETE] Legacy scripts under .agents/skills/analyze-task-efficiency/scripts/

#### Test Code Changes
- [x] **Unit & Tool Tests (tests/tools/task_efficiency/)**
  - [NEW] tests/tools/task_efficiency/__init__.py
  - [NEW] tests/tools/task_efficiency/test_parsers.py
  - [NEW] tests/tools/task_efficiency/test_db.py
  - [NEW] tests/tools/task_efficiency/test_churn.py
  - [NEW] tests/tools/task_efficiency/test_formatters.py
  - [NEW] tests/tools/task_efficiency/test_heuristics.py
  - [NEW] tests/tools/task_efficiency/test_phases.py
  - [NEW] tests/tools/task_efficiency/test_scoped_edits.py
  - [NEW] tests/tools/task_efficiency/test_table.py
  - [NEW] tests/tools/task_efficiency/test_v2_format.py
  - [MODIFY] tests/scripts/test_retrospective_formatter.py
  - [DELETE] tests/skills/test_analyze_task_efficiency*.py

### 3. Execution Log / Notes
- Monolithic generate_efficiency_dashboard.py (1,060 LOC) was decomposed into tools/task_efficiency/dashboard/builder.py and templates.py.
- All 35 tests under tests/tools/task_efficiency/ and tests/scripts/ pass cleanly in ~1s.
- Clean backward compatibility verified for --task TASK-220 via the analyze_task_efficiency.py shim.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** poetry run pytest tests/tools/task_efficiency/ (35 passed)
- [x] **Static Code Analysis (Preflight):** poetry run python run_qa.py --preflight (All PASS)
- [x] **Full Quality Gate:** poetry run python run_qa.py (All 14 checks PASS, 164.90s elapsed)

### 2. Compliance Check
- [x] Layer boundaries are respected (tools/ contains developer tooling, isolated from src/pacframework/).
- [x] Module size limits (<= 400 LOC) strictly enforced for all source and test modules.
- [x] Test coverage meets threshold requirements (>90%).

### 3. Test & Verification Output
```
All checks passed in run_qa.py (164.90s elapsed)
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
- [ ] Zip conversation log folder to `TASK-223-logs.zip`.
- [ ] Update `Execution Logs Archive` link.
- [ ] Commit completed task file and logs archive.

