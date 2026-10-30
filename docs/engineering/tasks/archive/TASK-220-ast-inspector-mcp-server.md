---
id: TASK-220
title: AST Inspector MCP Server for Native Agent Code Exploration
type: task
status: COMPLETED
task_type: HARNESS_OPTIMIZATION
description: "Implement a lightweight Stdio-based Model Context Protocol (MCP) server wrapping inspect_ast to provide first-class native AST exploration tools to AI coding agents, permanently eliminating repetitive exploratory view_file loops without risky hard-gates in the loop detector."
tags: [task, harness_optimization, mcp, inspect_ast, token_efficiency, developer_ergonomics]
---

# TASK-220: AST Inspector MCP Server for Native Agent Code Exploration

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:**
  - Active Guidelines:
    - [python_code_style_guideline.md](../../../engineering/guidelines/code/python_code_style_guideline.md)
  - Preceding Tasks:
    - [TASK-209: AST-Based Structural Codebase Inspection](../../archive/TASK-209-ast-based-structural-codebase-inspection.md)
    - [TASK-214: Support Embedded Hotspot Definitions on Scenery Drawings](../../archive/TASK-214-support-embedded-hotspots-on-scenery-drawings.md)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `6051e7fe-ada3-492c-9f3b-c8f70e7d71f0`
  - **Implementation Conversation ID:** `6051e7fe-ada3-492c-9f3b-c8f70e7d71f0`
  - **Retrospective Conversation ID:** None
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-220-preparation-logs.zip](./TASK-220-preparation-logs.zip)
    - Implementation Logs: [TASK-220-logs.zip](./TASK-220-logs.zip)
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
  - Implement a lightweight, robust, zero-dependency Stdio-based MCP server (`tools/ast_mcp/server.py` and `tools/ast_mcp/tools.py`) cleanly separated from runtime production code (`src/`), leveraging standard library JSON-RPC 2.0 and the existing AST inspection engine logic from `.agents/skills/inspect-ast/scripts/inspect_ast.py`.
  - Communicates via JSON-RPC 2.0 over stdin/stdout following the standard Model Context Protocol specification with newline-delimited framing (`\n`).
  - Implements complete lifecycle handshake:
    - `initialize`: responds with server capabilities (`tools: {}`), protocol version (`2024-11-05`), and serverInfo (`name: "ast-inspector-mcp"`, `version: "1.0.0"`).
    - `notifications/initialized`: handled cleanly without emitting unsolicited responses.
    - `ping`: returns empty result `{}`.
- [ ] **Stdout Purity & Logging Discipline:**
  - Strict stdout purity: only valid JSON-RPC frames are ever written to `sys.stdout`.
  - All debug logs, operational diagnostics, or unexpected exceptions are redirected exclusively to `sys.stderr` or `build/ast_mcp.log`.
- [ ] **First-Class MCP Tool Definitions (`tools/list`):**
  - Tool list returns full valid `inputSchema` specifications (JSON Schema `type: "object"`, typed properties, and `required` arrays) for each of:
    - `ast_find_symbol(name: str)`: Searches for symbol definitions across the project and returns file path, line range, and symbol kind.
    - `ast_get_outline(path: str)`: Returns high-level module outline (classes, functions, methods, LOC counts).
    - `ast_get_signature(path: str, symbol: str)`: Returns exact function/method signature and docstring.
    - `ast_get_body(path: str, symbol: str)`: Returns exact source code body of a symbol with line numbers.
    - `ast_get_callers(symbol: str)`: Finds all incoming call sites across the codebase.
    - `ast_get_subclasses(base_class: str)`: Lists all subclasses and interface implementers.
    - `ast_get_impact(path: str, symbol: str)`: Analyzes downstream dependents and callers for safe refactoring.
- [ ] **Standard MCP Tool Execution Format (`tools/call`):**
  - Responses strictly follow the MCP tool result format:
    ```json
    {
      "content": [{"type": "text", "text": "..."}],
      "isError": false
    }
    ```
  - Domain / parsing errors (e.g. file not found, symbol not found, invalid syntax) set `isError: true` inside the result rather than crashing the protocol, allowing the agent model to read and react to the error message.
- [ ] **Developer Documentation (`tools/ast_mcp/DEV_README.md`):**
  - Comprehensive technical guide documenting protocol specifications, message flow examples (initialize, tools/list, tools/call), testing instructions, and Antigravity / Claude Desktop configuration.
- [ ] **Antigravity Integration & Configuration:**
  - Provide an `.agents/mcp/mcp_config.json` (or Antigravity MCP settings snippet) configuration guide and `tools/ast_mcp/README.md` so Antigravity seamlessly loads the server.
- [ ] **Loop Detector Preserved as Passive Advisory:**
  - Loop detector retains its existing non-blocking advisories (`[ADVISORY: BROAD_VIEW]`, `[ADVISORY: MULTI_VIEW]`), ensuring no false-positive execution blocks or developer workflow disruptions.
