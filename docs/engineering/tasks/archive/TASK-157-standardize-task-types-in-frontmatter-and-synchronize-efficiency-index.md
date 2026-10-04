---
id: TASK-157
title: Standardize Task Types in Frontmatter and Synchronize Efficiency Index Category
type: task
status: COMPLETED
task_type: HARNESS_OPTIMIZATION
description: Standardize top-level task types (FEATURE_IMPLEMENTATION, REFACTORING, BUG_FIX, HARNESS_OPTIMIZATION) across task frontmatter, eliminate hardcoded HARNESS_TASK_IDS from the efficiency dashboard, synchronize task_type into task_efficiency_index.json, and migrate archived tasks.
tags: [task, harness, efficiency-dashboard, task-type, frontmatter, synchronization, compliance]
conversation_id: "b33f729a-bab3-479b-8ef4-58ff0fa80f91"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-157: Standardize Task Types in Frontmatter and Synchronize Efficiency Index Category

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: None (Internal Developer Tooling / Task Lifecycle Standardization)
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `b33f729a-bab3-479b-8ef4-58ff0fa80f91`
  - **Design & Thought Log:** null
  - **Execution Logs Archive:** [TASK-157-logs.zip](./TASK-157-logs.zip) (Created during archiving)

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
Currently, `scripts/generate_efficiency_dashboard.py` relies on a hardcoded set `HARNESS_TASK_IDS` and title substring heuristics to separate harness tasks from framework tasks. The authoritative categorization belongs directly in the YAML frontmatter of each task document under the standard `task_type` field.
The goal of this task is to:
1. Formally define and standardize the top-level categories / `task_type` enum values across the codebase: `FEATURE_IMPLEMENTATION`, `REFACTORING`, `BUG_FIX`, and `HARNESS_OPTIMIZATION`.
2. Update the `create-task` skill (`.agents/skills/create-task/SKILL.md`) and task template (`task_template.md`) with explicit definitions and selection criteria so tasks are correctly typed right at inception.
3. Relocate `scripts/generate_efficiency_dashboard.py` into the `analyze-task-efficiency` skill (`.agents/skills/analyze-task-efficiency/scripts/generate_efficiency_dashboard.py`), eliminating script sprawl and integrating dashboard generation directly into the skill workflow.
4. Update the `analyze-task-efficiency` skill (`SKILL.md`, `table_manager.py`, and `analyze_task_efficiency.py`) to parse `task_type` from task frontmatter, persist it into `docs/engineering/reports/task_efficiency_index.json`, and expose dashboard generation.
5. Eliminate `HARNESS_TASK_IDS` and brittle title heuristics from the dashboard generator, deriving category dynamically from the synchronized `task_type`.
6. Migrate and backfill all archived and planned task markdown files so every task has the correct `task_type` in its frontmatter, and regenerate `task_efficiency_index.json` ensuring 100% synchronicity.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Clear Category Definitions:** `docs/engineering/guidelines/document/task_workflow_guideline.md` documents `task_type` standardization and allowed values under `DOC-TSK-002`, distinguishing architecture refactorings from harness optimizations.
- [ ] **Task Creation Skill Alignment:** `.agents/skills/create-task/SKILL.md` and `docs/engineering/tasks/task_template.md` provide actionable rules for selecting `task_type` upon task creation.
- [ ] **Compliance Enforcement:** `tests/compliance/document/test_docs_frontmatter_compliance.py` enforces that any markdown document of `type: task` contains a mandatory `task_type` matching the allowed enum set (`FEATURE_IMPLEMENTATION`, `REFACTORING`, `BUG_FIX`, `HARNESS_OPTIMIZATION`).
- [ ] **Archived Tasks Frontmatter Backfill:** All task files in `docs/engineering/tasks/archive/` and `docs/engineering/tasks/planned/` have their frontmatter updated to the exact standardized `task_type`.
- [ ] **Script Relocation & Skill Integration:** `scripts/generate_efficiency_dashboard.py` is relocated to `.agents/skills/analyze-task-efficiency/scripts/generate_efficiency_dashboard.py` (with a lightweight root forwarding shim if needed or direct integration into `analyze_task_efficiency.py`).
- [ ] **Index & Frontmatter Synchronicity:** `table_manager.py` extracts `task_type` directly from task frontmatter, and `task_efficiency_index.json` is re-synced so that `task_type` is persisted and 100% consistent with task documents.
- [ ] **Elimination of Hardcoded IDs:** The efficiency dashboard generator eliminates `HARNESS_TASK_IDS` and title substring checks, relying solely on `task_type == "HARNESS_OPTIMIZATION"`.
- [ ] **English UI Localization:** Translate all UI labels, chart descriptions, tooltips, and filter buttons in the efficiency dashboard HTML from German to professional English, adhering strictly to the project language policy (`DOC-GEN-003`).
- [ ] **Verification Gate:** `poetry run python run_qa.py` passes with >=90% test coverage and 0 compliance errors.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Standardized Enum Set:**
  ```python
  VALID_TASK_TYPES = {
      "FEATURE_IMPLEMENTATION",
      "REFACTORING",
      "BUG_FIX",
      "HARNESS_OPTIMIZATION",
  }
  ```
