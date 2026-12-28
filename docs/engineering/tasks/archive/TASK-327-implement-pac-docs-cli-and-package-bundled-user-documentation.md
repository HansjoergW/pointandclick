---
id: TASK-327
title: Implement pac docs CLI and Package-Bundled User Documentation
type: task
status: validating
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-327: Implement pac docs CLI and Package-Bundled User Documentation."
tags: [task, feature_implementation]
---

# TASK-327: Implement pac docs CLI and Package-Bundled User Documentation

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Specification: [FW-CLI.md](../../../product/specs/fw/FW-CLI.md) (`F-FW-CLI-005`)
  - Architecture Blueprint: [game_production_ecosystem.md](../../../product/architecture/game_production_ecosystem.md)
  - Backlog: [game_production_ecosystem_backlog.md](../../../IdeasGathering/game_production_ecosystem_backlog.md) (`CLI-05`, `SKL-00b`)
  - Use Case: [UC-FW-012-developer-cli-workflows.md](../../../product/usecases/fw/UC-FW-012-developer-cli-workflows.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (`CDE-PYT-018`, `CDE-TST-001`, `CDE-TST-011`, `DOC-SPC-006`, `P-CDE-PYT-007`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `3cd1f4d8-18ca-4410-9768-ac96dc14f288`
  - **Implementation Conversation ID:** `3f3a761b-7d1f-46ff-9df9-e03e07642447`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-327-thoughts.md](../../../scratch/TASK-327-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-327-preparation-logs.zip](./TASK-327-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-327-logs.zip](./TASK-327-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-327-retro-logs.zip](./TASK-327-retro-logs.zip) (Optional)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST MCP -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or call `call_mcp_tool(ServerName="ast-inspector", ToolName="ast_get_map", Arguments={})` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation (MCP Primary):** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites directly via `call_mcp_tool(ServerName="ast-inspector", ...)` (`ast_get_map`, `ast_get_modules`, `ast_find_symbol`, `ast_get_outline`, `ast_get_imports`, `ast_get_signature`, `ast_get_body`, `ast_get_callers`, `ast_get_subclasses`, `ast_get_impact`, `ast_find_tests`, `ast_get_test_func`). Fall back to `inspect_ast.py` CLI only if the MCP server is unavailable.
  3. **Targeted View Only:** Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited. `view_file` is reserved exclusively for pinpointing exact line ranges immediately before applying edits with `replace_file_content`.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)
<!--
To be filled out during the task planning phase and frozen after review. 
No modifications allowed during implementation without moving the task back to UNDER_REVIEW.
-->

### 1. Goal
Provide a release-realistic, version-locked way for standalone game projects (such as `pac-demo-project`) and their AI agents to discover, browse, read, and search `PACFramework`, `PAC Scene Designer`, and `Game Production Playbook` user documentation (`docs/user/`) directly from the installed `pacframework` distribution. Package `docs/user/` into the `pacframework` distribution, expose a `pac docs` CLI command group (`path`, `list`, `read`, `search`) under `src/paccli/`, and upgrade `pac-demo-project/.agents/skills/pacframework-docs/SKILL.md` from the temporary Option B Python one-liner to invoke `poetry run pac docs ...` (Option A).

### 2. Functional & Technical Acceptance Criteria
- [x] **Specification First (`SPEC-FW-CLI`):**
  - `docs/product/specs/fw/FW-CLI.md` defines `F-FW-CLI-005` (`pac docs` user documentation lookup, constraints `C-001`..`C-005`) as `DEFINED` and is promoted to `IMPLEMENTED` / `Tested: true` upon completion.
- [x] **Package-Bundled User Docs & Deterministic Root Resolution (`F-FW-CLI-005-C-001`):**
  - `pyproject.toml` includes `docs/user/**/*.md` as package data inside the `pacframework` distribution so wheel/sdist installs ship user documentation alongside the code.
  - Documentation root resolution follows strict deterministic precedence:
    1. Explicit `PAC_DOCS_DIR` environment variable override (raises a clear `click.ClickException` if set to a non-existent directory).
    2. Bundled package resources inside the installed `pacframework` distribution (`importlib.resources` / package data path).
    3. Editable-install repository fallback (`<repo_root>/docs/user`) when running from a development checkout.
  - Fails fast with a descriptive `click.ClickException` if no valid documentation directory can be resolved.
