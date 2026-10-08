---
id: TASK-169
title: Central Test Resource Path Constant (Escalate LL-IMP-001)
type: task
status: validating
task_type: HARNESS_OPTIMIZATION
description: Escalate lesson LL-IMP-001 into guideline rule CDE-TST-014 by introducing a single central SUPPORT_RESOURCES_DIR constant, enforcing it via a compliance test, and migrating all tests that compute resource paths via Path(__file__).parents[N].
tags: [task, testing, fixtures, resources, compliance, lessons-learned, harness-optimization]
conversation_id: "663eebba-eeec-4fdd-9e15-df77f0c7cc9e"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-169: Central Test Resource Path Constant (Escalate LL-IMP-001)

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:**
  - Requirement: None
  - Bug Report: None
  - Lesson Learned: [LL-IMP-001](../../lessons_learned.md) (`[ESCALATE]`, 5 occurrences: TASK-159, TASK-161, TASK-162, TASK-168)
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (esp. [test_structure_guideline.md](../../guidelines/code/test_structure_guideline.md) `CDE-TST-007`)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `663eebba-eeec-4fdd-9e15-df77f0c7cc9e`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:** [TASK-169-logs.zip](./TASK-169-logs.zip) (Created during archiving)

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
Lesson `LL-IMP-001` reached 5 occurrences and is flagged `[ESCALATE]`. ~25+ test modules under `tests/functional/` each define a local `TEST_RESOURCES_DIR = Path(__file__).resolve().parents[N] / "support" / "resources"`; the `N` depends on directory depth and breaks whenever tests are moved (e.g. `test_ui_builder.py` uses `parents[3]`, others `parents[4]`). The constant `SUPPORT_RESOURCES_DIR` referenced by the lesson does not yet exist.

This task introduces central path constants for both test resources (`SUPPORT_RESOURCES_DIR`) and repository ancestry (`REPO_ROOT`, used by ~50 compliance/skill/script tests), graduates the lesson into guideline rule `CDE-TST-014`, enforces it with an automated compliance test, and migrates all ~73 existing offenders under `tests/`.

### 2. Functional & Technical Acceptance Criteria
- [ ] A canonical module `tests/functional/support/resources.py` exposes `SUPPORT_RESOURCES_DIR: Final[Path]` (plus derived constants `SUPPORT_SCENES_DIR`, `SUPPORT_ITEMS_FILE`, `SUPPORT_STORY_FILE`).
- [ ] A canonical module `tests/support/paths.py` exposes `REPO_ROOT: Final[Path]` (plus derived constants where reused ≥3 times, e.g. `SRC_DIR`, `DOCS_DIR`, `SKILLS_DIR`).
- [ ] New guideline rule `CDE-TST-014 Central Test Resource Path Constants` exists in `test_structure_guideline.md` (created via `create-guideline-rule`), with Good/Bad examples and checklist, `Type: Test`.
- [ ] Compliance test `tests/compliance/code/test_central_resource_paths.py` (marked `@pytest.mark.compliance("CDE-TST-014-C-01")`) fails if any module under `tests/` (excluding the two canonical modules `tests/support/paths.py` and `tests/functional/support/resources.py`) uses `Path(__file__)...parents[...]` or chained `.parent.parent`. Failure message names the offending file/line and points to `REPO_ROOT` / `SUPPORT_RESOURCES_DIR`.
- [ ] Compliance test is written and observed failing **before** the migration (test-first).
- [ ] All existing offenders under `tests/` are migrated; no local `TEST_RESOURCES_DIR` / ad-hoc `REPO_ROOT` computations remain.
- [ ] `LL-IMP-001` is marked `GRADUATED` (referencing `CDE-TST-014`) via `manage-lessons-learned`.
- [ ] `poetry run python run_qa.py` passes.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None.
- **Interface & API Changes:** New test-support module `tests/functional/support/resources.py`:
  ```python
  SUPPORT_RESOURCES_DIR: Final[Path] = Path(__file__).resolve().parent / "resources"
  SUPPORT_SCENES_DIR: Final[Path] = SUPPORT_RESOURCES_DIR / "data" / "scenes"
  SUPPORT_ITEMS_FILE: Final[Path] = SUPPORT_RESOURCES_DIR / "data" / "items.json"
  SUPPORT_STORY_FILE: Final[Path] = SUPPORT_RESOURCES_DIR / "story" / "main_story.json"
  ```
  Only canonical modules may anchor on `__file__`:
  ```python
  # tests/support/paths.py
  REPO_ROOT: Final[Path] = Path(__file__).resolve().parents[2]
  ```
  (`tests/support/` requires `__init__.py`; verify CDE-TST-013 root whitelist allows `support/` or extend it.)
