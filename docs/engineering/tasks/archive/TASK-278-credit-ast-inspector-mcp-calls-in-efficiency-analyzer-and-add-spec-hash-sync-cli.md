---
id: TASK-278
title: Credit ast-inspector MCP Calls in Efficiency Analyzer and Add Spec Hash Sync CLI
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-278: Credit ast-inspector MCP Calls in Efficiency Analyzer and Add Spec Hash Sync CLI."
tags: [task, harness_optimization]
---

# TASK-278: Credit ast-inspector MCP Calls in Efficiency Analyzer and Add Spec Hash Sync CLI

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Retrospective Origin: [TASK-277](../archive/TASK-277-support-audio-emitter-component-on-drawables-in-scene-designer.md)
  - Lessons Learned: [docs/engineering/lessons_learned.md](../../lessons_learned.md) (`LL-IMP-024`)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (`GDL-SPEC`, `CDE-PYT-018`, `CDE-TST-011`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `ebfa9916-a07b-45e7-b27d-bb75a385cdab`
  - **Implementation Conversation ID:** `ebfa9916-a07b-45e7-b27d-bb75a385cdab`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-278-thoughts.md](../../../scratch/TASK-278-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-278-preparation-logs.zip](./TASK-278-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-278-logs.zip](./TASK-278-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-278-retro-logs.zip](./TASK-278-retro-logs.zip) (Optional)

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
Address two harness friction points surfaced during the `TASK-277` retrospective:
1. `tools/task_efficiency/` currently emits false-positive *"without consulting architectural indexes"* recommendations when agents follow the MCP-first policy (`TASK-271`) and use `ast-inspector` MCP tools (`ast_find_symbol`, `ast_find_tests`) instead of raw index file reads.
2. Spec-First reviews currently require ad-hoc `python -c` commands to compute and write deterministic 5-character SHA-256 spec hashes into `docs/product/specs/**/*.md` whenever features/constraints are added or refined. Adding a deterministic `--sync-hashes` CLI option to `tools.ase_compliance.governance.spec.drift` eliminates this friction and enforces LF endings (`LL-IMP-024`).

### 2. Functional & Technical Acceptance Criteria
- [x] `tools/task_efficiency/` credits `ast-inspector` MCP calls (`ast_find_symbol`, `ast_find_tests`, and optionally `ast_get_map`/`ast_get_modules`) as architectural index consultations so compliant MCP-first sessions no longer trigger false-positive index warnings.
- [x] `poetry run python -m tools.ase_compliance.governance.spec.drift --sync-hashes [path]` deterministically computes and updates 5-character spec hashes in-place for declared features (`- **Hash:** \`...\``) and constraint table rows (`| \`...\` |`) using LF line endings (`newline="\n"`), and reports updated items.
- [x] Unit tests under `tests/tools/` cover both the updated efficiency heuristic and `--sync-hashes` in-place rewriting (including idempotency and LF preservation).

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Target Friction / Governance Scope
- **Source / Trigger:** `TASK-277` retrospective friction findings (false-positive index warnings under MCP-first `TASK-271` policy, and ad-hoc `python -c` spec hash computation); `LL-IMP-024` (LF line endings on Windows).
- **Affected Skills / Scripts / Rules:**
  - `tools/task_efficiency/parsers/transcript.py`
  - `tools/task_efficiency/parsers/recommendations.py` (new extracted module)
  - `tools/ase_compliance/governance/spec/drift.py`
  - `tests/tools/task_efficiency/test_heuristics.py`
  - `tests/tools/ase_compliance/test_drift.py`

- **Data Model Changes:**
  - Add frozen dataclass `HashSyncRecord(item_id: str, kind: str, spec_path: str, old_hash: str, new_hash: str)` in `tools/ase_compliance/governance/spec/drift.py`.
  - No schema or field changes to `TaskEfficiencyReport`.