- [x] **`pac docs` CLI Subcommands (`F-FW-CLI-005-C-002`..`C-005`):**
  - `pac docs path` prints the resolved absolute path to the documentation root.
  - `pac docs list [--section <framework|designer|gamedev>]` lists available Markdown topics as normalized POSIX relative paths (e.g., `framework/content-author/scenes-and-rendering.md`, `gamedev/art-bible-and-assets.md`) sorted deterministically, optionally showing each document's title/description from YAML frontmatter.
  - `pac docs read <topic>` prints the full UTF-8 content of a topic (accepting with or without `.md` suffix, e.g. `gamedev/story-and-puzzles` or `gamedev/story-and-puzzles.md`). Rejects path traversal (`..` or absolute paths outside the docs root) and unknown topics with a clear `click.ClickException`.
  - `pac docs search <query> [--section <framework|designer|gamedev>] [--max-results <int>]` performs case-insensitive search across filenames, titles, and body lines, printing concise `topic:line: excerpt` matches (or a clean "No matches found" message).
- [x] **CLI Reference & E2E Traceability (`DOC-SPC-006`):**
  - `docs/user/framework/cli-reference.md` documents `pac docs` (`path`, `list`, `read`, `search`) and `PAC_DOCS_DIR`.
  - `docs/product/usecases/fw/UC-FW-012-developer-cli-workflows.md`, `docs/product/usecases/fw/e2e_coverage.yaml`, and `tests/functional/e2e/pacframework/test_e2e_fw_cli.py` cover `F-FW-CLI-005` end-to-end.
- [x] **Sibling Repo Skill Migration (Option B -> Option A in `C:\ieu\projects\pac-demo-project`):** *(Deferred per user instruction due to parallel work in `pac-demo-project`; to be executed separately once `pac-demo-project` is ready.)*
  - Update `C:\ieu\projects\pac-demo-project\.agents\skills\pacframework-docs\SKILL.md` to replace the temporary Option B Python one-liner with `poetry run pac docs list`, `poetry run pac docs read <topic>`, `poetry run pac docs search <query>`, and `poetry run pac docs path`, removing the temporary migration note.
  - Verify `poetry run pac docs list` and `poetry run pac docs read gamedev/README.md` succeed cleanly from inside `C:\ieu\projects\pac-demo-project`.
- [x] **Quality Gate:**
  - `poetry run python run_qa.py` passes cleanly (100% green, >90% coverage, zero compliance violations).

### 3. Architecture & Design Specification (The "Design-Freeze")
#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `F-FW-CLI-005` | Feature | Package-bundled user documentation lookup via `pac docs` | [x] | [x] | [x] |
| `F-FW-CLI-005-C-001` | Constraint | Deterministic docs root resolution (`PAC_DOCS_DIR` -> bundled package data -> editable repo fallback) | [x] | [x] | [x] |
| `F-FW-CLI-005-C-002` | Constraint | Registers `docs` group on root `pac` CLI and `pac docs path` prints resolved docs root | [x] | [x] | [x] |
| `F-FW-CLI-005-C-003` | Constraint | `pac docs list [--section]` lists sorted relative topics with section filtering | [x] | [x] | [x] |
| `F-FW-CLI-005-C-004` | Constraint | `pac docs read <topic>` prints topic content and blocks path traversal / unknown topics | [x] | [x] | [x] |
| `F-FW-CLI-005-C-005` | Constraint | `pac docs search <query> [--section] [--max-results]` performs case-insensitive topic/content search | [x] | [x] | [x] |

- **Data Model Changes:**
  - Lightweight frozen dataclasses in `src/paccli/commands/docs_service.py`: `DocTopicEntry(topic: str, section: str, title: str, path: Path)` and `DocSearchMatch(topic: str, line_number: int, excerpt: str)`.
- **Interface & API Changes:**
  - New Click group `docs_group` (CLI name `docs`) in `src/paccli/commands/docs.py`, registered in `src/paccli/main.py` via `cli.add_command(docs_group)`.
  - Pure service helpers in `src/paccli/commands/docs_service.py` enforcing keyword-only arguments (`*`):
    - `resolve_docs_root(*, env_override: str | None = None, package_root: Path | None = None) -> Path`
    - `list_doc_topics(*, docs_root: Path, section: str | None = None) -> list[DocTopicEntry]`
    - `read_doc_topic(*, docs_root: Path, topic: str) -> str`
    - `search_doc_topics(*, docs_root: Path, query: str, section: str | None = None, max_results: int = 25) -> list[DocSearchMatch]`
