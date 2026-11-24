# Developer & Protocol Specification: AST Inspector MCP Server

This document outlines the technical architecture, JSON-RPC 2.0 message contracts, lifecycle handshakes, and developer guidelines for `tools/ast_mcp/`.

---

## 1. Architecture & Design Principles

1. **Zero External Dependencies:**
   - Implemented entirely with Python standard library (`sys.stdin`, `sys.stdout`, `sys.stderr`, `json`, `pathlib`).
   - Does not require third-party MCP SDKs or async runtimes, guaranteeing instant sub-10ms startup times.
2. **Strict Decoupling from Production Engine:**
   - Isolated inside `tools/ast_mcp/` without introducing dev harness tooling into `src/pacframework/` or `src/pacdesigner/`.
3. **Engine Reuse:**
   - Directly wraps the proven AST analysis engines in `.agents/skills/inspect-ast/scripts/lib/` (`ast_extractor.py`, `workspace_search.py`, `index_query.py`).
4. **Absolute Stdout Purity (MCP Rule #1):**
   - The Stdio transport relies on strict line-delimited JSON messages on `sys.stdout`.
   - **Never** write debug information, operational banners, or warnings to `sys.stdout`.
   - All logging, diagnostic prints, and stack traces must strictly go to `sys.stderr` or log files.

---

## 2. JSON-RPC 2.0 & MCP Protocol Contracts

### 2.1 Lifecycle: Initialize Handshake

When an MCP client (such as Antigravity) connects, it transmits an `initialize` JSON-RPC request:

#### Request:
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "initialize",
  "params": {
    "protocolVersion": "2024-11-05",
    "capabilities": {},
    "clientInfo": {
      "name": "antigravity",
      "version": "1.0.0"
    }
  }
}
```

#### Response:
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "protocolVersion": "2024-11-05",
    "capabilities": {
      "tools": {}
    },
    "serverInfo": {
      "name": "ast-inspector-mcp",
      "version": "1.0.0"
    }
  }
}
```

Following the response, the client emits a notification:
```json
{"jsonrpc": "2.0", "method": "notifications/initialized"}
```
*(The server logs this to `sys.stderr` and produces no response on `sys.stdout`).*

---

### 2.2 Lifecycle: Ping

```json
{"jsonrpc": "2.0", "id": 42, "method": "ping"}
```

#### Response:
```json
{"jsonrpc": "2.0", "id": 42, "result": {}}
```

---

### 2.3 Tool Discovery: `tools/list`

#### Request:
```json
{"jsonrpc": "2.0", "id": 2, "method": "tools/list"}
```

#### Response:
Returns an array of tool descriptors with JSON Schema `inputSchema` specifications:
- `ast_find_symbol`: Symbol lookup via `code_index.json`.
- `ast_get_outline`: High-level module structure.
- `ast_get_signature`: Precise function/method signature & docstring.
- `ast_get_body`: Exact symbol source body with line numbers.
- `ast_get_callers`: AST call sites across workspace.
- `ast_get_subclasses`: Inheritance discovery.
- `ast_get_impact`: Refactoring downstream dependencies.
- `ast_find_tests`: Test mapping via `test_index.json`.
- `ast_get_map`: Architectural subsystem overview via `module_map.md`.
- `ast_get_modules`: Package module inventory with LOC and docstrings.
- `ast_get_imports`: Module import dependency extraction.
- `ast_get_test_func`: Direct test function source body extraction.

---

### 2.4 Tool Execution: `tools/call`

#### Request:
```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "method": "tools/call",
  "params": {
    "name": "ast_get_signature",
    "arguments": {
      "path": "src/pacframework/core/scene/scene_manager.py",
      "symbol": "SceneManager.load_scene"
    }
  }
}
```

#### Success Response:
```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "### Symbol: `SceneManager.load_scene`\n..."
      }
    ],
    "isError": false
  }
}
```

#### Controlled Domain/Parsing Error:
If a file or symbol cannot be resolved, the server returns an error response with `isError: true` inside the result content rather than crashing the protocol:
```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "Error: Could not resolve file for 'invalid_path.py'."
      }
    ],
    "isError": true
  }
}
```

---

## 3. Protocol Error Codes

Standard JSON-RPC 2.0 error responses are emitted for structural or dispatch errors:

| Code | Message | Condition |
| :--- | :--- | :--- |
| `-32700` | Parse error | Received invalid JSON string on stdin. |
| `-32600` | Invalid Request | Payload is not a JSON object or missing `jsonrpc: "2.0"`. |
| `-32601` | Method not found | Method requested is not supported. |
| `-32602` | Invalid params | Missing or invalid parameters in `tools/call`. |
| `-32603` | Internal error | Unhandled runtime exception in dispatcher. |

---

## 4. Manual Testing via Terminal

To verify the server manually via PowerShell, pipe JSON-RPC requests directly into `stdin`:

```powershell
echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' | poetry run python -m tools.ast_mcp.server
```

Test calling a tool:

```powershell
echo '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"ast_find_symbol","arguments":{"name":"SceneManager"}}}' | poetry run python -m tools.ast_mcp.server
```

