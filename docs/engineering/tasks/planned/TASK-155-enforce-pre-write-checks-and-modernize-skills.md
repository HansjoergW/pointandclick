---
id: TASK-155
title: Enforce Pre-Write Symbol Verification, Fast Preflight Loops, and Modernize Implementation Skills
type: task
status: ready_to_implement
task_type: REFACTORING
description: Eliminate agent implementation friction and loop delays by modernizing implement-python-logic and implement-functional-test skills, establishing a binding Pre-Write Checklist in implement-task, and mandating fast preflight verification prior to full QA execution in AGENTS.md.
tags: [task, harness, efficiency, implement-skills, pre-write-check, preflight-loop]
conversation_id: "34a81755-7751-4e85-87f0-78d1ff12a87a"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-155: Enforce Pre-Write Symbol Verification, Fast Preflight Loops, and Modernize Implementation Skills

## metadata
- **Status:** READY_TO_IMPLEMENT
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): null
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `34a81755-7751-4e85-87f0-78d1ff12a87a`
  - **Design & Thought Log:** null
  - **Execution Logs Archive:** [TASK-155-logs.zip](./TASK-155-logs.zip)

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
During task execution audits (specifically TASK-147 and historical logs), agent friction, churn, and iterative delay occurred primarily due to three systemic factors:
1. **Unverified Symbol & Path Assumptions (Pre-Write Gaps):** Agents hallucinate symbol names (e.g. `ParallaxLayerModel` vs. `SceneryLayerModel`) and assume unverified import locations instead of checking `code_index.json` or `inspect_ast.py find <symbol>` prior to editing.
2. **Premature Monolithic QA Runs:** Agents launch the heavy full QA suite (`run_qa.py`, ~70-75s) repeatedly during iterative coding rather than using the fast static preflight check (`run_qa.py --preflight`, ~15s) and targeted test files, leading to multi-minute turnaround delays on basic syntax, docstring, or typing errors.
3. **Outdated Implementation Skills & Frequent Compliance Triggers:** Local skills `.agents/skills/implement-python-logic/SKILL.md` and `.agents/skills/implement-functional-test/SKILL.md` still contained legacy example references (e.g. `src/payment/`, `a_business/`) from a generic template instead of reflecting the actual Point & Click Adventure architecture and the top compliance failure triggers identified in execution audits:
   - **Google-Style Docstrings (`CDE-PYT-004`):** Missing or incomplete module, class, and method docstrings (missing `Args:`, `Returns:`, or `Raises:`).
   - **Value Object Encapsulation (`CDE-PYT-008`):** Passing loose numeric tuples/floats `(x, y)` instead of `Point` or `Dimension` value objects.
   - **Zero Positional Arguments Policy (`CDE-PYT-019`):** Omitting keyword-only markers (`*`) in public method signatures and dataclass/model constructors.
   - **Bi-Directional Unit Test Mirroring (`CDE-TST-001`):** Creating or extracting source modules without an identical 1:1 mirrored test module path in `tests/functional/unit/`.
   - **Module Size Limits (`CDE-PYT-018` & `CDE-TST-011`):** Exceeding the strict $\le 400$ LOC limit without proactive decomposition.
   - **Canonical Attribute Access & No `hasattr`/`getattr` (`CDE-PYT-010`):** Relying on defensive fallback checks rather than canonical dataclass/Pydantic contracts and `T | None`.

This task eliminates these sources of friction across the project's agent constitution, skill instructions, and developer guardrails.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Constitution & Directive Update (`.agents/AGENTS.md`):**
  - Section 2 (Mandatory Implementation Workflow) and Section 5 (Token & Tool Efficiency) explicitly mandate running targeted tests and `run_qa.py --preflight` before launching the monolithic `run_qa.py` verification suite.
  - Mandate pre-write symbol verification against codebase index or AST tools prior to adding imports in new files.