- **Design Decisions & Patterns:**
  - Plain module constants (not pytest fixtures) → usable at module scope for `SCENES_PATH`-style constants and parametrization.
  - Detection via AST (not regex): flag `Attribute(attr="parents")` subscripts and ≥2 chained `.parent` on expressions rooted in `Path(__file__)`; allowlist only the two canonical modules.
  - Scope: `tests/` only. `demo_game/tests/` and `src/` are **out of scope** (review decision).
  - Note: `tests/compliance/support/config_loader.py` (TASK-163) is also an offender and must migrate to `REPO_ROOT`.
- **Review Decisions (2026-10-07):** Option B (resources + `REPO_ROOT`) accepted; `demo_game/tests/` out of scope; stale embedded template in `create-task` skill fixed separately as trivial doc fix.
- **Target Files & Symbol Contracts:**
  - *Module Size Pre-Flight Check:* Migration is 2–4 line edits per file (net LOC reduction); no file grows. New files < 100 LOC. Verify `test_structure_guideline.md` (~400 lines markdown; not subject to CDE-TST-011).
  - **WP1: Guideline & Compliance Test (test-first)**
    - Guideline: `docs/engineering/guidelines/code/test_structure_guideline.md` (add `CDE-TST-014`)
    - Compliance: `tests/compliance/code/test_central_resource_paths.py` (NEW)
  - **WP2: Central Constant Modules**
    - `tests/support/__init__.py`, `tests/support/paths.py` (NEW)
    - `tests/functional/support/resources.py` (NEW; check `__init__.py` presence in `tests/functional/support/`)
  - **WP3a: Migrate Resource Offenders (~24 files, `tests/functional/`)**
    - `tests/functional/unit/pacframework/core/{scene,narrative,json,inventory}/test_*.py`
    - `tests/functional/unit/pacframework/presentation/{views,ui,rendering,interactions}/test_*.py`
    - `tests/functional/unit/pacframework/rendering/animation/test_{manifest,lpc}.py`
    - `tests/functional/unit/pacframework/editor/views/test_scene_debug_view.py`
    - `tests/functional/unit/pacframework/builder/test_{ui,environment,context}_builder.py`
    - `tests/functional/integration/pacframework/rendering/test_synthetic_resources.py`
  - **WP3b: Migrate REPO_ROOT Offenders (~50 files)**
    - `tests/compliance/**` (incl. `support/config_loader.py`, `code/*`, `document/*`, root-level)
    - `tests/skills/*`, `tests/scripts/*`
    - Enumerate exhaustively via `grep_search "parents\[\d\]|\.parent\.parent" tests/`.
  - **WP4: Lessons & Docs Sync + QA Gate**
    - `docs/engineering/lessons_learned.md` → `LL-IMP-001` GRADUATED
    - Regenerate indices (`update_test_index.py`)
    - Verification: `poetry run python run_qa.py`
- **ADR Reference:** None (test-harness convention only).

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT" (deviations listed in II.3).
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] None (test harness only)

#### Documentation Changes
- [x] [MODIFY] `docs/engineering/guidelines/code/test_structure_guideline.md` — new `CDE-TST-014`; `CDE-TST-007` example updated; `CDE-TST-013` whitelist now includes `support/`.
- [x] [MODIFY] `docs/engineering/lessons_learned.md` — `LL-IMP-001` graduated -> `CDE-TST-014`, example import path corrected.
- [x] [MODIFY] `.agents/skills/create-task/SKILL.md` — embedded template replaced by reference to `task_template.md`.
- [x] [MODIFY] `docs/product/architecture/test_index.json` — regenerated.

#### Test Code Changes (New & Modified Tests)
- [x] **Compliance**
  - [NEW] `tests/compliance/code/test_central_test_paths.py` (`CDE-TST-014-C-01`, AST detector + synthetic self-test)
  - [MODIFY] `tests/compliance/code/test_test_structure.py` (root whitelist + `support`)
- [x] **Support**
  - [NEW] `tests/support/__init__.py`, `tests/support/paths.py` (`REPO_ROOT`, `SUPPORT_RESOURCES_DIR`, `SUPPORT_SCENES_DIR`, `SUPPORT_ITEMS_FILE`, `SUPPORT_STORY_FILE`)
