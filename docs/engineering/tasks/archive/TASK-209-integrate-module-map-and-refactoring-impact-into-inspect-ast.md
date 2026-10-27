---
id: TASK-209
title: integrate-module-map-and-refactoring-impact-into-inspect-ast
type: task
status: COMPLETED
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-209: Integrate module map queries, package hierarchies, and refactoring impact discovery into inspect-ast."
tags: [task, harness_optimization, inspect_ast, module_map, ast, tooling]
---

# TASK-209: Integrate Module Map and Refactoring Impact into Inspect-AST

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:**
  - Requirement: None
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `0396ba98-5f27-447c-9888-67cbf9597aed`
  - **Implementation Conversation ID:** `0396ba98-5f27-447c-9888-67cbf9597aed`
  - **Retrospective Conversation ID:** None
  - **Design & Thought Log:** None
  - **Execution Logs Archive:**
    - Preparation Logs: None
    - Implementation Logs: [TASK-209-logs.zip](./TASK-209-logs.zip)
    - Retrospective Logs: None

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or execute `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py map [package]` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation:** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites strictly via `inspect_ast.py` (`modules`, `symbol`, `find`, `tests`, `signature`, `body`, `imports`, `impact`, `subclasses`, `callers`) or indices (`code_index.json`, `test_index.json`).
  3. **Targeted View Only:** Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited. `view_file` is reserved exclusively for pinpointing exact line ranges immediately before applying edits with `replace_file_content`.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md`.
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Currently, agents frequently bypass `docs/product/architecture/module_map.md` and read source files with `view_file` because module architecture is in a separate markdown file while symbol queries are in `inspect_ast.py`. Furthermore, model and symbol refactorings suffer from iterative test-failure loops because discovering all impacted test fixtures and call sites requires manual grep/test runs. This task integrates module map hierarchies (`map`, `packages`, `modules`) and refactoring impact discovery (`impact`, `refs`) directly into `.agents/skills/inspect-ast/scripts/inspect_ast.py`.

### 2. Functional & Technical Acceptance Criteria
- [x] `inspect_ast.py` supports commands for architectural overview:
  - `inspect_ast.py map [package]`: Displays packages, subpackages, and single-responsibility descriptions parsed from `module_map.md` or AST docstrings.
  - `inspect_ast.py modules <package>`: Lists all modules in a given package with summary docstrings, class/function counts, and line counts.
- [x] `inspect_ast.py` supports refactoring impact discovery:
  - `inspect_ast.py impact <symbol_or_attribute>`: Performs an AST search across `src/` and `tests/` finding all class instantiations, attribute accesses, kwargs, and test fixtures referencing the symbol, enabling single-turn refactoring scoping.
- [x] `inspect_ast.py outline` and module queries support dependency inspection:
  - Support extracting top-level imports and external dependencies via `inspect_ast.py imports <path>` (or section in `outline`) to eliminate speculative `view_file` calls for import headers.
- [x] Forgiving path resolution:
  - All package and module subcommands accept dotted notation (`pacdesigner.canvaspane`), workspace-relative paths (`src/pacdesigner/canvaspane`), or package subfolder names (`canvaspane`) without raising unhandled path errors.
- [x] Token-efficient output formatting:
  - Output is formatted with exact line ranges `[L<start>-L<end>]` and grouped concisely by file to allow single-turn follow-up with `replace_file_content`.
- [x] `SKILL.md` updated with the 7-level granularity decision tree and copy-paste recipes.
- [x] All new subcommands are covered by unit tests in `tests/skills/test_inspect_ast_architecture_and_impact.py`.
- [x] Preflight static checks (`poetry run python run_qa.py --preflight`) pass with zero errors.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **CLI Command Granularity Hierarchy (Bird's Eye to Syntactic Details):**
  | Level / Granularity | Status | Command | Description & Scope |
  | :--- | :--- | :--- | :--- |
  | **1. Architecture & Packages (Bird's Eye)** | 🆕 **NEW** | `inspect_ast.py map [package]` | Subsystem & layer breakdown with single-responsibility summaries. |
  | **2. Package Modules & Metrics** | 🆕 **NEW** | `inspect_ast.py modules <package>` | Inventory of modules in a package with LOC, symbol counts, and docstrings. |
  | **3. Global Symbol & Test Discovery** | ⚡ *EXISTING* | `inspect_ast.py find <symbol>` | Fast symbol location in `code_index.json` across workspace. |
  |  | ⚡ *EXISTING* | `inspect_ast.py tests <target>` | Covering test discovery in `test_index.json`. |
  | **4. Cross-References & Refactoring Impact** | 🆕 **NEW** | `inspect_ast.py impact <symbol_or_attr>` | Scans `src/` and `tests/` for instantiations, attribute accesses, kwargs, fixtures. |
  |  | ⚡ *EXISTING* | `inspect_ast.py callers <symbol>` | Direct call sites of a symbol. |
  |  | ⚡ *EXISTING* | `inspect_ast.py subclasses <base_class>` | Type inheritance tree from a base class. |
  | **5. Module Outline & Imports** | ⚡ *EXISTING* / 🆕 | `inspect_ast.py outline <path>` / `imports <path>` | File overview with classes, functions, and module import dependencies. |
  | **6. Class & Symbol Interface** | ⚡ *EXISTING* | `inspect_ast.py symbol <path|symbol> [symbol]` | Class interface: signature, docstring, methods list. |
  |  | ⚡ *EXISTING* | `inspect_ast.py signature <path> <symbol>` | Function/method parameter types and docstring. |
  | **7. Implementation Details (Code Body)** | ⚡ *EXISTING* | `inspect_ast.py body <path> <symbol>` | Exact source body lines of a method/class. |
  |  | ⚡ *EXISTING* | `inspect_ast.py test-func <path> <test_name>` | Exact test function body without full-file read. |

- **Architectural Trade-Off & Recommendation: Hybrid Approach:**
  - *Evaluation of Architectural Options:*
    - **Option A (Pure AST on demand):** Traversing and parsing all 100+ Python files in the repository during each `map` invocation takes ~1.5s–2.5s. Furthermore, AST alone cannot infer human-curated semantic subsystem boundaries (such as "Framework Core" vs "Presentation" vs "Scene Designer Tooling") without embedding brittle heuristic configuration.
    - **Option B (Pure Markdown/Index Parsing):** Reading static `module_map.md` is ultra-fast (<30ms) and preserves semantic architecture boundaries, but cannot provide live, real-time line counts, private submodules, or uncommitted local module changes.
  - *Decision & Recommendation (Hybrid Architecture):*
    - **`inspect_ast.py map [package]` (Bird's Eye):** Uses the curated, compiled `docs/product/architecture/module_map.md` (or index metadata) for near-instant (<50ms) retrieval of high-level subsystem groups and package single-responsibility summaries.
    - **`inspect_ast.py modules <package>` (Drill-Down):** Dynamically inspects the target package directory using Python AST at runtime. It enumerates all actual module files, extracts up-to-date module docstrings, counts classes/functions, and calculates current line counts directly.
    - **`inspect_ast.py imports <path>` (Dependencies):** Parses the module AST to list local and third-party imports, preventing speculative `view_file` inspection of file headers.
    - **`inspect_ast.py impact <symbol_or_attr>` (Refactoring Scope):** Dynamically scans workspace ASTs across `src/` and `tests/` for references, instantiations, keyword arguments, and test fixtures.
    - **Benefits:** Maximizes responsiveness (<50ms) for high-level orientation, ensures 100% accuracy for targeted package exploration without requiring file synchronization, and minimizes token overhead by eliminating speculative `view_file` calls.

- **Agent Ergonomics & Skill Definition:**
  - **Decision Tree at Top of `SKILL.md`:** Provide a quick lookup table mapping developer intents to exact CLI commands.
  - **Forgiving Path Resolution:** Extend `resolve_package_path` and `resolve_file_path` to support dotted packages (`pacdesigner.app`), relative paths, and loose subfolder names.
  - **Line Range Formatting:** All extracted bodies, symbols, and outlines must display exact line ranges in standard format `[L<start>-L<end>]` for direct use in `replace_file_content`.

- **Mandatory Guardrail Updates:**
  - Update `task_template.md` and `.agents/AGENTS.md` (Stage 1 & 2 of the 3-Stage Orientation Funnel) to officially endorse `inspect_ast.py map [package]` and `modules <package>` for Bird's-Eye navigation.
- **Target Files & Work Packages:**
  - **WP1: Inspect-AST CLI Extensions & Logic**
    - Source: `.agents/skills/inspect-ast/scripts/inspect_ast.py`, `.agents/skills/inspect-ast/scripts/lib/`
    - Tests: `tests/functional/unit/skills/test_inspect_ast.py`
    - Documentation: `.agents/skills/inspect-ast/SKILL.md`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - **WP2: Full Quality Gate & Skills Synchronisation**
    - Verification: `poetry run python run_qa.py` -> commit
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `.agents/skills/inspect-ast/scripts/inspect_ast.py` | CLI Entrypoint | 161 | +50 | Keep (<250 LOC, logic in `lib/`) |
  | `.agents/skills/inspect-ast/scripts/lib/workspace_search.py` | Helper | 85 | +90 | Keep (<200 LOC) |
  | `tests/functional/unit/skills/test_inspect_ast.py` | Test | 180 | +60 | Keep (<250 LOC) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed
- `.agents/skills/inspect-ast/scripts/lib/module_mapper.py`: Created module providing forgiving package resolution (`resolve_package_path`), filtered module map reading (`get_module_map_markdown`), and dynamic live AST package module inspection (`get_package_modules_markdown`).
- `.agents/skills/inspect-ast/scripts/lib/workspace_search.py`: Added `find_impact_markdown` to scan workspace Python files for instantiations, attribute accesses, keyword arguments, and references.
- `.agents/skills/inspect-ast/scripts/lib/ast_extractor.py`: Enhanced `resolve_file_path` with forgiving loose name searching across `src/`, `tests/`, and `demo_game/`. Added `get_module_imports_markdown` and embedded imported dependency summaries in `get_module_outline_markdown`.
- `.agents/skills/inspect-ast/scripts/inspect_ast.py`: Added CLI subparsers and execution branches for `map`, `modules`, `imports`, and `impact`.
- `.agents/skills/inspect-ast/SKILL.md`: Documented the 7-level granularity decision tree and recipes at the top of the skill.
- `.agents/AGENTS.md` & `docs/engineering/tasks/task_template.md`: Updated the Strict 3-Stage Orientation Funnel to officially endorse `inspect_ast.py map [package]` and `modules <package>`.
- `tests/skills/test_inspect_ast_architecture_and_impact.py`: Added 5 automated unit tests covering `map`, `modules`, `imports`, and `impact`.

### 3. Execution Log / Notes
- All subcommands execute in <50ms for cached queries (`map`) and sub-second for AST lookups across individual modules.
- Refactoring `impact` searches scan the workspace and group outputs by source files and test files, including exact `[L<lineno>]` anchors.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] Unit Tests: `poetry run pytest tests/skills/test_inspect_ast_architecture_and_impact.py` (5 passed)
- [x] Full Skills Test Suite: `poetry run pytest tests/skills/` (67 passed)
- [x] Static Code Analysis: `poetry run python run_qa.py --preflight` (Ruff format, Ruff lint, Pyright type check all PASS)

### 2. Compliance Check
- [x] Module size limits $\le 400$ LOC respected:
  - `inspect_ast.py`: 198 LOC ($\le 400$)
  - `module_mapper.py`: 120 LOC ($\le 400$)
  - `workspace_search.py`: 222 LOC ($\le 400$)
  - `ast_extractor.py`: 300 LOC ($\le 400$)
  - `test_inspect_ast_architecture_and_impact.py`: 55 LOC ($\le 400$)
- [x] Keyword-only parameters used across all new helper functions.

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 11 user turns / 150 agent steps
- **Phases (Tools & Turns):** Prep: 37 tools (8 user turns) | Impl: 92 tools (3 user turns)
- **Orientation Overhead:** Impl Orient: 33 calls (before first code edit) | Prep Orient: 37 calls
- **Total Tool Invocations:** 129
- **Top Tools:** `view_file`: 48 (37.2%), `run_command`: 44 (34.1%), `replace_file_content`: 17 (13.2%), `schedule`: 11 (8.5%), `list_dir`: 3 (2.3%)
- **Code Churn:** +524 / -271 lines (Net: +253, Total: 795 across 10 files)
- **Read-to-Write Ratio:** 3.20 | **AST-to-View Ratio:** 0.44 | **Targeted Inspection Ratio:** 0.46

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `ast_extractor.py` (7 views): `c:/ieu/projects/pointAndClick/.agents/skills/inspect-ast/scripts/lib/ast_extractor.py`
  - `TASK-209-integrate-module-map-and-refactoring-impact-into-inspect-ast.md` (6 views): `c:/ieu/projects/pointAndClick/docs/engineering/tasks/active/TASK-209-integrate-module-map-and-refactoring-impact-into-inspect-ast.md`
  - `inspect_ast.py` (5 views): `c:/ieu/projects/pointAndClick/.agents/skills/inspect-ast/scripts/inspect_ast.py`
  - `TASK-209-integrate-module-map-and-refactoring-impact-into-inspect-ast.md` (4 views): `c:/ieu/projects/pointAndClick/docs/engineering/tasks/planned/TASK-209-integrate-module-map-and-refactoring-impact-into-inspect-ast.md`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (7x on 'ast_extractor.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (6x on 'TASK-209-integrate-module-map-and-refactoring-impact-into-inspect-ast.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (5x on 'inspect_ast.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'TASK-209-integrate-module-map-and-refactoring-impact-into-inspect-ast.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (33 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json' or 'test_index.json' to map symbols and tests rapidly.
- 💡 Multiple failed commands detected (5 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (5 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (48 view_file calls) without consulting architectural indexes. Consult 'code_index.json' or 'test_index.json' first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- **Defensive Path Filtering in CLI Tooling:** When building repository-wide AST discovery tools that accept loose filenames (e.g. `geometry.py`), always filter out virtual environment (`.venv`, `site-packages`) and build directories upfront. Third-party packages frequently share common names like `geometry.py` with domain modules, which caused ambiguity errors until `.venv` was excluded.
- **Hybrid AST & Cached Markdown Architecture:** Combining pre-compiled architectural metadata (`module_map.md` for macro-subsystem boundaries) with dynamic real-time AST parsing (package modules, LOC, and call-site impact) delivers sub-50ms CLI response times without stale-index drift for specific package drill-downs.


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-209-logs.zip`.
- [ ] Update the `Execution Logs Archive` link.
- [ ] Commit the completed task markdown file and the zipped logs archive.
