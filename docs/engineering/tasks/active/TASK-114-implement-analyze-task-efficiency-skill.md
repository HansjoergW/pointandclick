---
id: TASK-114
title: Implement analyze-task-efficiency Skill and Transcript Log Analysis Tooling
type: task
status: active
task_type: FEATURE_IMPLEMENTATION
description: Implement a specialized ASE skill and script to audit archived conversation logs (transcript.jsonl in TASK-XXX-logs.zip), detecting redundant file inspections, cognitive bottlenecks, error loops, and optimization potentials for new skills, indices, or model allocations.
tags: [task, skill, efficiency, token-optimization, transcript-analysis, ase-framework]
conversation_id: "bc50ea56-5cac-4629-b590-525f58ed7e41"
references:
  requirement: null
  bug_report: null
  adr: null
  guidelines: docs/engineering/guidelines/code/test_structure_guideline.md
---

# TASK-114: Implement analyze-task-efficiency Skill and Transcript Log Analysis Tooling

## metadata
- **Status:** ACTIVE
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): null
  - Active Guidelines: 
    - [docs/engineering/guidelines/code/test_structure_guideline.md](../../../engineering/guidelines/code/test_structure_guideline.md)
    - [docs/engineering/guidelines/architecture/layers_module_guideline.md](../../../engineering/guidelines/architecture/layers_module_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `bc50ea56-5cac-4629-b590-525f58ed7e41`
  - **Design & Thought Log:** [TASK-114-thoughts.md](../../../scratch/TASK-114-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-114-preparation-logs.zip](./TASK-114-preparation-logs.zip) (Archived initial design & preparation conversation)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
When completing tasks, full conversation transcripts are archived into `docs/engineering/tasks/archive/TASK-XXX-logs.zip` as `transcript.jsonl`. Currently, there is no automated mechanism to systematically evaluate these logs for process efficiency, token waste, and cognitive overhead.

The goal of this task is to create:
1. A specialized analysis script (`.agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py`) that parses `transcript.jsonl` files directly from zip archives in memory.
2. A new ASE agent skill (`.agents/skills/analyze-task-efficiency/SKILL.md`) enabling the agent to audit one or more tasks and generate concrete recommendations (e.g. redundant file inspections, missing architectural indices, recurring error loops, or tasks suited for different model classes).
3. A unit/functional test suite to ensure deterministic analysis metrics and zip log handling.

### 2. Functional & Technical Acceptance Criteria
- [ ] Analysis script `.agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py` is implemented and executable via Python.
- [ ] Supports analyzing:
  - A single task: `--task TASK-108`
  - The last N archived tasks: `--recent 5`
  - All archived tasks: `--all`
- [ ] Analyzes and outputs key efficiency metrics:
  - **Turn & Step Count:** Total interaction turns, user prompts, agent tool executions.
  - **Tool Distribution:** Call counts and percentages across tools (`view_file`, `grep_search`, `replace_file_content`, `run_command`, etc.).
  - **File Inspection Hotspots:** Top files repeatedly read via `view_file` (with read counts and estimated byte/token volume).
  - **Orientation Friction:** Search loops and exploratory commands before the first code modification.
  - **Error & Retry Loops:** Command failures, test re-runs, and lint/type correction iterations.
- [ ] Generates heuristic recommendations based on detected thresholds:
  - *Module Splitting / Indexing:* When a file exceeds inspection frequency thresholds.
  - *Skill Creation Candidates:* When recurring manual investigation or setup patterns are detected.
  - *Model Selection Advice:* Categorization into high-reasoning vs. low-reasoning/scaffolding tasks.
- [ ] Full skill definition `.agents/skills/analyze-task-efficiency/SKILL.md` documenting triggering phrases, command usage, and structured report formatting.
- [ ] Automated tests cover log parsing, metric extraction, and error handling for missing/corrupted archives.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **CLI & Script Interface:**
  - `python .agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py [--task TASK-XXX] [--recent N] [--all] [--json] [--output-file path]`
- **Data Models:**
  - `TaskEfficiencyReport`: Dataclass containing `task_id`, `turn_count`, `tool_frequencies`, `file_view_counts`, `failed_command_count`, `recommendations`.
- **Location & Architecture:**
  - Located under `.agents/skills/analyze-task-efficiency/` adhering to the standard ASE skill layout.
  - Independent of framework runtime dependencies (pure standard library: `zipfile`, `json`, `argparse`, `dataclasses`, `pathlib`).
- **Test Architecture & Categorization:**
  - Skill tests reside in `tests/skills/` (isolated from engine runtime tests under `tests/functional/` and not counted toward `src/` runtime test coverage).
  - Guidelines and compliance tests updated to permit `tests/skills/` as a designated test suite.
  - `run_qa.py` executes skill tests as an isolated step or via `--with-skills` / when skill tests exist, ensuring zero impact on engine `--cov=src` calculations.

### 4. Work Packages
- **WP1: Guidelines & Test Infrastructure for Skills**
  - Update `docs/engineering/guidelines/code/test_structure_guideline.md` to define `tests/skills/` for agent skills and developer tooling.
  - Update `tests/compliance/code/test_test_structure.py` to recognize and enforce `tests/skills/` structure without conflicting with mirrored `src/` unit tests.
  - Update `run_qa.py` (and pyproject / pytest config if needed) to run `tests/skills/` cleanly without diluting `src/` coverage.
- **WP2: Core Log Analysis Script**
  - Implement `.agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py` using pure standard library (`zipfile`, `json`, `argparse`, `dataclasses`, `pathlib`).
  - Implement parsing of `transcript.jsonl` from zip archives in memory, metric calculations (turns, tool frequencies, file view counts, retry loops), and heuristic recommendation rules.
- **WP3: Dedicated Skill Unit Tests**
  - Implement `tests/skills/test_analyze_task_efficiency.py` covering archive extraction, metric calculations, heuristic thresholds, and CLI arguments with synthetic fixtures.
- **WP4: Skill Definition & Validation**
  - Create `.agents/skills/analyze-task-efficiency/SKILL.md` documenting triggering conditions, parameters, and Markdown report layout.
  - Run verification via `poetry run python run_qa.py` and execute the script against recent archived tasks to validate real-world output.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Phase 1: Guidelines & Infrastructure
- [x] **Guidelines & Compliance Tests**
  - [MODIFY] `docs/engineering/guidelines/code/test_structure_guideline.md` (Added CDE-TST-010 for `tests/skills/`)
  - [MODIFY] `tests/compliance/code/test_test_structure.py` (Added `test_skill_tests_naming_and_isolation` compliance check)
  - [MODIFY] `run_qa.py` (Added independent check for `tests/skills/` without affecting `--cov=src`)

#### Phase 2: Skill Source Code Changes
- [x] **Component: Agent Skills & Tooling**
  - [NEW] `.agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py`
  - [x] `.agents/skills/analyze-task-efficiency/SKILL.md`

#### Phase 3: Test Code Changes
- [x] **Skill Tests**
  - [NEW] `tests/skills/test_analyze_task_efficiency.py`

### 3. Execution Log / Notes
- **WP1 Completed:**
  - Added engineering rule `CDE-TST-010` to `docs/engineering/guidelines/code/test_structure_guideline.md`.
  - Added compliance test `test_skill_tests_naming_and_isolation` in `tests/compliance/code/test_test_structure.py`.
  - Updated `run_qa.py` to conditionally execute `pytest tests/skills/` without mutating or polluting `--cov=src` calculation.
  - Verified compliance tests pass cleanly (`poetry run pytest tests/compliance/code/test_test_structure.py`).
- **WP2 & WP3 Completed:**
  - Implemented `.agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py`:
    - Reads and parses `transcript.jsonl` directly from zip archives in memory.
    - Computes step/turn counts, tool frequencies, file view inspection hotspots, orientation calls before first edit, and command failures.
    - Generates actionable heuristic recommendations.
    - Supports `--task`, `--recent`, `--all`, `--json`, and `--output-file`.
  - Implemented `tests/skills/test_analyze_task_efficiency.py` with synthetic fixtures covering parsing, threshold recommendations, corrupt/missing archives, sorting, and CLI runs.
  - Updated `pyrightconfig.json` and `pyproject.toml` to recognize the new skill script path in type checking.
  - Formatted and validated against Ruff linter.
  - Executed full QA suite (`poetry run python run_qa.py`): All checks including `Pytest Agent Skills` passed.
- **WP4 Completed:**
  - Created `.agents/skills/analyze-task-efficiency/SKILL.md` with complete trigger documentation, CLI workflow, metrics interpretation, and report structure.
  - Executed verification run against real historical task archives (`--recent 3`: TASK-119, TASK-118, TASK-117), validating exact extraction of step types, tool distributions, and bottleneck recommendations.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] `poetry run python run_qa.py` (Formatting, Ruff Linting, Pyright Type Checking, Pytest Coverage >= 90%).

### 2. Compliance Check
- [x] Zero positional arguments enforced in public signatures.
- [x] Script runs cross-platform without platform-dependent path issues.

### 3. Test & Verification Output
```bash
  SUMMARY
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
  [PASS]  Pytest Agent Skills
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
  [PASS]  Pytest Functional (Demo Game)
  [PASS]  Pytest Compliance (Demo Game)
  All checks passed!
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-114-logs.zip`.
- [ ] Move task file to `docs/engineering/tasks/archive/`.