- [x] **Migrated Tests**
  - [MODIFY] 27 files under `tests/functional/` (WP3a) and 46 files under `tests/compliance|skills|scripts/` (WP3b) via one-off AST-verified codemod (each replaced ancestor was checked to equal `REPO_ROOT` / `SUPPORT_RESOURCES_DIR` before rewriting), followed by `ruff --fix` (isort/unused imports) and `ruff format`.

### 3. Execution Log / Notes
- **Deviation 1 (single module):** Design froze two modules (`tests/functional/support/resources.py` + `tests/support/paths.py`). A module `resources.py` next to the existing data directory `resources/` would be ambiguous for the import system, so all constants live in the single canonical module `tests/support/paths.py` (CDE-TST-014 text updated accordingly; compliance exemption covers only this file).
- **Deviation 2 (CDE-TST-013):** The root whitelist forbade `tests/support/`; extended to allow `support/` exclusively for `paths.py` (anticipated in the design note).
- **Test-first:** The new compliance test failed with 81 violations in 79 files before migration and passes afterwards.
- **Local alias for `PROJECT_ROOT`:** Existing modules use `PROJECT_ROOT` widely; they now import `REPO_ROOT as PROJECT_ROOT` (no ancestry arithmetic) to keep the diff minimal.
- **Intermediate commits:** WP1/WP2 commits intentionally leave `test_central_test_paths.py` red until WP3 (test-first).
- **Repo-root `.parent.parent` in non-test `__file__` single `.parent` usages** (e.g. `Path(__file__).resolve().parent` in `resources/generator.py`) are intentionally not flagged by the rule.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Compliance Test:** `poetry run pytest tests/compliance/code/test_central_test_paths.py` -> 2 passed (failed with 81 violations before WP3).
- [x] **Fast Pre-Flight:** `poetry run ruff check tests` clean (full pre-flight covered by full QA).
- [x] **Full QA Check:** `poetry run python run_qa.py` -> all 12 checks PASS.

### 2. Compliance Check
- [x] No `TEST_RESOURCES_DIR` / `parents[N]` / chained `.parent` ancestry anchoring remains in `tests/` (enforced by `CDE-TST-014-C-01`).
- [x] Test coverage meets the framework's threshold requirements (QA gate passed).

### 3. Test & Verification Output
```text
SUMMARY (101.20s elapsed)
[PASS] Ruff Format Check (Framework)    [PASS] Ruff Format Check (Demo Game)
[PASS] Ruff Lint Check (Framework)      [PASS] Ruff Lint Check (Demo Game)
[PASS] Pyright Type Check (Framework)   [PASS] Pyright Type Check (Demo Game)
[PASS] Pytest Functional (Framework)    [PASS] Pytest Functional (Demo Game)
[PASS] Pytest Compliance (Framework)    [PASS] Pytest Compliance (Demo Game)
[PASS] Pytest Repository Scripts        [PASS] Pytest Agent Skills
All checks passed!
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 8 user turns / 96 agent steps
- **Total Tool Invocations:** 116
- **Top Tools:** `run_command`: 44 (37.9%), `view_file`: 23 (19.8%), `grep_search`: 20 (17.2%), `replace_file_content`: 11 (9.5%), `list_dir`: 6 (5.2%)
- **Code Churn:** +265 / -53 lines (Net: +212, Total: 318 across 16 files)
- **Read-to-Write Ratio:** 3.20 | **AST-to-View Ratio:** 0.00 | **Targeted Inspection Ratio:** 0.00

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (23 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json' or 'test_index.json' to map symbols and tests rapidly.
- 💡 Multiple failed commands detected (5 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (4 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (23 view_file calls) without consulting architectural indexes. Consult 'code_index.json' or 'test_index.json' first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- LL-IMP-001 (Incremented & Graduated): Centralizing test resource constants eliminates broken path ancestry calculations across restructured test subdirectories.
- LL-TOL-001 (Reaffirmed): Batch file migrations across dozens of files should be executed via a dedicated scratch Python script (`scratch/migrate_test_paths.py`) with UTF-8 encoding rather than multi-step inline shell replace commands.
- LL-TOL-003 (New Candidate): Cross-suite migrations should leverage `test_index.json` or `grep_search` with targeted path filters instead of broad exploratory `view_file` calls to keep orientation overhead low.


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-169-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
