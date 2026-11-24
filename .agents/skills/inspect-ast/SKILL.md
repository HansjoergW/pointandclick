---
name: inspect-ast
description: MANDATORY tool for inspecting Python symbol signatures, docstrings, exact function/method bodies, class inheritance hierarchies, and call sites without loading entire files into conversation context. You MUST trigger this skill before inspecting Python source files for classes, methods, or signatures to prevent token overflow. Prohibits full view_file reads on files >200 lines.
---

# Inspect AST Skill (Token-Efficient Code Inspection via AST)

This skill provides targeted, on-the-fly AST code inspection using either the **native AST Inspector MCP Server** (`tools/ast_mcp/`) or `scripts/inspect_ast.py`. It serves as the developer's and agent's "magnifying glass" for symbol details, preventing large token consumption from `view_file` on entire 200–400 line Python modules.

---

## 0. Native MCP Server (Primary — Always Prefer Over CLI)

AI coding agents MUST invoke the native `ast-inspector` MCP server directly via `call_mcp_tool(ServerName="ast-inspector", ToolName="<tool>", Arguments={...})` to eliminate Poetry/Python subprocess startup overhead:

| MCP Tool Name | Exact `Arguments` Schema | Description |
| :--- | :--- | :--- |
| `ast_get_map` | `{"package"?: str}` | Architectural layer groups and packages from `module_map.md`. |
| `ast_get_modules` | `{"package": str}` | List Python modules in a package with LOC, symbol count, and docstrings. |
| `ast_find_symbol` | `{"name": str, "overview"?: bool}` | Global symbol lookup & overview via `code_index.json`. |
| `ast_get_outline` | `{"path": str}` | High-level module outline: constants, classes, and functions with line ranges. |
| `ast_get_imports` | `{"path": str}` | All import statements and imported symbols from a module. |
| `ast_get_signature` | `{"path": str, "symbol": str}` | Exact function or method signature, parameters, annotations, and docstring. |
| `ast_get_body` | `{"path": str, "symbol": str}` | Exact source code body of a symbol with `[Lstart-Lend]` line numbers. |
| `ast_get_callers` | `{"symbol": str, "search_path"?: str}` | Find all incoming AST call sites of a symbol (default `search_path`: `"src"`). |
| `ast_get_subclasses` | `{"base_class": str, "search_path"?: str}` | Find all classes inheriting from `base_class` (default `search_path`: `"src"`). |
| `ast_get_impact` | `{"symbol": str, "search_path"?: str}` | Downstream dependents, callers, attribute usages, and kwargs for refactoring. |
| `ast_find_tests` | `{"target": str}` | Test suites, test cases, and compliance markers from `test_index.json`. |
| `ast_get_test_func` | `{"path": str, "func_name": str}` | Exact test function body from a test file without full-file reads. |

**Direct Invocation Examples (Zero Schema-Lookup Required):**
```json
// 1. Find symbol definition + overview
{"ServerName": "ast-inspector", "ToolName": "ast_find_symbol", "Arguments": {"name": "SceneManager"}}

// 2. Inspect module outline or method body
{"ServerName": "ast-inspector", "ToolName": "ast_get_outline", "Arguments": {"path": "src/pacframework/core/scene/scene_manager.py"}}
{"ServerName": "ast-inspector", "ToolName": "ast_get_body", "Arguments": {"path": "src/pacframework/core/scene/scene_manager.py", "symbol": "SceneManager.load_scene"}}

// 3. Find covering tests or inspect a single test function
{"ServerName": "ast-inspector", "ToolName": "ast_find_tests", "Arguments": {"target": "scene_manager"}}
{"ServerName": "ast-inspector", "ToolName": "ast_get_test_func", "Arguments": {"path": "tests/tools/test_ast_mcp_server.py", "func_name": "TestAstMcpServerLifecycle.test_ping_request"}}
```