- **Taxonomy & Classification Criteria (REFACTORING vs. HARNESS_OPTIMIZATION):**
  - **`FEATURE_IMPLEMENTATION`**: Tasks introducing new user-facing game mechanics, scene rendering, player controls, or engine systems.
  - **`BUG_FIX`**: Tasks resolving unintended runtime defects or behavioral regression.
  - **`REFACTORING` (Game & Engine Architecture)**:
    - Primary purpose: Structural enhancement of engine architecture, game domain logic, and subsystem decoupling.
    - Typical changes: EventBus migrations, presenter/coordinator extractions (`GameplayView`), subsystem modularizations (`Pathfinding`, `AudioManager`), domain model restructuring.
    - Linked Compliance Rules: Architecture rules (`ARC-*`), submodule encapsulation, layer cleanliness.
  - **`HARNESS_OPTIMIZATION` (Agent Ergonomics, Tooling & Anti-Hallucination Guardrails)**:
    - Primary purpose: Measuring and improving AI Agent / developer performance, token efficiency, hallucination prevention, and verification feedback.
    - Typical changes:
      - Agent tooling & scripts (`inspect-ast`, `code_index.json`, `test_index.json`, `run_qa.py` compact output).
      - Agent prompt constitution & workflows (`AGENTS.md`, English language policy, high-confidence action bias).
      - Skills under `.agents/skills/`.
      - Code, test, and doc compliance rules (`CDE-*`, `TST-*`, `DOC-*`) and their corresponding compliance tests, **even when large codebase sweeps in `src/` are required** (e.g. `TASK-079` Keyword-Only enforcement to stop parameter hallucination, `TASK-118` Canonical Access eliminating defensive `hasattr` guesswork, `TASK-120` Module size limits preventing context overflow, `TASK-138` redundant annotations cleanup).
- **Relocation & Localization of Dashboard Generator in Skill:**
  - Move `scripts/generate_efficiency_dashboard.py` to `.agents/skills/analyze-task-efficiency/scripts/generate_efficiency_dashboard.py`.
  - Add optional `--dashboard` CLI flag to `analyze_task_efficiency.py` or provide convenient invocation via the skill.
  - Leave a minimal proxy script in `scripts/generate_efficiency_dashboard.py` or update documentation to invoke it via the skill.
  - Fully localize the dashboard HTML template to English (headers, filter buttons, KPI labels, chart legends, metric explanations).
