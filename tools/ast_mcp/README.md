# AST Inspector MCP Server

A lightweight, zero-dependency Stdio-based **Model Context Protocol (MCP)** server providing first-class AST exploration tools to AI coding agents (such as Google Antigravity, Claude Desktop, Cursor, and Windsurf).

## Overview

Rather than having AI agents run heavy full-file reads (`read_file`, often 500+ lines per read) or execute subprocess-heavy CLI commands via shell, this MCP server exposes granular AST queries directly as native tools:

- `ast_find_symbol`: Locate definitions across the codebase via `code_index.json`.
- `ast_get_outline`: Extract high-level module structure (classes, functions, line counts).
- `ast_get_signature`: Extract exact parameter types, return annotations, and docstrings.
- `ast_get_body`: Extract exact symbol source code with line numbers.
- `ast_get_callers`: Find incoming call sites across the project.
- `ast_get_subclasses`: List subclasses and interface implementations.
- `ast_get_impact`: Refactoring impact analysis across call sites, attributes, and keyword arguments.
- `ast_find_tests`: Locate corresponding test cases and compliance markers via `test_index.json`.

## Quickstart

Run directly using Poetry:

```powershell
poetry run python -m tools.ast_mcp.server
```

Or via direct script path:

```powershell
poetry run python tools/ast_mcp/server.py
```

## Antigravity / Claude Desktop Configuration

Add the server to your MCP configuration file:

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

For comprehensive technical protocol contracts, JSON-RPC lifecycle specifications, error handling, and manual testing examples, see [DEV_README.md](file:///c:/ieu/projects/pointAndClick/tools/ast_mcp/DEV_README.md).