To run the MCP server manually or configure it in Antigravity / Claude Desktop:
```powershell
poetry run python -m tools.ast_mcp.server
```
*(See [DEV_README.md](file:///c:/ieu/projects/pointAndClick/tools/ast_mcp/DEV_README.md) for detailed JSON-RPC contracts).*

---

## 1. Quick-Reference: 7-Level Granularity Decision Tree (CLI Fallback Only)

> [!NOTE]
> Use the CLI commands below **only as a fallback** when the native `ast-inspector` MCP server is unavailable. `scripts/loop_detector.py` emits a non-blocking `[ADVISORY: PREFER_AST_MCP]` hint whenever `inspect_ast.py` is invoked via shell.

When falling back to `inspect_ast.py`, select the matching granularity level:

| Level / Need | Command Recipe | Scope & Description |
| :--- | :--- | :--- |
| **1. Bird's Eye (Subsystems & Layers)** | `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py map [package]` | Subsystem groupings, packages, and architectural responsibilities (cached, <50ms). |
| **2. Package Modules & Metrics** | `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py modules <package>` | Live list of all modules in package with LOC, symbol count, and docstring summary. |
| **3. Global Symbol & Test Discovery** | `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py find <symbol>` | Fast global lookup of where a class, function, or symbol is defined in `code_index.json`. |
|  | `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py tests <target>` | Covering tests and test cases from `test_index.json`. |
| **4. Impact & Cross-References** | `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py impact <symbol_or_attr>` | Scans `src/` and `tests/` for instantiations, attribute accesses, kwargs, fixtures. |
|  | `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py callers <symbol>` | Direct function/method invocation sites. |
|  | `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py subclasses <base_class>` | Classes inheriting from base class. |
| **5. Module Outline & Imports** | `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py outline <file_or_module>` | Classes, functions, constants, and dependency summary for a single file. |
|  | `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py imports <file_or_module>` | Detailed list of all import statements and symbols in the file. |
| **6. Class & Symbol Interface** | `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py symbol <path|symbol> [symbol]` | Class methods list, signature, and docstrings. |
|  | `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py signature <file> <symbol>` | Exact parameters, keyword-only args, and type annotations. |
| **7. Implementation Details** | `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py body <file> <symbol>` | Source code body with `[L<start>-L<end>]` line numbers. |
|  | `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py test-func <file> <func>` | Exact test function body for focused test debugging. |

> [!IMPORTANT]
> **Forgiving Path Resolution:** Commands accept dotted notation (`pacdesigner.canvaspane`), workspace paths (`src/pacdesigner/canvaspane`), or simple subfolder/file names (`canvaspane`, `canvas_pane_widget.py`).

> [!IMPORTANT]
> **NEVER use `view_file` on `code_index.json` or `test_index.json`!** The JSON index files are thousands of lines long and will exhaust token limits or cause orientation loops. ALWAYS use `inspect_ast.py find <symbol>` and `inspect_ast.py tests <target>` instead.

---

## 2. CLI Inspection Commands

All commands run via `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py <subcommand>`.

### A. Extract Module Outline (Whole-Module Overview)
Extracts a token-efficient high-level overview of a module including docstring, top-level constants, classes (with base classes and line ranges), and functions:
```bash
poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py outline <file_or_module>
```
*Examples:*
```bash
# Relative file path
poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py outline src/pacdesigner/inspector/polygon_detail_widget.py

# Dotted module notation
poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py outline pacframework.exceptions
```

### B. Extract Symbol Signature & Docstring
Extracts function, method, or class definition headers (including all keyword-only parameters, type annotations, and return types) and docstrings without method bodies:
```bash
poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py signature <file_or_module> <symbol>
```
*Examples:*
```bash
# Top-level class
poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py signature src/pacframework/builder/environment_builder.py GameEnvironmentBuilder

# Specific class method
poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py signature src/pacframework/builder/environment_builder.py GameEnvironmentBuilder.build
```

### C. Extract Symbol Overview (Signature + Docstring + Class Methods)
Extracts definition headers, docstring, line numbers, and for classes, lists all methods with line ranges.
Supports forgiving single-argument auto-resolution via `code_index.json`:
```bash
# With explicit path:
poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py symbol <file_or_module> <symbol>

# Auto-resolving path via code_index.json:
poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py symbol <symbol_name>
```
*Examples:*
```bash
poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py symbol GameEnvironmentBuilder
poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py symbol PolygonDetailWidget
```

### D. Global Symbol Lookup via `code_index.json`
Searches `docs/product/architecture/code_index.json` across the entire project for `<symbol_name>`, displaying module path(s), architecture layer, docstring summary, and AST details.

> [!CAUTION]
> Do NOT read `docs/product/architecture/code_index.json` with `view_file`! Use this CLI command:
```bash
poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py find <symbol_name> [--no-inspect]
```
*Example:*
```bash
poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py find GameEnvironmentBuilder
```

### E. Find Covering Tests via `test_index.json`
Queries `docs/product/architecture/test_index.json` to find all test suites and test cases covering a module, test file, or symbol:
```bash
poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py tests <target_name>
```
*Examples:*
```bash
# By module or stem
poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py tests environment_builder

# By symbol name
poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py tests build_context
```

### F. Extract Symbol Source Body
Extracts the exact source lines of a symbol with line range metadata `[L<start>-L<end>]`:
```bash
poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py body <file_or_module> <symbol>
```
*Example:*
```bash
poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py body src/pacframework/builder/environment_builder.py GameEnvironmentBuilder.build
```

### G. Find Class Subclasses
Scans Python files under `--path` (default: `src`) to find all classes inheriting from `<base_class>`:
```bash
poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py subclasses <base_class> [--path PATH]
```
*Example:*
```bash
poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py subclasses PriorityUIModal --path src/pacframework
```

### H. Find Callers / Call Sites
Scans Python files under `--path` (default: `src`) for AST `Call` sites:
```bash
poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py callers <symbol_name> [--path PATH]
```
*Example:*
```bash
poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py callers set_target --path src/pacframework
```

### I. Extract Test Function Body (`test-func`)
Directly extracts a test function body from a test file to avoid repeatedly viewing entire test files during debugging:
```bash
poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py test-func <test_file_path> <test_func_name>
```
*Example:*
```bash
poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py test-func tests/functional/unit/pacframework/cli/commands/test_editor.py test_cli_editor_help
```

---

## 3. Best Practices & Token Economy

1. **Find First:** If unsure where a class or function lives, run `inspect_ast.py find <symbol>` instead of reading files or grepping.
2. **Tests First:** When changing a module or method, run `inspect_ast.py tests <module_or_symbol>` to immediately find covering test files.
3. **Symbol / Signature Overview:** When checking parameters, types, or methods, run `symbol` or `signature` before reading bodies.
4. **Targeted Body Slice:** If you need to understand or edit a method, run `body` to get the exact lines without reading unrelated code.
5. **Use Line Anchors for Edits:** The `body` command outputs `[L<start>-L<end>]`, which provides exact start and end line ranges for `replace_file_content`.
