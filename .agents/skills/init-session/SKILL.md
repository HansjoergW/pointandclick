---
name: init-session
description: Quickly orient and onboard an agent session with the Point & Click Adventure project. Reads project README, core architecture, recent task history (active, planned, and recently completed archived tasks), domain glossary, and QA verification commands to build an accurate mental model. Trigger when a user mentions "init session", "orient yourself", "wo stehen wir", "projektüberblick", "was wurde zuletzt gemacht", "get familiar with project", or at the start of a new working session.
---

# Init Session (Project Onboarding & Status Alignment)

This skill enables an AI agent to quickly get up to speed with the repository's current architecture, active/planned tasks, recent development history, and core domain terminology.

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
3. **Synchronize & Consult Codebase and Test Indizes:**
   - Run index synchronizers to ensure orientation data is fresh:
     ```powershell
     poetry run python scripts/update_code_index.py
     poetry run python scripts/update_test_index.py
     ```
   - Consult `docs/product/architecture/code_index.json` as the canonical reference for framework modules, layers, and symbols to avoid exploratory file search overhead.
   - Consult `docs/product/architecture/test_index.json` to map test suites, cases, and compliance markers.

### Step 2: Check Active, Planned, and Recent Tasks
1. **Active Tasks:** Inspect `docs/engineering/tasks/active/`.
   - If a task file exists (e.g. `TASK-085-*.md`), read Section I (WHAT) and Section II (HOW) to determine the exact current progress.
2. **Planned Tasks:** Inspect `docs/engineering/tasks/planned/` to see upcoming scheduled work items.
3. **Recently Completed Tasks:** Inspect `docs/engineering/tasks/archive/`.
   - Identify the 3 to 5 highest numbered `TASK-*.md` files (e.g. TASK-082, TASK-083, TASK-084).
   - Briefly inspect their Section I.1 (Goal) and metadata to understand recent changes, refactorings, or added capabilities.

### Step 3: Domain Concepts & Ubiquitous Language Quick-Check
1. Inspect `docs/domain/glossary.md` to refresh memory on core domain terms:
   - `Room / Scene`, `Walkbox`, `Hotspot`, `Inventory Item`, `Inventory State`, `Verb Coin`, `ActionList`, `Pathfinding (A*)`, `Point`, `Dimension`.
   - Note forbidden terms (e.g. do not say "Screen/Stage/Level" for Scene, "Trigger/Click Zone" for Hotspot).

### Step 4: Verification & Execution Commands
Verify the essential developer commands:
- **Full QA Suite:** `poetry run python run_qa.py` (Linter, Formatter, Pyright Typechecker, Pytest with Coverage; default compact mode <25 lines, full logs in `build/qa_last_run.log`).
- **Run Functional Tests:** `poetry run pytest tests/`
- **Run Demo Game:** `.\run_game.cmd` or run `poetry run python demo_game/src/game/main.py`

---

## 3. Output Format: Onboarding Status Report

After collecting the context, provide a concise, structured status report to the user in **English** (adhering to communication guidelines):

```markdown
### 🧭 Projekt-Status & Orientierung (Point & Click Adventure Engine)

**Architektur & Basis:**
- **Framework (`src/pacframework/`):** Python 3.12, Arcade 3.0, Ink (`bink`), Pydantic v2.
- **Codebase Index:** `docs/product/architecture/code_index.json` (automatisch synchronisiert).
- **Test Codebase Index:** `docs/product/architecture/test_index.json` (automatisch synchronisiert).
- **Demo Game (`demo_game/`):** Standalone-Referenzspiel.
- **Qualitätssicherung:** `poetry run python run_qa.py` (Ruff, Pyright, Pytest >90% Coverage; token-optimiert, vollständiges Log in `build/qa_last_run.log`).
- **Aktive Token- & AST-Direktive:** Code-, Test- und Symbol-Inspektionen erfolgen zwingend über `inspect_ast.py`, `code_index.json` und `test_index.json` (kein exploratives `view_file` auf Python-Dateien >200 Zeilen).

**Kürzlich erledigte Tasks (Archiv):**
- **TASK-XXX:** [Kurzbeschreibung des Ziels]
- **TASK-YYY:** [Kurzbeschreibung des Ziels]
- **TASK-ZZZ:** [Kurzbeschreibung des Ziels]

**Aktueller Status:**
- **Aktiver Task (`tasks/active/`):** [Keiner / Name des aktiven Tasks mit aktuellem Status]
- **Geplante Tasks (`tasks/planned/`):** [Keine / Liste der anstehenden Tasks]

**Bereite Workflows & Nächste Schritte:**
- [Vorschlag für den nächsten Schritt oder Frage an den Benutzer, wie vorgegangen werden soll]
```