- [ ] **Comprehensive Test Verification:**
  - Unit tests covering JSON-RPC lifecycle, tool dispatch, parameter validation, and AST query outputs under `tests/tools/test_ast_mcp_server.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Component Layout:
1. **Directory Location (`tools/ast_mcp/`):**
   - Strictly decoupled from production code (`src/`):
     - `tools/ast_mcp/__init__.py`
     - `tools/ast_mcp/server.py`: Standard library JSON-RPC 2.0 stdio server dispatcher handling `initialize`, `notifications/initialized`, `ping`, `tools/list`, and `tools/call`.
     - `tools/ast_mcp/tools.py`: Tool definitions, JSON schemas, and handlers delegating to `.agents/skills/inspect-ast/scripts/lib/`.
     - `tools/ast_mcp/README.md`: Quickstart and Antigravity MCP config instructions.
     - `tools/ast_mcp/DEV_README.md`: In-depth protocol specification, JSON-RPC schema contracts, stdout purity rules, and debugging guide.
2. **Protocol Handling (Zero Dependencies):**
   - Implemented via Python standard library (`sys.stdin`, `sys.stdout`, `sys.stderr`, `json`).
   - Standard newline-delimited JSON-RPC 2.0 over stdio (`\n`).
   - Robust error handling sending standard JSON-RPC error frames (`-32700 Parse error`, `-32600 Invalid Request`, `-32601 Method not found`, `-32602 Invalid params`, `-32603 Internal error`).
3. **Workspace Configuration:**
   - Antigravity MCP server definition:
     ```json
     {
       "mcpServers": {
         "codebase-ast": {
           "command": "poetry",
           "args": ["run", "python", "-m", "tools.ast_mcp.server"],
           "env": {
             "PROJECT_ROOT": "."
           }
         }
       }
     }
     ```

#### Target Files & Work Packages:
- **WP1: Core MCP Protocol & Stdio Dispatcher**
  - Implement JSON-RPC 2.0 stdio server handler with tool registry, stdout purity, and lifecycle handshake in `tools/ast_mcp/server.py`.
- **WP2: AST Tool Exposing & Engine Integration**
  - Implement schema definitions and handlers in `tools/ast_mcp/tools.py` wrapping AST capabilities.
- **WP3: Unit Tests & Verification**
  - Unit tests under `tests/tools/test_ast_mcp_server.py`.
  - Validate JSON-RPC lifecycle, tools/list schema validity, and tools/call result formatting.
- **WP4: Documentation & Guidance Alignment**
  - Add `tools/ast_mcp/README.md` and `tools/ast_mcp/DEV_README.md`.
  - Update `.agents/AGENTS.md` and `.agents/skills/inspect-ast/SKILL.md` to document native MCP tool availability.
  - Quality gate: `poetry run python run_qa.py`.

#### Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011)
| Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
| :--- | :--- | :--- | :--- | :--- |
| `tools/ast_mcp/server.py` | New Source | 0 | ~150 | New focused module (<400 ceiling) |
| `tools/ast_mcp/tools.py` | New Source | 0 | ~180 | New focused module (<400 ceiling) |
| `tests/tools/test_ast_mcp_server.py` | New Test | 0 | ~180 | New focused test module (<400 ceiling) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] Aligned with design specifications (Zero-dependency JSON-RPC stdio server under 	ools/ast_mcp/ with detailed DEV_README.md).

### 2. Implementation Checklist & Files Changed
- [x] 	ools/ast_mcp/__init__.py
- [x] 	ools/ast_mcp/server.py
- [x] 	ools/ast_mcp/tools.py
- [x] 	ools/ast_mcp/README.md
- [x] 	ools/ast_mcp/DEV_README.md ([DEV_README.md](file:///c:/ieu/projects/pointAndClick/tools/ast_mcp/DEV_README.md))
- [x] 	ests/tools/test_ast_mcp_server.py
- [x] .agents/AGENTS.md
- [x] .agents/skills/inspect-ast/SKILL.md

### 3. Execution Log / Notes
- **WP1 & WP2:** Implemented zero-dependency JSON-RPC 2.0 stdio MCP server in 	ools/ast_mcp/server.py and tool definitions in 	ools/ast_mcp/tools.py, directly exposing all 8 AST inspection functions (st_find_symbol, st_get_outline, st_get_signature, st_get_body, st_get_callers, st_get_subclasses, st_get_impact, st_find_tests).
- **Protocol & Stdout Purity:** Strictly isolated diagnostic logging to sys.stderr, preserving 100% JSON-RPC stream integrity on sys.stdout. Supported lifecycle handshakes (initialize, 
otifications/initialized, ping) and compliant error codes (-32600, -32601, -32602, -32700).
- **WP3:** Created unit test suite in 	ests/tools/test_ast_mcp_server.py (15 tests passing, verifying lifecycle, schema integrity, and AST tool execution).
- **WP4:** Created README.md and detailed developer protocol specification DEV_README.md. Updated .agents/AGENTS.md and .agents/skills/inspect-ast/SKILL.md documenting native MCP tool availability.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] poetry run pytest tests/tools/test_ast_mcp_server.py (15/15 passed)
- [x] poetry run python run_qa.py (Full verification suite passed, 141.11s)
