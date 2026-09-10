---
id: TASK-114
title: Implement analyze-task-efficiency Skill and Transcript Log Analysis Tooling
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: Implement a specialized ASE skill and script to audit archived conversation logs (transcript.jsonl in TASK-XXX-logs.zip), detecting redundant file inspections, cognitive bottlenecks, error loops, and optimization potentials for new skills, indices, or model allocations.
tags: [task, skill, efficiency, token-optimization, transcript-analysis, ase-framework]
conversation_id: "bc50ea56-5cac-4629-b590-525f58ed7e41"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-114: Implement analyze-task-efficiency Skill and Transcript Log Analysis Tooling

## metadata
- **Status:** PLANNED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): null
  - Active Guidelines: [docs/engineering/guidelines/architecture/layers_module_guideline.md](../../../engineering/guidelines/architecture/layers_module_guideline.md)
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

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Agent Skills & Tooling**
  - [NEW] `.agents/skills/analyze-task-efficiency/SKILL.md`
  - [NEW] `.agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py`

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [NEW] `tests/functional/skills/test_analyze_task_efficiency.py`

### 3. Execution Log / Notes
*(To be populated during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] `poetry run python run_qa.py` (Formatting, Ruff Linting, Pyright Type Checking, Pytest Coverage >= 90%).

### 2. Compliance Check
- [ ] Zero positional arguments enforced in public signatures.
- [ ] Script runs cross-platform without platform-dependent path issues.

### 3. Test & Verification Output
```bash
# To be filled during QA
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-114-logs.zip`.
- [ ] Move task file to `docs/engineering/tasks/archive/`.