- **Category Mapping in Dashboard:**
  `task_type == "HARNESS_OPTIMIZATION"` maps to category `"harness"`, and all others (`FEATURE_IMPLEMENTATION`, `REFACTORING`, `BUG_FIX`) map to `"framework"` (production game/engine code).
- **Target Files & Module Size Pre-Flight Check:**
  - `docs/engineering/guidelines/document/task_workflow_guideline.md` (~38 LOC -> <75 LOC, ceiling 400 LOC)
  - `tests/compliance/document/test_docs_frontmatter_compliance.py` (~144 LOC -> <180 LOC, ceiling 400 LOC)
  - `docs/engineering/tasks/task_template.md` (~129 LOC)
  - `.agents/skills/create-task/SKILL.md` (~175 LOC)
  - `.agents/skills/analyze-task-efficiency/SKILL.md` (~126 LOC)
  - `.agents/skills/analyze-task-efficiency/scripts/table_manager.py` (~324 LOC -> <360 LOC, ceiling 400 LOC)
  - `.agents/skills/analyze-task-efficiency/scripts/generate_efficiency_dashboard.py` (relocated, delete ~40 lines of hardcoded sets, translate UI)
  - Markdown files in `docs/engineering/tasks/archive/` and `docs/engineering/tasks/planned/`
- **Work Packages:**
  - **WP1: Guideline, Compliance & Task Creation Alignment**
    - Add rule `DOC-TSK-002` to `task_workflow_guideline.md` defining the four `task_type` enums and classification criteria.
    - Enforce `task_type` in `tests/compliance/document/test_docs_frontmatter_compliance.py`.
    - Update `task_template.md` and `.agents/skills/create-task/SKILL.md` with explicit selection guidance.
  - **WP2: Archive Frontmatter Migration**
    - Update frontmatter in all planned and archived task markdown files to ensure `task_type` is present and valid.
    - Specifically, classify agent-harness, tooling, and LLM-guardrail tasks as `HARNESS_OPTIMIZATION`.
  - **WP3: Script Relocation, Dashboard Localization & Skill Integration**
    - Relocate `generate_efficiency_dashboard.py` to `.agents/skills/analyze-task-efficiency/scripts/`.
    - Translate dashboard HTML UI, buttons, cards, and charts entirely into English (`DOC-GEN-003`).
    - Update `.agents/skills/analyze-task-efficiency/SKILL.md` and CLI to document dashboard generation.
    - Enhance `table_manager.py` to parse `task_type` into `TaskEfficiencyReport` and index payload.
    - Re-sync `docs/engineering/reports/task_efficiency_index.json` to ensure 100% synchronicity with task frontmatter.
    - Remove `HARNESS_TASK_IDS` and brittle keyword checks from the dashboard script.
  - **WP4: QA Gate & Full Validation**
    - Run `poetry run python run_qa.py`.
    - Generate the dashboard via the skill script and verify all filters.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Documentation & Guideline Changes
