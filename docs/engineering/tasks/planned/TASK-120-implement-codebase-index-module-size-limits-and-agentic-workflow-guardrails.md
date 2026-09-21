---
id: TASK-120
title: Implement Codebase Index, Module Size Limits, and Agentic Workflow Guardrails
type: task
status: ready_to_implement
task_type: FEATURE_IMPLEMENTATION
description: Implement an automated codebase index with SHA-256 hash-based sync compliance verification, enforce module size limits to prevent god-modules, and introduce agentic workflow guardrails for task scoping, work packages, and targeted testing.
tags: [task, architecture, code-index, compliance, ruff, guidelines, agentic-efficiency, task-scoping]
conversation_id: "a4e48218-13dc-4cf4-9b93-068430368ab5"
references:
  requirement: null
  bug_report: null
  adr: null
  guidelines: docs/engineering/guidelines/code/python_coding_guideline.md
---

# TASK-120: Implement Codebase Index, Module Size Limits, and Agentic Workflow Guardrails

## metadata
- **Status:** READY_TO_IMPLEMENT
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): null
  - Active Guidelines: 
    - [docs/engineering/guidelines/code/python_coding_guideline.md](../../../engineering/guidelines/code/python_coding_guideline.md)
    - [docs/engineering/guidelines/architecture/layers_module_guideline.md](../../../engineering/guidelines/architecture/layers_module_guideline.md)
  - Preceding Tasks & Reports:
    - [docs/engineering/reports/analyze_tasks_103-119.md](../../../engineering/reports/analyze_tasks_103-119.md)
    - [docs/engineering/tasks/archive/TASK-114-implement-analyze-task-efficiency-skill.md](../../../engineering/tasks/archive/TASK-114-implement-analyze-task-efficiency-skill.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a4e48218-13dc-4cf4-9b93-068430368ab5`
  - **Design & Thought Log:** null
  - **Preparation Logs Archive:** [TASK-120-preparation-logs.zip](../../archive/TASK-120-preparation-logs.zip)
  - **Execution Logs Archive:** [TASK-120-logs.zip](./TASK-120-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
The empirical analysis in `docs/engineering/reports/analyze_tasks_103-119.md` revealed three major sources of agentic friction and token waste:
1. High orientation overhead (up to 60 tool calls before the first code edit) caused by exploratory file inspections to locate classes, protocols, and module responsibilities.
2. Growing "god-classes" and large modules (e.g. `gameplay_view.py` and `scene_section.py`) due to the absence of maximum file length guardrails.
3. Monolithic verification loops where agents run the full QA suite repeatedly during iterative fixes rather than targeted test sub-suites.

The goal of this task is to:
- Establish a lightweight, machine-readable codebase index (`docs/product/architecture/code_index.json`) pairing AST symbol extraction with SHA-256 content hashes, an automated sync compliance test (`test_code_index_sync.py`), and a dedicated update utility (`scripts/update_code_index.py`).
- Define and enforce explicit module size limits (rule `CDE-PYT-010`) in Python coding guidelines backed by automated compliance checks, using a 400-line ceiling with an explicit whitelist for known legacy modules to prevent regression.
- Formalize agentic workflow guardrails in skills:
  - Extend `review-task` with a task sizing & work package heuristic to recommend splitting or WP structure for larger tasks.
  - Require concrete target file paths in Section I.3 (Design-Freeze) of `create-task`.
  - Enforce a "Targeted Test First" policy in `implement-task` and `.agents/AGENTS.md`.
  - Extend `analyze-task-efficiency` to log and report AI model selection.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Codebase Indexing:**
  - A structured index format `docs/product/architecture/code_index.json` exists, mapping every module under `src/pacframework/` to its docstring summary, layer, exported AST symbols (classes, protocols, functions, enums), and SHA-256 file content hash.
  - A sync utility script `scripts/update_code_index.py` deterministically generates and updates this index.
  - A compliance test `tests/compliance/architecture/test_code_index_sync.py` verifies:
    - Every `.py` module in `src/pacframework/` (excluding `__pycache__`) is present in the index.
    - No orphaned entries exist in the index for deleted files.
    - Each module's SHA-256 hash matches the current file system state, failing if code changed without updating the index.
- [ ] **Module Size & Structure Guardrails:**
  - A new rule `CDE-PYT-010: Module Size Limit` is added to `docs/engineering/guidelines/code/python_coding_guideline.md` specifying a maximum length of 400 lines for modules under `src/pacframework/`.
  - A compliance test `tests/compliance/code/test_module_size.py` enforces this limit across `src/`.
  - A strict whitelist (`KNOWN_OVERSIZED_LEGACY_MODULES`) is defined in the compliance test for the 8 existing legacy files currently exceeding 400 lines (e.g. `audio_manager.py`, `gameplay_view.py`, `pathfinding.py`, `save_load_dialog.py`, `scene_section.py`, `geometry.py`, `inventory_ui.py`, `input.py`). No new modules may exceed 400 lines, and legacy files may not grow further.
- [ ] **Workflow & Skill Guardrails:**
  - `.agents/skills/review-task/SKILL.md` includes a dedicated step evaluating task scope and recommending Work Packages (WP1, WP2, ...) for tasks touching multiple subsystems or >2-3 modules.
  - `.agents/skills/create-task/SKILL.md` and task templates encourage concrete file path specifications in Section I.3.
  - `.agents/skills/implement-task/SKILL.md` and `.agents/AGENTS.md` explicitly enforce a "Targeted Test First" policy during development before executing full `run_qa.py`.
  - `.agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py` and its skill documentation parse and display model selection metadata.
- [ ] 100% pass on `poetry run python run_qa.py` with zero regressions and coverage >= 90%.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Index Data Model (`docs/product/architecture/code_index.json`):**
  ```json
  {
    "version": "1.0",
    "generated_at": "2026-09-21T08:35:00Z",
    "modules": {
      "src/pacframework/presentation/views/gameplay_view.py": {
        "summary": "Main arcade view managing frame lifecycle, coordinator delegation, and render order.",
        "layer": "presentation",
        "hash": "sha256:abc123...",
        "symbols": ["PACGameplayView"]
      }
    }
  }
  ```
- **Legacy Whitelist Policy (Option 2):**
  - Standard maximum lines: 400 lines.
  - Whitelist:
    - `src/pacframework/core/audio/audio_manager.py` (522 lines)
    - `src/pacframework/presentation/views/gameplay_view.py` (470 lines)
    - `src/pacframework/core/navigation/pathfinding.py` (457 lines)
    - `src/pacframework/presentation/ui/save_load_dialog.py` (455 lines)
    - `src/pacframework/presentation/ui/scene_section.py` (448 lines)
    - `src/pacframework/core/navigation/geometry.py` (442 lines)
    - `src/pacframework/presentation/ui/inventory_ui.py` (410 lines)
    - `src/pacframework/core/registries/input.py` (403 lines)
  - Whitelisted files must not exceed their recorded baseline length.
- **Work Packages:**
  - **WP1: Codebase Index Specification, Generator Script, and Compliance Test**
    - Implement `scripts/update_code_index.py` using standard library (`ast`, `hashlib`, `pathlib`, `json`) to extract docstrings, symbols, and SHA-256 hashes.
    - Integrate `update_code_index.py` into `run_qa.py` in the pre-check phase (analogous to `auto_format_codebase`), ensuring the index is automatically refreshed before running compliance checks.
    - Generate initial `docs/product/architecture/code_index.json`.
    - Implement `tests/compliance/architecture/test_code_index_sync.py`.
  - **WP2: Module Size Guideline & Enforcement**
    - Add rule `CDE-PYT-010` in `docs/engineering/guidelines/code/python_coding_guideline.md`.
    - Implement `tests/compliance/code/test_module_size.py` with 400-line limit and legacy whitelist.
  - **WP3: Agent Directives, Skill Guardrail Updates, and Model Tracking**
    - Update `.agents/skills/review-task/SKILL.md` with Task Sizing and Work Package heuristic.
    - Update `.agents/skills/create-task/SKILL.md` and task template.
    - Update `.agents/skills/implement-task/SKILL.md` and `.agents/AGENTS.md` (Targeted Test First policy).
    - Extend `.agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py` to parse and report the AI model used from `<USER_SETTINGS_CHANGE>` tags in conversation logs.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source & Utility Code Changes
- [ ] **Component: Tooling & Architecture Index**
  - [NEW] `scripts/update_code_index.py`
  - [NEW] `docs/product/architecture/code_index.json`
  - [MODIFY] `run_qa.py` (Pre-check auto-sync of codebase index)
  - [MODIFY] `.agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py`


#### Guideline & Skill Changes
- [ ] **Component: Guidelines & Directives**
  - [MODIFY] `docs/engineering/guidelines/code/python_coding_guideline.md`
  - [MODIFY] `.agents/AGENTS.md`
  - [MODIFY] `.agents/skills/create-task/SKILL.md`
  - [MODIFY] `.agents/skills/review-task/SKILL.md`
  - [MODIFY] `.agents/skills/implement-task/SKILL.md`
  - [MODIFY] `.agents/skills/analyze-task-efficiency/SKILL.md`


#### Test Code Changes
- [ ] **Compliance Tests**
  - [NEW] `tests/compliance/architecture/test_code_index_sync.py`
  - [NEW] `tests/compliance/code/test_module_size.py`

### 3. Execution Log / Notes
<!-- To be populated during execution -->

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] Targeted test run for index sync: `poetry run pytest tests/compliance/architecture/test_code_index_sync.py`
- [ ] Targeted test run for module size: `poetry run pytest tests/compliance/code/test_module_size.py`
- [ ] Static Code Analysis & Full QA: `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] All `src/` modules indexed and SHA-256 hashes verified.
- [ ] All modules conform to the line size limit.
- [ ] All QA checks pass.

### 3. Test & Verification Output
<!-- Copy output here during QA -->

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-120-logs.zip`.
- [ ] Update task status to COMPLETED and commit changes.