- **Design Decisions & Patterns:**
  - **Service / CLI Split:** Keep all filesystem resolution, frontmatter title extraction, path-traversal validation (`resolved.is_relative_to(docs_root.resolve())`), and search logic in `docs_service.py`, leaving `docs.py` as a thin Click presentation/error-translation adapter.
  - **Frozen Wheel Packaging Strategy (Option 1):** Map `docs/user` into `paccli/_bundled_docs/user` at build time via Poetry `packages` (`{ include = "user", from = "docs", to = "paccli/_bundled_docs" }` in `pyproject.toml`), achieving zero git duplication and zero top-level `site-packages/docs/` collision. Runtime lookup resolves `PAC_DOCS_DIR` -> `importlib.resources.files("paccli").joinpath("_bundled_docs", "user")` -> editable repo root `<repo_root>/docs/user`.
  - **No Hardcoded Sibling Paths:** Neither `paccli` nor `pac-demo-project` ever hardcodes `../pointAndClick`.
- **Declarative Overrides & Behavior Suppression:**
  - `PAC_DOCS_DIR` environment variable provides a declarative override for custom/staged documentation roots in tests or CI.
- **Target Files & Work Packages:**
  - [x] **WP1: Package-Data Configuration & Pure Documentation Resolver Service**
    - Source: `pyproject.toml` (`packages` entry mapping `docs/user` -> `paccli/_bundled_docs/user`), `src/paccli/commands/docs_service.py` (NEW)
    - Tests: `tests/functional/unit/paccli/commands/test_docs_service.py` (NEW — mirrors `src/paccli/commands/docs_service.py` 1:1)
    - Gate: `poetry run pytest tests/functional/unit/paccli/commands/test_docs_service.py` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: `pac docs` Click Subcommands & Root Registration**
    - Source: `src/paccli/commands/docs.py` (NEW, `docs_group`), `src/paccli/main.py` (`cli.add_command(docs_group)`)
    - Tests: `tests/functional/unit/paccli/commands/test_docs.py` (NEW — mirrors `src/paccli/commands/docs.py` 1:1), `tests/functional/unit/paccli/test_main.py` (verify `docs` listed in root help)
    - Gate: `poetry run pytest tests/functional/unit/paccli/` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: E2E Coverage, Spec Status Sync, CLI Reference Docs & `pac-demo-project` Skill Upgrade (Option B -> Option A)** *(Note: `pac-demo-project` sibling repo update deferred per user instruction until parallel work in `pac-demo-project` completes)*
    - Docs/Spec: `docs/product/specs/fw/FW-CLI.md` (promote `F-FW-CLI-005` & `C-001`..`C-005` to `IMPLEMENTED` / `Tested: true`), `docs/user/framework/cli-reference.md`, `docs/product/usecases/fw/UC-FW-012-developer-cli-workflows.md`, `docs/product/usecases/fw/e2e_coverage.yaml`
    - Tests: `tests/functional/e2e/pacframework/test_e2e_fw_cli.py`
    - Sibling Repo (`C:\ieu\projects\pac-demo-project`): `.agents/skills/pacframework-docs/SKILL.md` (replace Option B one-liner with `poetry run pac docs ...` commands & verify from `pac-demo-project`)
    - Gate: `poetry run pytest tests/functional/e2e/pacframework/test_e2e_fw_cli.py` + `poetry run python -m tools.ase_compliance e2e-coverage --context fw --only-uncovered` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP4: Compliance, Independent Audit & Full Quality Gate**
    - Verification: `poetry run python run_qa.py` (Full monolithic QA gate) + independent read-only subagent audit against `SPEC-FW-CLI` and active guidelines -> final atomic commit

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :---: | :---: | :--- |
  | `pyproject.toml` | Config | 298 | +6 | Keep (Green zone) |
  | `src/paccli/main.py` | Source | 41 | +4 | Keep (Green zone) |
  | `src/paccli/commands/docs_service.py` | Source (NEW) | 0 | +150 | Keep (Green zone) |
  | `src/paccli/commands/docs.py` | Source (NEW) | 0 | +110 | Keep (Green zone) |
  | `tests/functional/unit/paccli/commands/test_docs_service.py` | Test (NEW) | 0 | +160 | Keep (Green zone; mirrors `docs_service.py`) |
  | `tests/functional/unit/paccli/commands/test_docs.py` | Test (NEW) | 0 | +130 | Keep (Green zone; mirrors `docs.py`) |
  | `tests/functional/unit/paccli/test_main.py` | Test | 47 | +5 | Keep (Green zone) |
  | `tests/functional/e2e/pacframework/test_e2e_fw_cli.py` | E2E Test | 182 | +65 | Keep (Green zone ~247 LOC) |
  | `docs/product/specs/fw/FW-CLI.md` | Spec | 111 | +25 | Keep |
  | `docs/user/framework/cli-reference.md` | User Doc | 175 | +45 | Keep |
  | `C:\ieu\projects\pac-demo-project\.agents\skills\pacframework-docs\SKILL.md` | Skill (Sibling) | 68 | -5 / +15 | Keep (Option B -> Option A migration) |