- [x] [docs/engineering/guidelines/document/task_workflow_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/document/task_workflow_guideline.md)
- [x] [docs/engineering/tasks/task_template.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/tasks/task_template.md)
- [x] [.agents/skills/create-task/SKILL.md](file:///c:/ieu/projects/pointAndClick/.agents/skills/create-task/SKILL.md)
- [x] [.agents/skills/analyze-task-efficiency/SKILL.md](file:///c:/ieu/projects/pointAndClick/.agents/skills/analyze-task-efficiency/SKILL.md)

#### Compliance Tests
- [x] [tests/compliance/document/test_docs_frontmatter_compliance.py](file:///c:/ieu/projects/pointAndClick/tests/compliance/document/test_docs_frontmatter_compliance.py)

#### Tasks Frontmatter Migration
- [x] `docs/engineering/tasks/planned/*.md`
- [x] `docs/engineering/tasks/archive/*.md`

#### Script & Efficiency Tooling Changes
- [x] [.agents/skills/analyze-task-efficiency/scripts/table_manager.py](file:///c:/ieu/projects/pointAndClick/.agents/skills/analyze-task-efficiency/scripts/table_manager.py)
- [x] [.agents/skills/analyze-task-efficiency/scripts/generate_efficiency_dashboard.py](file:///c:/ieu/projects/pointAndClick/.agents/skills/analyze-task-efficiency/scripts/generate_efficiency_dashboard.py)
- [x] [scripts/generate_efficiency_dashboard.py](file:///c:/ieu/projects/pointAndClick/scripts/generate_efficiency_dashboard.py)
- [x] [.agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py](file:///c:/ieu/projects/pointAndClick/.agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py)
- [x] [docs/engineering/reports/task_efficiency_index.json](file:///c:/ieu/projects/pointAndClick/docs/engineering/reports/task_efficiency_index.json)
- [x] [docs/engineering/reports/task_efficiency_dashboard.html](file:///c:/ieu/projects/pointAndClick/docs/engineering/reports/task_efficiency_dashboard.html)

### 3. Execution Log / Notes
- **WP1: Guideline & Compliance Definition:**
  - Added rule `DOC-TSK-002` to `task_workflow_guideline.md` specifying the 4 valid `task_type` enums and classification rules (architecture decoupling vs. harness guardrails).
  - Added automated compliance check `DOC-TSK-002-C-01` in `test_docs_frontmatter_compliance.py`.
  - Updated `task_template.md` and `create-task` skill documentation with concrete selection criteria.
- **WP2: Frontmatter Migration:**
  - Migrated all task documents in `archive/` (114 tasks), `planned/` (3 tasks), and `active/` to ensure valid `task_type` frontmatter.
  - Reclassified 37 harness/tooling tasks to `task_type: HARNESS_OPTIMIZATION`.
- **WP3: Index Synchronization & Tooling Relocation:**
  - Updated `table_manager.py` to extract `task_type` and `task_title` from task markdown frontmatter and store `task_type` in `task_efficiency_index.json`.
  - Synced `task_efficiency_index.json`: 43 `FEATURE_IMPLEMENTATION`, 43 `REFACTORING`, 37 `HARNESS_OPTIMIZATION`, 5 `BUG_FIX`.
  - Relocated `generate_efficiency_dashboard.py` into `.agents/skills/analyze-task-efficiency/scripts/` and left a forwarding stub in `scripts/`.
  - Removed `HARNESS_TASK_IDS` and title regex from dashboard script; category is now strictly derived from `task_type == "HARNESS_OPTIMIZATION"`.
  - Added `--dashboard` flag to `analyze_task_efficiency.py` and updated `SKILL.md`.
  - Fully translated the dashboard UI, labels, tooltips, Chart.js dataset labels, and axis titles into English (`DOC-GEN-003`). Added Task Type badge column to the table.
- **WP4: QA Gate Validation:**
  - Ran `run_qa.py --preflight` (passed).
  - Ran `pytest tests/compliance/test_guideline_coverage.py tests/compliance/document/test_docs_frontmatter_compliance.py` (passed).
  - Ran full `poetry run python run_qa.py` (passed 100%).

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Compliance Tests:** `poetry run pytest tests/compliance/document/test_docs_frontmatter_compliance.py`
- [x] **Full QA Suite:** `poetry run python run_qa.py`
- [x] **Dashboard Generation:** `poetry run python scripts/generate_efficiency_dashboard.py`

### 2. Compliance Check
- [x] Layer boundaries respected.
- [x] Module size limits maintained ($\le 400$ LOC).
- [x] All frontmatter records valid and synchronized.

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure – FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (79.94s elapsed)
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
  Full log saved to: C:\ieu\projects\pointAndClick\build\qa_last_run.log
========================================================================
  All checks passed!
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation logs to `TASK-157-logs.zip`.
- [ ] Update `Execution Logs Archive` link.
- [ ] Review and commit changes.
