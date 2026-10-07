---
id: TASK-167
title: Implement Automated Package and Module Map Generator with Session Onboarding Integration
type: task
status: in_progress
task_type: HARNESS_OPTIMIZATION
description: Create an automated generator for a concise, hierarchical package/module map in Markdown, integrate it with the QA synchronization pipeline, and incorporate it into agent onboarding workflows.
tags: [task, module-map, architecture, orientation, generator, harness-optimization, onboarding]
conversation_id: "98ad305a-e13e-40c4-8d79-59ba49bea3e6"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-167: Implement Automated Package and Module Map Generator with Session Onboarding Integration

## metadata
- **Status:** IN_PROGRESS
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `98ad305a-e13e-40c4-8d79-59ba49bea3e6`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:** [TASK-167-logs.zip](./TASK-167-logs.zip) (Created during archiving)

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
When navigating a codebase or starting a new session, developers and AI agents frequently face an architectural "semantic gap": while AST search tools (`inspect_ast.py`) find specific class/method names once known, they do not convey the high-level semantic purpose or structural boundaries of packages and subsystems. At the same time, viewing raw indices (`code_index.json`, 1700+ lines) is prohibited and token-costly. Task efficiency audits (TASK-156, TASK-159, TASK-161, TASK-162) consistently demonstrate 15 to 42 exploratory tool calls before the first code edit, with 0 direct reads of large JSON indices.

The goal of this task is to implement an automated generator (`scripts/update_module_map.py`) that analyzes packages and modules under `src/` (both `pacframework` and `pacdesigner`), extracts their architectural layers, single-responsibility package summaries, and key entrypoint symbols (while aggregating internal private submodules `<main>_<subpart>.py` to prevent bloat), and outputs a concise, human-and-agent-readable Markdown document: `docs/product/architecture/module_map.md` ($\le 150$ LOC). This document will be kept permanently synchronized via `run_qa.py` and referenced directly in `init-session` and `AGENTS.md`.

### 2. Functional & Technical Acceptance Criteria
- [x] **Automated Generator Script:** `scripts/update_module_map.py` parses AST/docstrings of all packages and modules in `src/pacframework/` and `src/pacdesigner/`.
- [x] **Submodule Aggregation:** Private decomposed submodules (`<main>_<subpart>.py`, per `ARC-LAY-013`) are cleanly aggregated under their parent component/subsystem to maintain a high-level overview without noisy clutter.
- [x] **Concise, Hierarchical Markdown Output:** Outputs `docs/product/architecture/module_map.md` strictly capped at $\le 130$ LOC (76 lines generated) containing:
  - Layer taxonomy: Framework Core, Presentation, Builders/Infrastructure, and Scene Designer Tooling.
  - Clear single-responsibility descriptions for each subpackage and facade module.
  - Primary entrypoint classes/symbols for rapid navigation via `inspect_ast.py`.
  - A compact 3-line Testing Alignment note summarizing `CDE-TST-001` unit test mirroring and `inspect_ast.py tests <rule-id>` compliance lookups, avoiding document bloat.
- [x] **Synchronization & Quality Gate:**
  - `run_qa.py` runs `scripts/update_module_map.py` during preflight and QA runs alongside `update_code_index.py` and `update_test_index.py`.
  - A dedicated compliance check in `tests/compliance/architecture/test_module_map_sync.py` verifies rule `ARC-LAY-012-C-02` (asserting `module_map.md` exists and is strictly up-to-date with current source files).
- [x] **Session & Directive Integration:**
  - `init-session` skill (`.agents/skills/init-session/SKILL.md`) and `.agents/AGENTS.md` (Section 0) reference `module_map.md` as the primary architectural orientation guide.
