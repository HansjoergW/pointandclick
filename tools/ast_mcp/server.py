"""Stdio-based JSON-RPC 2.0 Model Context Protocol (MCP) server for AST inspection."""

from __future__ import annotations

import json
import sys
from typing import Any

from tools.ast_mcp.tools import TOOL_DEFINITIONS, execute_ast_tool

PROTOCOL_VERSION = "2024-11-05"
SERVER_NAME = "ast-inspector-mcp"
SERVER_VERSION = "1.0.0"


def _log_debug(*, message: str) -> None:
    """Log debug message to stderr to preserve stdout purity."""
    sys.stderr.write(f"[{SERVER_NAME}] {message}\n")
    sys.stderr.flush()


def _format_error(*, code: int, message: str, data: Any = None) -> dict[str, Any]:
    """Format a standard JSON-RPC 2.0 error object."""
    err: dict[str, Any] = {"code": code, "message": message}
    if data is not None:
        err["data"] = data
    return err


def handle_request(*, request: dict[str, Any]) -> dict[str, Any] | None:
    """Handle a single parsed JSON-RPC request or notification."""
    req_id = request.get("id")
    method = request.get("method")
    params = request.get("params") or {}

    # Notifications do not return responses unless they are malformed or ping
    is_notification = "id" not in request

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {
                    "tools": {},
                },
                "serverInfo": {
                    "name": SERVER_NAME,
                    "version": SERVER_VERSION,
                },
            },
        }

    if method == "notifications/initialized":
        _log_debug(message="Client initialized.")
        return None

    if method == "ping":
        if is_notification:
            return None
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {},
        }

    if method == "tools/list":
        if is_notification:
            return None
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "tools": TOOL_DEFINITIONS,
            },
        }

    if method == "tools/call":
        if is_notification:
            return None
        tool_name = params.get("name")
        arguments = params.get("arguments") or {}

        if not isinstance(tool_name, str):
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": _format_error(code=-32602, message="Invalid params: 'name' must be a string"),
            }

        text_result, is_error = execute_ast_tool(name=tool_name, arguments=arguments)
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "content": [
                    {
                        "type": "text",
                        "text": text_result,
                    }
                ],
                "isError": is_error,
            },
        }

    # Unknown method
    if is_notification:
        return None

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": _format_error(code=-32601, message=f"Method '{method}' not found"),
    }


def serve_stdio() -> None:
    """Run JSON-RPC stdio main loop reading newline-delimited JSON messages."""
    _log_debug(message="Starting AST Inspector MCP Server over stdio...")

    while True:
        try:
            line = sys.stdin.readline()
            if not line:
                break

            line_str = line.strip()
            if not line_str:
                continue

            try:
                request = json.loads(line_str)
            except Exception as parse_exc:
                response = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": _format_error(code=-32700, message=f"Parse error: {parse_exc}"),
                }
                sys.stdout.write(json.dumps(response) + "\n")
                sys.stdout.flush()
                continue

            if not isinstance(request, dict) or request.get("jsonrpc") != "2.0":
                response = {
                    "jsonrpc": "2.0",
                    "id": request.get("id") if isinstance(request, dict) else None,
                    "error": _format_error(code=-32600, message="Invalid Request: 'jsonrpc' must be '2.0'"),
                }
                sys.stdout.write(json.dumps(response) + "\n")
                sys.stdout.flush()
                continue

            resp = handle_request(request=request)
            if resp is not None:
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()

        except Exception as loop_exc:
            _log_debug(message=f"Unhandled error in server loop: {loop_exc}")


def main() -> int:
    """Entry point for the MCP server."""
    serve_stdio()
    return 0


if __name__ == "__main__":
    sys.exit(main())