- **ADR Reference:** None (follows existing `src/paccli/commands/` Click subcommand pattern).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](../../guidelines/).
*(Minor implementation note: `docs_service.py` resolves bundled package data via static `Path(__file__).resolve().parents[1] / "_bundled_docs" / "user"` instead of `from importlib import resources` to comply with `CDE-PYT-015`; `docs/user/__init__.py` was added so `poetry-core>=2.0` packages all 29 `docs/user/**/*.md` files into the wheel. Sibling repo `pac-demo-project` `SKILL.md` migration is intentionally deferred per user instruction until parallel work there completes.)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Package Bundling & Documentation Service (WP1)**
  - [MODIFY] [pyproject.toml](file:///c:/ieu/projects/pointAndClick/pyproject.toml) — Added `{ include = "user", from = "docs", to = "paccli/_bundled_docs" }` package mapping and CLI/path keyword-only whitelist entries.
  - [NEW] [docs/user/__init__.py](file:///c:/ieu/projects/pointAndClick/docs/user/__init__.py) — Minimal package marker required by `poetry-core>=2.0` so `docs/user/**/*.md` (29 files) bundles into `paccli/_bundled_docs/user/` in built wheels.
  - [NEW] [src/paccli/commands/docs_service.py](file:///c:/ieu/projects/pointAndClick/src/paccli/commands/docs_service.py) — Pure resolver (`resolve_docs_root`), listing (`list_doc_topics`), safe reader (`read_doc_topic`), and case-insensitive search (`search_doc_topics`).
- [x] **Component: `pac docs` Click CLI Subcommands (WP2)**
  - [NEW] [src/paccli/commands/docs.py](file:///c:/ieu/projects/pointAndClick/src/paccli/commands/docs.py) — Thin Click `docs` command group (`path`, `list`, `read`, `search`) translating `DocsLookupError` to `click.ClickException`.
  - [MODIFY] [src/paccli/main.py](file:///c:/ieu/projects/pointAndClick/src/paccli/main.py) — Registered `docs_group` on the root `pac` CLI.

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] [tests/functional/unit/paccli/commands/test_docs_service.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/paccli/commands/test_docs_service.py) — 16 unit tests verifying precedence, fail-fast `PAC_DOCS_DIR`, sorting/filtering, path-traversal blocking, and search limits.
  - [NEW] [tests/functional/unit/paccli/commands/test_docs.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/paccli/commands/test_docs.py) — 5 unit tests verifying `pac docs path|list|read|search` and error handling.
  - [MODIFY] [tests/functional/unit/paccli/test_main.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/paccli/test_main.py) — Verified `docs` appears in `pac --help` / `pac -h`.
- [x] **E2E Tests & Documentation (WP3)**
  - [MODIFY] [tests/functional/e2e/pacframework/test_e2e_fw_cli.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacframework/test_e2e_fw_cli.py) — Added `test_cli_docs_lookup_and_guardrails` covering `UC-FW-012` Scenario C and verified `docs` in root CLI `--help`.
  - [MODIFY] [docs/product/specs/fw/FW-CLI.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/fw/FW-CLI.md) — Promoted `F-FW-CLI-005` and `C-001`..`C-005` to `IMPLEMENTED` / `Tested: true`.
  - [MODIFY] [docs/user/framework/cli-reference.md](file:///c:/ieu/projects/pointAndClick/docs/user/framework/cli-reference.md) — Documented `pac docs` (`path`, `list`, `read`, `search`) and `PAC_DOCS_DIR` precedence.
  - [MODIFY] [docs/product/usecases/fw/UC-FW-012-developer-cli-workflows.md](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/fw/UC-FW-012-developer-cli-workflows.md) — Added Scenario C (`pac docs`).
  - [MODIFY] [docs/product/usecases/fw/e2e_coverage.yaml](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/fw/e2e_coverage.yaml) — Registered hash-verified `F-FW-CLI-005-C-001`..`C-005` under `UC-FW-012`.

### 3. Execution Log / Notes
- **WP1 Completed:** Verified `poetry build --format wheel` bundles all 29 `docs/user/**/*.md` files under `paccli/_bundled_docs/user/` (requires `docs/user/__init__.py` for `poetry-core>=2.0` package recognition). Used static `Path(__file__).resolve().parents[1]` resolution to comply with `CDE-PYT-015` (no `importlib` dynamic imports). `test_docs_service.py` (16/16) and `run_qa.py --preflight` passed 100%.
- **WP2 Completed:** Implemented `pac docs path|list|read|search` in `src/paccli/commands/docs.py`, registered `docs_group` in `src/paccli/main.py`, and verified all 57 CLI unit tests + `run_qa.py --preflight` pass 100%.
- **WP3 Completed (pointAndClick scope):** Promoted `F-FW-CLI-005` (`C-001`..`C-005`) to `IMPLEMENTED`/`Tested: true` in `FW-CLI.md`, updated `cli-reference.md`, `UC-FW-012`, `e2e_coverage.yaml` (0 uncovered items, 0 `DOC-SPC-002` drift), and added E2E test `test_cli_docs_lookup_and_guardrails` (3/3 passed + `--preflight` 100%). Sibling repo `pac-demo-project` `SKILL.md` migration intentionally deferred until user triggers it after parallel work there.
- **Independent Subagent Audit (`WP4`):** Read-only `research` subagent audited all 14 changed files against `SPEC-FW-CLI` (`F-FW-CLI-005-C-001`..`C-005`) and active guidelines -> Verdict: **PASS** (0 defects).

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit & E2E Tests:** `poetry run pytest tests/functional/unit/paccli/ tests/functional/e2e/pacframework/test_e2e_fw_cli.py` -> 60 passed (57 CLI unit + 3 CLI E2E).
- [x] **Static Code Analysis & Full QA Gate:** `poetry run python run_qa.py` -> 15/15 checks PASSED (97.58s).

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (97.58s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.32s)
  [PASS]  Ruff Lint Check (Framework) (0.30s)
  [PASS]  Pyright Type Check (Framework) (45.63s)
  [PASS]  ASE Static Compliance Check (47.53s)
  [PASS]  Pytest Functional (Framework) (59.98s)
  [PASS]  Pytest E2E (Scene Designer) (19.67s)
  [PASS]  Pytest E2E (Framework) (15.21s)
  [PASS]  Pytest Tools (55.36s)
  [PASS]  Pytest Repository Scripts (15.72s)
  [PASS]  Pytest Agent Skills (71.19s)
  [PASS]  Ruff Format Check (Demo Game) (0.33s)
  [PASS]  Ruff Lint Check (Demo Game) (0.32s)
  [PASS]  Pyright Type Check (Demo Game) (7.30s)
  [PASS]  Pytest Functional (Demo Game) (16.76s)
  [PASS]  Pytest Compliance (Demo Game) (11.94s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 4 user turns / 45 agent steps
- **Phases (Tools & Turns):** Prep: 23 tools (3 user turns) | Impl: 65 tools (1 user turns)
- **Orientation Overhead:** Impl Orient: 9 calls (before first code edit) | Prep Orient: 23 calls
- **Total Tool Invocations:** 88
- **Top Tools:** `read_file`: 26 (29.5%), `run_command`: 18 (20.5%), `edit_file`: 17 (19.3%), `update_focus`: 10 (11.4%), `update_steps`: 6 (6.8%)
- **Code Churn:** +1514 / -140 lines (Net: +1374, Total: 1654 across 14 files)
- **Read-to-Write Ratio:** 1.00 | **AST-to-View Ratio:** 0.08 | **Targeted Inspection Ratio:** 0.12

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file re-editing detected (3 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- **Poetry Wheel Data Remapping:** `poetry-core>=2.0` rejects `[tool.poetry] packages = [{ include = ..., from = ..., to = ... }]` on directories without Python files (`is not a package`). Placing a minimal `__init__.py` marker (e.g. `docs/user/__init__.py`) and immediately verifying with `poetry build --format wheel` confirms all nested Markdown files bundle cleanly without git duplication.
- **Static Bundled-Resource Resolution (`CDE-PYT-015`):** `from importlib import resources` is flagged by `CDE-PYT-015`; resolving wheel-bundled package data via static `Path(__file__).resolve().parents[1] / "_bundled_docs" / "user"` works identically in wheel and editable installs while staying 100% static.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-327-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