- [ ] **Implementation Skill Modernization (Addressing Top Compliance Failure Triggers):**
  - Modernize `.agents/skills/implement-python-logic/SKILL.md`:
    - Remove all obsolete `payment` / `a_business` template text.
    - Document canonical layer structure (`core`, `presentation`, `cli`, `demo_game`), Pydantic v2 schemas, and AST verification.
    - **Explicitly mandate the top compliance rules:**
      1. Complete Google-style docstrings on all public modules, classes, and methods (`CDE-PYT-004`).
      2. Strict use of `Point` and `Dimension` value objects for spatial data (`CDE-PYT-008`).
      3. Strict keyword-only arguments (`*`) for public methods and constructors (`CDE-PYT-019`).
      4. Hard ceiling of $\le 400$ LOC with upfront decomposition (`CDE-PYT-018`).
      5. Canonical attribute access (no defensive `hasattr`/`getattr` fallbacks, `CDE-PYT-010`).
  - Modernize `.agents/skills/implement-functional-test/SKILL.md`:
    - Align with actual mirrored structure under `tests/functional/unit/pacframework/` and `tests/functional/unit/demo_game/` (Rule `CDE-TST-001`).
    - Enforce the $\le 400$ LOC limit on test files (`CDE-TST-011`).
    - Include mandatory reuse of canonical fixture helpers and Pydantic model factories rather than ad-hoc model instantiations.
    - Enforce proper traceability markers (`@pytest.mark.core`, `@pytest.mark.REQ_*`, `@pytest.mark.infra`).
- [ ] **Pre-Write Checklist in `implement-task/SKILL.md`:**
  - Embed a mandatory pre-write verification step:
    1. Verify all imported external and internal symbols exist using `code_index.json` / `inspect_ast.py find <symbol>`.
    2. Check target test fixtures against existing mirrored test cases.
    3. Verify line counts of target files ($\le 400$ LOC ceiling).
    4. Enforce the Fast Feedback Loop (`poetry run pytest <path>` and `poetry run python run_qa.py --preflight`) as a hard requirement before any full QA run.
- [ ] **Quality Gate Verification:**
  - Skill and agent tooling tests under `tests/skills/` and compliance checks pass via `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Work Packages:**
  - **WP1: Update Agent Directives in `.agents/AGENTS.md`**
    - Target: `.agents/AGENTS.md`
    - Scope: Enforce mandatory fast preflight verification and pre-write symbol checking.
  - **WP2: Modernize `implement-python-logic` and `implement-functional-test` Skills**
    - Targets:
      - `.agents/skills/implement-python-logic/SKILL.md`
      - `.agents/skills/implement-functional-test/SKILL.md`
    - Scope: Clean out legacy examples; adapt to Point & Click Adventure layers, Pydantic v2, Arcade 3.x, and explicitly embed guardrails for the top compliance failure triggers (Google-style docstrings `CDE-PYT-004`, value objects `CDE-PYT-008`, keyword-only args `CDE-PYT-019`, module size limits `CDE-PYT-018`/`CDE-TST-011`, canonical attribute access `CDE-PYT-010`, and test mirroring `CDE-TST-001`).
  - **WP3: Embed Pre-Write Checklist in `implement-task` Skill**
    - Target: `.agents/skills/implement-task/SKILL.md`
    - Scope: Integrate the 4-step pre-write verification checklist (symbol verification, test mirroring/fixtures, module line count check, fast feedback loop).
  - **WP4: QA Gate & Verification**
    - Execution: `poetry run python run_qa.py` (verifying skill tests and linting).

---

## II. HOW (Implementation Tracking)
<!-- To be populated during implementation -->

### 1. Pre-Flight Verification
- Clean workspace check: `git status --porcelain`
- Branch: `chore/task-155-enforce-pre-write-checks-and-modernize-skills`

### 2. Implementation Steps
- [ ] WP1: Update Agent Directives in `.agents/AGENTS.md`
- [ ] WP2: Modernize `implement-python-logic` and `implement-functional-test` Skills
- [ ] WP3: Embed Pre-Write Checklist in `implement-task` Skill
- [ ] WP4: QA Gate & Verification

### 3. Execution Log / Notes
*(Will be logged during implementation)*

---

## III. QA (Validation & Quality Gate)
<!-- To be populated during QA validation phase -->

### 1. Automated Verification
- [ ] Targeted tests pass
- [ ] Full QA suite passes (`poetry run python run_qa.py`)

### 2. Compliance Check
- [ ] Module size compliance (`MAX_MODULE_LINES <= 400` across all files)
- [ ] Google-style docstrings verified
- [ ] Test coverage >90% maintained

---

## IV. Post-Implementation & Archiving
- [ ] Zip execution log to `TASK-155-logs.zip`.
- [ ] Finalize task and update index.