- **Interface & API Changes:**
  - **`tools/task_efficiency/parsers/recommendations.py` (NEW):**
    - `INDEX_CONSULTING_MCP_TOOLS: frozenset[str] = frozenset({"ast_find_symbol", "ast_find_tests", "ast_get_map", "ast_get_modules"})`
    - `generate_recommendations(*, tool_counter: Counter[str], edit_tools: set[str], view_tools: set[str], top_files: list[FileInspectionStat], failed_commands: int, orientation_calls: int, code_index_inspections: int = 0, test_index_inspections: int = 0, module_map_inspections: int = 0, mcp_tool_calls: dict[str, int] | None = None, read_to_write_ratio: float = 0.0, re_edited_files_count: int = 0, failed_edits_count: int = 0) -> list[str]`
    - Computes `index_consultations = code_index_inspections + test_index_inspections + module_map_inspections + sum(mcp_tool_calls.get(name, 0) for name in INDEX_CONSULTING_MCP_TOOLS)` and uses `index_consultations == 0` for both the `orientation_calls > 12` and `total_views >= 8` index warnings.
    - Preserves direct-read warnings when `code_index_inspections > 0` or `test_index_inspections > 0`.
  - **`tools/task_efficiency/parsers/transcript.py` (MODIFY):**
    - Replace inline `_generate_recommendations` body by calling `generate_recommendations(...)` with `mcp_tool_calls=dict(mcp_counter)` and `module_map_inspections=module_map_inspections`.
  - **`tools/ase_compliance/governance/spec/drift.py` (MODIFY):**
    - `sync_specification_hashes(*, target_path: Path = SPECS_DIR, repo_root: Path = REPO_ROOT) -> list[HashSyncRecord]`
    - Supports both a single `.md` file and a directory (recursively scanning `**/*.md`, skipping `.gitkeep`).
    - Updates feature `- **Hash:** \`...\`` lines and constraint table 5th-column hash cells (`| \`...\` |`), matching both existing hex hashes and draft placeholders (e.g., `TBD`, `00000`, `pending`, empty backticks), replacing them with `compute_spec_hash(text=...)`.
    - Writes modified files strictly with `encoding="utf-8", newline="\n"` (`LL-IMP-024`); untouched files are not rewritten (idempotent).
    - CLI flag: `--sync-hashes [path]` (`nargs="?"`, `const=str(SPECS_DIR)`, `default=None`) on `python -m tools.ase_compliance.governance.spec.drift`. Reports updated items (`old -> new`) and total count (and supports `--json`). Existing default drift audit behavior when `--sync-hashes` is omitted remains unchanged.
- **Design Decisions & Patterns:**
  - Extract `_generate_recommendations` (~103 LOC) out of `transcript.py` (939 LOC) into `recommendations.py` to improve cohesion and reduce `transcript.py` size under `CDE-PYT-018`.
  - Reuse `_extract_feature_description` and `compute_spec_hash` inside `drift.py` as single source of truth so `--sync-hashes` and `scan_specification_items` remain 100% consistent.
  - All new public functions and dataclasses enforce keyword-only arguments (`*`).
- **Declarative Overrides & Behavior Suppression:** Not applicable (tooling/CLI only; no runtime engine behavior suppression).
- **Target Files & Work Packages:**
  - [x] **WP1: Efficiency Analyzer MCP Index Credit & Recommendation Extraction**
    - Source: `tools/task_efficiency/parsers/recommendations.py` (NEW), `tools/task_efficiency/parsers/transcript.py` (MODIFY)
    - Tests: `tests/tools/task_efficiency/test_heuristics.py` (MODIFY)
    - Gate: `poetry run pytest tests/tools/task_efficiency/` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: Spec Hash Sync CLI (`--sync-hashes`)**
    - Source: `tools/ase_compliance/governance/spec/drift.py` (MODIFY)
    - Tests: `tests/tools/ase_compliance/test_drift.py` (MODIFY)
    - Gate: `poetry run pytest tests/tools/ase_compliance/test_drift.py` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [ ] **WP3: Compliance & Full Quality Gate**
    - Verification: `poetry run python run_qa.py` + independent read-only subagent audit -> final atomic commit
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `tools/task_efficiency/parsers/transcript.py` | Source | 939 | -95 | Split (`_generate_recommendations` extracted to `recommendations.py`) |
  | `tools/task_efficiency/parsers/recommendations.py` | Source | 0 | +120 | Keep (new cohesive module, green zone) |
  | `tools/ase_compliance/governance/spec/drift.py` | Source | 259 | +95 | Keep (~354 LOC, green zone) |
  | `tests/tools/task_efficiency/test_heuristics.py` | Test | 98 | +65 | Keep (~163 LOC, green zone) |
  | `tests/tools/ase_compliance/test_drift.py` | Test | 116 | +85 | Keep (~201 LOC, green zone) |
