---
id: TASK-096
title: Transform Agent-Type Guidelines to Automated Deterministic Checks and SubAgent Judges
type: task
status: ready_to_implement
task_type: REFACTORING
description: Analyze all existing 'Agent' checklist rules across engineering guidelines, evaluate automated alternatives (AST/Linters/OS scripts vs. SubAgent LLM Judges), and implement deterministic/AI-as-a-judge compliance tests.
tags: [task, compliance, guidelines, agent-judge, ast-analysis, automation]
conversation_id: "b62e54f7-ccfb-497a-a7d3-4319ff6f6e2f"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-096: Transform Agent-Type Guidelines to Automated Deterministic Checks and SubAgent Judges

## metadata
- **Status:** READY_TO_IMPLEMENT
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: null
  - Bug Report: null
  - ADR: null
  - Active Guidelines: [doc/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `b62e54f7-ccfb-497a-a7d3-4319ff6f6e2f`
  - **Design & Thought Log:** null
  - **Execution Logs Archive:** [TASK-096-logs.zip](./TASK-096-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Currently, several engineering guideline checklist rules are typed as `Agent`, requiring manual/logical inspection during QA runs. This introduces the risk of human/LLM oversight or superficial checks. The goal is to:
1. Systematically audit all `Type: Agent` rules across the engineering guidelines.
2. Convert all deterministic checks into concrete Pytest compliance tests / linter configurations (using AST visitors and filesystem inspectors).
3. **Implement at least one active, production-grade SubAgent Judge Compliance Test** (e.g., semantic validation of Google Docstrings quality / non-trivial explanations) via the Antigravity Python SDK / CLI subagent harness.
4. Implement all new compliance tests under `tests/compliance/` and update all guideline tables so that every rule is strictly backed by an automated test (`Type: Test`).

### 2. Functional & Technical Acceptance Criteria
- [ ] **Audit & Classification Matrix:** Complete inventory and categorization of all 15 `Type: Agent` rules into deterministic vs. semantic judge checks.
- [ ] **Implementation of Deterministic Compliance Tests:**
  - Create and pass compliance tests for Packaging (`poetry.lock`, `pyproject.toml`, no `requirements.txt`).
  - Create and pass AST-based tests for `on_draw` state mutation prevention, bare exceptions without logging, boolean naming, and component registry usage.
  - Create and pass layer purity tests (no game-specific paths in `src/pacframework/`).
- [ ] **Implementation of SubAgent Judge Compliance Test:**
  - Implement a runnable Pytest compliance test decorated with `@pytest.mark.agent_judge` that programmatically invokes an isolated SubAgent Judge via `google.antigravity` / CLI to evaluate semantic quality (e.g. semantic validity of complex docstrings / architectural intent).
  - Test must parse structured JSON verdicts (`{"compliant": bool, "violations": [...]}`).
- [ ] **Guideline Synchronization:** Update all guideline tables from `Type: Agent` to `Type: Test` or `Type: Tool` with linked test files.
- [ ] **QA Gate Integration:** All new compliance checks must run and pass in `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Phase 1: Deterministic Compliance Tests:**
  - `test_packaging_compliance.py`: Validates `CDE-PYT-004-C-01/02/03`.
  - `test_python_ast_rules.py`: Validates `CDE-PYT-003-C-02` (bare excepts), `CDE-PYT-013-C-01` (protocols), `CDE-PYT-015-C-01` (boolean prefixes), `CDE-PYT-017-C-01` (AST refactoring script verification).
  - `test_layer_purity.py`: Validates `ARC-LAY-001-C-01` (framework decoupling from demo assets).
  - `test_game_architecture_rules.py`: Validates `ARC-GAM-001-C-01` (no draw mutations), `ARC-GAM-003-C-01` (Section/View inheritance), `ARC-GAM-004-C-01/02` (registry pattern & colocation).
  - `test_narrative_rules.py`: Validates `CDE-INK-001-C-01` and `CDE-INK-002-C-01`.
- **Phase 2: SubAgent Judge Harness & Test:**
  - `tests/compliance/judge/test_semantic_docstring_judge.py`: Implements an asynchronous / subprocess Pytest compliance check evaluating docstring semantic depth on core framework abstractions using a lightweight SubAgent prompt returning structured JSON.
  - Pytest marker registration in `pyproject.toml` (`agent_judge: marks tests that execute an LLM/SubAgent judge`).
- **Phase 3: Documentation & Guidelines Update:**
  - Update all checklist tables in `docs/engineering/guidelines/` to point to the newly implemented tests.


---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Compliance Test Suite**
  - [NEW] `tests/compliance/code/test_python_ast_rules.py`
  - [NEW] `tests/compliance/code/test_packaging_compliance.py`
  - [NEW] `tests/compliance/architecture/test_layer_purity.py`
  - [NEW] `tests/compliance/architecture/test_registry_colocation.py`

#### Documentation Changes
- [ ] **Component: Engineering Guidelines**
  - [MODIFY] `docs/engineering/guidelines/code/python_coding_guideline.md`
  - [MODIFY] `docs/engineering/guidelines/code/narrative_integration_guideline.md`
  - [MODIFY] `docs/engineering/guidelines/architecture/layers_module_guideline.md`
  - [MODIFY] `docs/engineering/guidelines/architecture/game_architecture_guideline.md`
  - [MODIFY] `ASE_FRAMEWORK_BEST_PRACTICES.md`

### 3. Execution Log / Notes
*(To be filled during task implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] `poetry run pytest tests/compliance/ -v`
- [ ] `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] All checklist items in guidelines have corresponding automated tests.
- [ ] Zero unverified `Type: Agent` rules remaining in audited guidelines.

### 3. Test & Verification Output
```bash
# Output will be placed here during QA gate execution
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-096-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
