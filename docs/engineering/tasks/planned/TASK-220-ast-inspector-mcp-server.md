---
id: TASK-220
title: AST Inspector MCP Server for Native Agent Code Exploration
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Implement a lightweight Stdio-based Model Context Protocol (MCP) server wrapping inspect_ast to provide first-class native AST exploration tools to AI coding agents, permanently eliminating repetitive exploratory view_file loops without risky hard-gates in the loop detector."
tags: [task, harness_optimization, mcp, inspect_ast, token_efficiency, developer_ergonomics]
---

# TASK-220: AST Inspector MCP Server for Native Agent Code Exploration

## metadata
- **Status:** PLANNED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:**
  - Active Guidelines:
    - [python_code_style_guideline.md](../../../engineering/guidelines/code/python_code_style_guideline.md)
  - Preceding Tasks:
    - [TASK-209: AST-Based Structural Codebase Inspection](../../archive/TASK-209-ast-based-structural-codebase-inspection.md)
    - [TASK-214: Support Embedded Hotspot Definitions on Scenery Drawings](../../archive/TASK-214-support-embedded-hotspots-on-scenery-drawings.md)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `107667fa-f154-400a-a2b7-e9cd92e6b7f8`
  - **Implementation Conversation ID:** None
  - **Retrospective Conversation ID:** None
  - **Execution Logs Archive:**
    - Preparation Logs: None
    - Implementation Logs: None
    - Retrospective Logs: None

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or execute `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py map [package]` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation:** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites strictly via AST tools (`ast_outline`, `ast_symbol`, `ast_find`, `ast_tests`, `ast_signature`, `ast_body`, `ast_impact`, `ast_subclasses`, `ast_callers`) or indices (`code_index.json`, `test_index.json`).
  3. **Targeted View Only:** Exploratory full-file reads (`read_file` / `view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited. File reading is reserved exclusively for pinpointing exact line ranges immediately before applying edits with `edit_file` / `replace_file_content`.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md`.
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Despite explicit 3-stage orientation funnel rules in `.agents/AGENTS.md` and the CLI tool `inspect_ast.py` created in TASK-209, agents persistently default to heavy file-read calls (`read_file`, often 40%+ of all tool actions, 9–11 reads per large file). This occurs because reading a file is a first-class, native tool with zero friction, while running `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py` via `run_command` carries high cognitive load, subprocess spin-up overhead, and PowerShell quoting friction.

Rather than installing brittle, risk-prone hard execution gates in the loop detector that could cause false-positive blockages or developer friction, this task solves the problem at the root: **by providing a first-class Model Context Protocol (MCP) server for AST inspection**.

The agent is equipped with native, schema-validated tools (e.g. `ast_find_symbol`, `ast_get_outline`, `ast_get_signature`, `ast_get_body`, `ast_get_callers`, `ast_get_subclasses`), making AST exploration significantly easier and faster than reading entire source files.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Stdio MCP Server Implementation:**
  - Implement a lightweight, robust Stdio-based MCP server (`src/pacframework/tools/mcp/ast_server.py` or `.agents/mcp/ast_server.py`) leveraging the existing engine logic from `inspect_ast.py`.
  - Communicates via JSON-RPC over stdin/stdout following the standard Model Context Protocol specification.
- [ ] **First-Class MCP Tool Definitions:**
  - `ast_find_symbol(name: str)`: Searches for symbol definitions across the project and returns file path, line range, and symbol kind.
  - `ast_get_outline(path: str)`: Returns high-level module outline (classes, functions, methods, LOC counts).
  - `ast_get_signature(path: str, symbol: str)`: Returns exact function/method signature and docstring.
  - `ast_get_body(path: str, symbol: str)`: Returns exact source code body of a symbol with line numbers.
  - `ast_get_callers(symbol: str)`: Finds all incoming call sites across the codebase.
  - `ast_get_subclasses(base_class: str)`: Lists all subclasses and interface implementers.
  - `ast_get_impact(path: str, symbol: str)`: Analyzes downstream dependents and callers for safe refactoring.
- [ ] **Structured Responses & Performance:**
  - Responses return clean, structured text/JSON with line numbers, eliminating terminal formatting noise and minimizing token consumption.
  - Sub-15ms response times (in-memory AST parsing, no subprocess instantiation per call).
- [ ] **Antigravity Integration & Configuration:**
  - Provide an `.agents/mcp/mcp_config.json` (or Antigravity plugin manifest) configuration guide so Antigravity seamlessly loads the server.
- [ ] **Loop Detector Preserved as Passive Advisory:**
  - Loop detector retains its existing non-blocking advisories (`[ADVISORY: BROAD_VIEW]`, `[ADVISORY: MULTI_VIEW]`), ensuring no false-positive execution blocks or developer workflow disruptions.
- [ ] **Comprehensive Test Verification:**
  - Unit tests covering JSON-RPC tool dispatch, parameter validation, and AST query outputs.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Component Layout:
1. **Server Core (`src/pacframework/tools/mcp/ast_server.py`):**
   - Thin JSON-RPC 2.0 stdio server (or using standard `mcp` SDK if approved, or self-contained minimal stdio protocol without heavy external dependencies).
   - Maps incoming `tools/list` and `tools/call` requests directly to AST extractor functions in `inspect_ast.py`.
2. **Tool Handlers:**
   - Parameter parsing with strict typing and clear error reporting on missing files or invalid symbol paths.
   - Formatted outputs tailored for LLM comprehension: includes line numbers, signatures, and concise docstrings.
3. **Workspace Configuration:**
   - Example snippet for Antigravity MCP settings:
     ```json
     {
       "mcpServers": {
         "codebase-ast": {
           "command": "poetry",
           "args": ["run", "python", "-m", "pacframework.tools.mcp.ast_server"],
           "env": {
             "PROJECT_ROOT": "."
           }
         }
       }
     }
     ```

#### Target Files & Work Packages:
- **WP1: Core MCP Protocol & Stdio Dispatcher**
  - Implement JSON-RPC 2.0 / MCP stdio server handler with tool registry.
- **WP2: AST Tool Exposing & inspect_ast Integration**
  - Expose outline, symbol, signature, body, callers, subclasses, and impact functions as MCP tools.
- **WP3: Unit Tests & Verification**
  - Unit tests under `tests/unit/pacframework/tools/mcp/test_ast_server.py`.
  - End-to-end tool call simulation tests.
- **WP4: AGENTS.md & Skill Guidance Alignment**
  - Update `.agents/AGENTS.md` and `.agents/skills/inspect-ast/SKILL.md` to document native MCP tool availability.
  - Quality gate: `poetry run python run_qa.py`.

#### Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011)
| Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
| :--- | :--- | :--- | :--- | :--- |
| `src/pacframework/tools/mcp/ast_server.py` | New Source | 0 | ~180 | New focused module (<400 ceiling) |
| `tests/unit/pacframework/tools/mcp/test_ast_server.py` | New Test | 0 | ~160 | New focused test module (<400 ceiling) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] Aligned with design specifications.

### 2. Implementation Checklist & Files Changed
- [ ] `src/pacframework/tools/mcp/ast_server.py`
- [ ] `tests/unit/pacframework/tools/mcp/test_ast_server.py`
- [ ] `.agents/AGENTS.md`
- [ ] `.agents/skills/inspect-ast/SKILL.md`

### 3. Execution Log / Notes
*(To be populated during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] `poetry run pytest tests/unit/pacframework/tools/mcp/test_ast_server.py`
- [ ] `poetry run python run_qa.py`

---
