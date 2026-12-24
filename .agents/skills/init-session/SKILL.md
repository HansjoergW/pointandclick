---
name: init-session
description: Quickly orient and onboard an agent session with the Point & Click Adventure project. Reads project README, core architecture, recent task history (active, planned, and recently completed archived tasks), domain glossary, and QA verification commands to build an accurate mental model. Trigger when a user mentions "init session", "orient yourself", "wo stehen wir", "projektüberblick", "was wurde zuletzt gemacht", "get familiar with project", or at the start of a new working session.
---

# Init Session (Project Onboarding & Status Alignment)

This skill enables an AI agent to quickly get up to speed with the repository's current architecture, active/planned tasks, recent development history, and core domain terminology.

> [!IMPORTANT]
> **Strict Language Directive:** All agent interactions, thought processes, status reports, and answers during and following this session MUST be strictly in **English**. Even if the user initiates the prompt in German, do not switch to German.

---

## 1. Objectives

When executed, this skill systematically collects the necessary context to answer:
1. **What is this project and how is it structured?** (Architecture & Separation of Concerns)
2. **What domain terminology and rules must be respected?** (Ubiquitous Language)
3. **What is currently in progress or planned?** (Active & Planned Tasks)
4. **What was recently implemented or changed?** (Recent Archive History)
5. **How are changes verified and executed?** (Tooling & QA Gates)

---

## 2. Onboarding Workflow Steps

Execute the following steps sequentially:

### Step 1: Read High-Level Project Overview & Architecture
1. Read `README.md` to understand high-level features, launch commands, and repository layout.
2. Read `.agents/AGENTS.md` (Section 0) and `docs/product/architecture/tech_stack.md` to verify:
   - **Framework Engine:** Reusable core in `src/pacframework/` (Arcade, Ink/bink, Pydantic/jsonschema, Pathfinding, UI Sections, Camera).
   - **Standalone Demo Game:** Implementation in `demo_game/` with `demo_game/src/game/main.py`.
   - **JSON Schemas:** Validation schemas in `data/schemas/`.
   - **Test Suite:** Engine tests in `tests/` (compliance + functional).
3. **Verify Worktree `.venv` & Synchronize Architectural Module Map and Indizes:**
   - **Windows Linked Git Worktree Guard:** Before invoking `poetry run`, verify `.venv` exists as a directory junction in linked worktrees (`Get-Item .venv -ErrorAction SilentlyContinue | Select-Object LinkType`). If missing (or an unpopulated directory), run `python tools/worktree_setup.py` first so Poetry does not auto-create an empty `.venv`.
   - Run index synchronizers to ensure orientation data is fresh:
     ```powershell
     poetry run python -m tools.indexing
     ```
   - Consult `docs/product/architecture/module_map.md` (<130 lines) as the primary bird's-eye architectural guide for package responsibilities and key entrypoints.
   - Consult `docs/product/architecture/code_index.json` via `inspect_ast.py` as the canonical reference for symbols and layers.
   - Consult `docs/product/architecture/test_index.json` via `inspect_ast.py tests` to map test suites, cases, and compliance markers.

### Step 2: Check Active, Planned, and Recent Tasks
1. **Active Tasks:** Inspect `docs/engineering/tasks/active/`.
   - If a task file exists (e.g. `TASK-085-*.md`), read Section I (WHAT) and Section II (HOW) to determine the exact current progress.
2. **Planned Tasks:** Inspect `docs/engineering/tasks/planned/` to see upcoming scheduled work items.
3. **Recently Completed Tasks:** Inspect `docs/engineering/tasks/archive/`.
   - Identify the 3 to 5 highest numbered `TASK-*.md` files (e.g. TASK-082, TASK-083, TASK-084).
   - Briefly inspect their Section I.1 (Goal) and metadata to understand recent changes, refactorings, or added capabilities.

### Step 2b: Check Active Specifications & SpecSessions
1. **Context Specifications:** Inspect `docs/product/specs/` (`dsn/`, `fw/`, `game/`) to identify established domain specifications.
2. **Active & Planned SpecSessions:** Check `docs/engineering/specs/active/` and `docs/engineering/specs/planned/` for ongoing specification work.

### Step 3: Domain Concepts & Ubiquitous Language Quick-Check
1. Inspect `docs/domain/glossary.md` to refresh memory on core domain terms:
   - `Room / Scene`, `Walkbox`, `Hotspot`, `Inventory Item`, `Inventory State`, `Verb Coin`, `ActionList`, `Pathfinding (A*)`, `Point`, `Dimension`.
   - Note forbidden terms (e.g. do not say "Screen/Stage/Level" for Scene, "Trigger/Click Zone" for Hotspot).

### Step 3b: Active Lessons Learned & Escalation Check
1. Inspect `docs/engineering/lessons_learned.md` (or run `poetry run python .agents/skills/manage-lessons-learned/scripts/manage_lessons.py list --active`).
2. Note any `[ESCALATE]` items (occurrences >= 3) and top active friction patterns to prevent recurring mistakes during the session.

### Step 4: Verification & Execution Commands
Verify the essential developer commands:
- **Full QA Suite:** `poetry run python run_qa.py` (Linter, Formatter, Pyright Typechecker, Pytest with Coverage; default compact mode <25 lines, full logs in `build/qa_last_run.log`).
- **Run Functional Tests:** `poetry run pytest tests/`
- **Run Demo Game:** `.\run_game.cmd` or run `poetry run python demo_game/src/game/main.py`
- **Fresh Git Worktree Setup (Windows):** `python tools/worktree_setup.py` (links `.venv` and `demo_game/.venv` via directory junctions to the primary worktree, avoiding Windows `MAX_PATH` `poetry install` issues).

---

## 3. Output Format: Onboarding Status Report

After collecting the context, provide a concise, structured status report to the user in **English** (adhering to communication guidelines):

```markdown
### 🧭 Project Status & Orientation (Point & Click Adventure Engine)

**Architecture & Core Foundations:**
- **Framework (`src/pacframework/`):** Python 3.12, Arcade 3.3.3, Ink (`bink`), Pydantic v2.
- **Architectural Module Map:** `docs/product/architecture/module_map.md` (high-level orientation guide).
- **Codebase Index:** `docs/product/architecture/code_index.json` (automatically synchronized).
- **Test Codebase Index:** `docs/product/architecture/test_index.json` (automatically synchronized).
- **Demo Game (`demo_game/`):** Standalone reference implementation.
- **Quality Assurance Gate:** `poetry run python run_qa.py` (Ruff, Pyright, Pytest >90% Coverage; token-optimized, full log in `build/qa_last_run.log`).
- **AST & Anti-Over-Exploration Directives:** Code, test, and symbol navigations strictly utilize `inspect_ast.py`, `code_index.json`, and `test_index.json` (no exploratory `view_file` on Python source files >200 lines).

**Recently Completed Tasks (Archive):**
- **TASK-XXX:** [Brief description of goal]
- **TASK-YYY:** [Brief description of goal]
- **TASK-ZZZ:** [Brief description of goal]

**Current Status:**
- **Active Task (`tasks/active/`):** [None / Name of active task with current status]
- **Planned Tasks (`tasks/planned/`):** [None / List of upcoming tasks]

**Next Steps & Ready Workflows:**
- [Proposal for next step or question to user regarding how to proceed]
```