- **ADR Reference:** None (scoped harness tooling optimization; no architectural layer or dependency changes).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](../../guidelines/).
*(Minor adjustment from independent audit: typed `edit_tools`/`view_tools` in `recommendations.py` as `AbstractSet[str]` instead of `set[str]` to match `frozenset[str]` on `TranscriptAnalyzer` cleanly under Pyright.)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Efficiency Analyzer (`tools/task_efficiency/`)**
  - [NEW] [recommendations.py](file:///c:/ieu/projects/pointAndClick/tools/task_efficiency/parsers/recommendations.py)
  - [MODIFY] [transcript.py](file:///c:/ieu/projects/pointAndClick/tools/task_efficiency/parsers/transcript.py)
- [x] **Component: Spec Drift & Hash Sync (`tools/ase_compliance/governance/spec/`)**
  - [MODIFY] [drift.py](file:///c:/ieu/projects/pointAndClick/tools/ase_compliance/governance/spec/drift.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_heuristics.py](file:///c:/ieu/projects/pointAndClick/tests/tools/task_efficiency/test_heuristics.py)
  - [MODIFY] [test_drift.py](file:///c:/ieu/projects/pointAndClick/tests/tools/ase_compliance/test_drift.py)

### 3. Execution Log / Notes
- **WP1:** Extracted `generate_recommendations()` into `tools/task_efficiency/parsers/recommendations.py` (reducing `transcript.py` by 99 LOC) and credited `ast_find_symbol`, `ast_find_tests`, `ast_get_map`, `ast_get_modules`, and `module_map_inspections` as architectural index consultations.
- **WP2:** Added `HashSyncRecord`, `sync_specification_hashes()`, and `--sync-hashes [path]` CLI option to `tools/ase_compliance/governance/spec/drift.py` with idempotent LF-only writes (`newline="\n"`).
- **WP3 Independent Read-Only Audit (`research` subagent):** Initially flagged 2 blocking defects (`HashSyncRecord` missing `kw_only=True`; `edit_tools`/`view_tools` typed as `set[str]` instead of `AbstractSet[str]` against `frozenset[str]`) plus Ruff complexity/loop-mutation advisories on `tools/`. All blocking defects and advisories were resolved (`kw_only=True`, `AbstractSet[str]`, helper extraction in `recommendations.py` and `drift.py`, Google-style docstrings) and re-verified with `ruff check`, `pyright`, `pytest`, and full `run_qa.py`.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/tools/task_efficiency/test_heuristics.py tests/tools/ase_compliance/test_drift.py -v` -> 9 passed (0.33s)
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py` -> All 14 checks passed (60.42s)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Modified skill, rule, or governance script verified via test or dry-run
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================
  SUMMARY (60.42s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.27s)
  [PASS]  Ruff Lint Check (Framework) (0.28s)
  [PASS]  Pyright Type Check (Framework) (31.63s)
  [PASS]  ASE Static Compliance Check (25.03s)
  [PASS]  Pytest Functional (Framework) (53.87s)
  [PASS]  Pytest E2E (Scene Designer) (4.50s)
  [PASS]  Pytest Tools (26.95s)
  [PASS]  Pytest Repository Scripts (14.23s)
  [PASS]  Pytest Agent Skills (39.85s)
  [PASS]  Ruff Format Check (Demo Game) (0.21s)
  [PASS]  Ruff Lint Check (Demo Game) (0.23s)
  [PASS]  Pyright Type Check (Demo Game) (6.05s)
  [PASS]  Pytest Functional (Demo Game) (15.16s)
  [PASS]  Pytest Compliance (Demo Game) (9.71s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 7 user turns / 43 agent steps
- **Phases (Tools & Turns):** Prep: 45 tools (5 user turns) | Impl: 63 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 16 calls (before first code edit) | Prep Orient: 45 calls
- **Total Tool Invocations:** 108
- **Top Tools:** `read_file`: 30 (27.8%), `edit_file`: 28 (25.9%), `run_command`: 19 (17.6%), `update_focus`: 13 (12.0%), `call_mcp_tool`: 11 (10.2%)
- **Code Churn:** +532 / -312 lines (Net: +220, Total: 844 across 7 files)
- **Read-to-Write Ratio:** 1.60 | **AST-to-View Ratio:** 0.37 | **Targeted Inspection Ratio:** 0.40

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (16 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.

### 4. Actionable Lessons Learned for Repository
- Independent read-only subagent audit (`HRN-TSK-001`) proved high value on `tools/` changes: it caught `kw_only=True` omission on `HashSyncRecord` and `set[str]` vs `frozenset[str]` typing mismatch (`AbstractSet[str]`) before archiving, even where `tools/` is outside `pyproject.toml`'s default `src` scope.
- Audited `docs/engineering/lessons_learned.md` for `TASK-278` (no new friction pattern required).


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-278-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