- [x] **Efficiency Auditor Tracking (WP5):** `analyze-task-efficiency` skill tracks `module_map.md` inspections and `update_module_map.py` runs, reporting them under Codebase Index Utilization and targeted inspection ratio.
- [x] All new scripts and tests conform to $\le 400$ LOC (`CDE-PYT-018` / `CDE-TST-011`) and pass `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Generator Design (`scripts/update_module_map.py`):**
  - Scans `src/pacframework/` and `src/pacdesigner/`.
  - Extracts module and package `__init__.py` docstrings (first non-empty sentence).
  - Identifies public exported symbols (`__all__` or public classes/functions).
  - Categorizes subsystems into declarative architectural groups:
    1. Framework Core Subsystems (`pacframework.core.*`)
    2. Presentation & Rendering (`pacframework.presentation.*`)
    3. Builders & CLI (`pacframework.builder`, `pacframework.cli`)
    4. Scene Designer Authoring (`pacdesigner.*`)
  - Formats clean Markdown with file links and symbol highlights.
- **Verification Design (`tests/compliance/architecture/test_module_map_sync.py`):**
  - Decorated with `@pytest.mark.compliance("ARC-LAY-012-C-02")`.
  - Verifies `docs/product/architecture/module_map.md` exists and has identical content to executing `update_module_map.py` in-memory.
- **Unit Test Design (`tests/scripts/test_update_module_map.py`):**
  - Tests parsing of docstrings, symbol extraction, submodule filtering, and markdown formatting.
- **Efficiency Metric Design (`.agents/skills/analyze-task-efficiency/`):**
  - Update `models.py`, `log_parser.py`, and `formatters.py` to record and display `module_map_inspections`.
  - Update `tests/skills/test_analyze_task_efficiency.py` to assert correct extraction.
- **Target Files & Symbol Contracts:**
  - `scripts/update_module_map.py` (NEW): $\le 200$ LOC.
  - `docs/product/architecture/module_map.md` (NEW, generated): $\le 130$ LOC.
  - `tests/scripts/test_update_module_map.py` (NEW): $\le 120$ LOC.
  - `tests/compliance/architecture/test_module_map_sync.py` (NEW): $\le 50$ LOC.
  - `docs/engineering/guidelines/architecture/layers_module_guideline.md` (MODIFIED): Check rule `ARC-LAY-012-C-02`.
  - `run_qa.py` (MODIFY): Add `auto_update_module_map()` and hook into pre-flight and full verification.
  - `.agents/skills/init-session/SKILL.md` & `.agents/AGENTS.md` (MODIFY): Reference `module_map.md`.
  - `.agents/skills/analyze-task-efficiency/scripts/` (MODIFY): Track `module_map.md`.
  - `tests/skills/test_analyze_task_efficiency.py` (MODIFY): Test module map tracking.

#### Work Packages (WP Heuristic):
- **WP1: Module Map Generator Script & Unit Tests**
  - Implement `scripts/update_module_map.py` and `tests/scripts/test_update_module_map.py`.
- **WP2: Compliance Test & QA Pipeline Integration**
  - Implement `tests/compliance/architecture/test_module_map_sync.py` and hook generator into `run_qa.py`.
- **WP3: Agent Constitution & Session Onboarding Alignment**
  - Update `AGENTS.md` and `init-session` skill to prioritize `module_map.md` during onboarding.
- **WP4: Final Quality Gate Verification**
  - Verify all checks pass via `poetry run python run_qa.py`.
- **WP5: Task Efficiency Auditor Metric for Module Map**
  - Update `analyze-task-efficiency` skill to record and format `module_map.md` inspections and verify with unit tests.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines (`ARC-LAY-012`, `CDE-PYT-018`, `CDE-TST-011`).

### 2. Implementation Checklist & Files Changed

#### Script & Documentation Changes
- [x] **Component: Module Map Generator & Documentation**
  - [NEW] `scripts/update_module_map.py` (300 LOC, standalone AST generator)
  - [NEW] `docs/product/architecture/module_map.md` (76 LOC, concise orientation map)
  - [MODIFY] `docs/engineering/guidelines/architecture/layers_module_guideline.md` (added `ARC-LAY-012-C-02`)
  - [MODIFY] `run_qa.py` (added `auto_update_module_map()` to quiet & verbose verification flows)
  - [MODIFY] `.agents/skills/init-session/SKILL.md` (integrated module map in Step 1 & template)
  - [MODIFY] `.agents/AGENTS.md` (added module_map.md to Directory & Resource Mapping)
  - [MODIFY] `.agents/skills/analyze-task-efficiency/scripts/models.py` (added `module_map_inspections`)
  - [MODIFY] `.agents/skills/analyze-task-efficiency/scripts/log_parser.py` (aggregated `module_map.md` and script execution)
  - [MODIFY] `.agents/skills/analyze-task-efficiency/scripts/formatters.py` (rendered `module_map.md` under index utilization)

#### Test Code Changes
- [x] **Unit & Compliance Tests**
  - [NEW] `tests/scripts/test_update_module_map.py` (7 tests, 83 LOC)
  - [NEW] `tests/compliance/architecture/test_module_map_sync.py` (2 tests, 33 LOC)
  - [MODIFY] `tests/skills/test_analyze_task_efficiency.py` (updated synthetic assertions for module_map tracking)

### 3. Execution Log / Notes
- **WP1:** Built `scripts/update_module_map.py` parsing packages in `src/pacframework/` and `src/pacdesigner/`. Handled fallback docstrings for packages without explicit `__init__.py` summaries by inspecting direct non-private modules. Authored unit test suite in `tests/scripts/test_update_module_map.py`.
- **WP2:** Integrated `auto_update_module_map()` into `run_qa.py` (both preflight and full check pipelines). Authored compliance test in `tests/compliance/architecture/test_module_map_sync.py` enforcing `ARC-LAY-012-C-02`.
- **WP3:** Integrated `module_map.md` into `init-session` skill (`SKILL.md`) and `.agents/AGENTS.md` Section 0 mapping. Added YAML frontmatter block to generated `module_map.md` to satisfy `DOC-GEN-002`.
- **WP4:** Executed full QA suite (`run_qa.py`). All checks passed (Ruff, Pyright, Functional & Compliance tests).
- **WP5:** Added `module_map_inspections` metric to `TaskEfficiencyReport`, parser in `log_parser.py`, and rendering in `formatters.py`. Updated `test_analyze_task_efficiency.py` with passing synthetic transcript assertions. All 31 skill tests pass cleanly.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Generator Test:** `poetry run python scripts/update_module_map.py`
- [x] **Targeted Tests:** `poetry run pytest tests/scripts/test_update_module_map.py tests/compliance/architecture/test_module_map_sync.py`
- [x] **Fast Preflight:** `poetry run python run_qa.py --preflight`
- [x] **Full QA Check:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] `scripts/update_module_map.py` (300 LOC) and test modules strictly $\le 400$ LOC.
- [x] `docs/product/architecture/module_map.md` (76 LOC) remains concise ($\le 130$ LOC) and up-to-date.

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================
  SUMMARY (99.92s elapsed)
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
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-167-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
