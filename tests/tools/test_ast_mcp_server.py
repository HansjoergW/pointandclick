"""Unit tests for AST Inspector MCP Server."""

from __future__ import annotations

from typing import Any

from tools.ast_mcp.server import (
    PROTOCOL_VERSION,
    SERVER_NAME,
    SERVER_VERSION,
    handle_request,
)
from tools.ast_mcp.tools import execute_ast_tool


class TestAstMcpServerLifecycle:
    """Test suite for MCP protocol lifecycle, handshake, and error handling."""

    def test_initialize_response(self) -> None:
        request: dict[str, Any] = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "test-client", "version": "1.0"},
            },
        }
        response = handle_request(request=request)
        assert response is not None
        assert response["jsonrpc"] == "2.0"
        assert response["id"] == 1
        result = response["result"]
        assert result["protocolVersion"] == PROTOCOL_VERSION
        assert result["serverInfo"]["name"] == SERVER_NAME
        assert result["serverInfo"]["version"] == SERVER_VERSION
        assert "tools" in result["capabilities"]

    def test_notifications_initialized_returns_none(self) -> None:
        request: dict[str, Any] = {
            "jsonrpc": "2.0",
            "method": "notifications/initialized",
        }
        response = handle_request(request=request)
        assert response is None

    def test_ping_request(self) -> None:
        request: dict[str, Any] = {
            "jsonrpc": "2.0",
            "id": 42,
            "method": "ping",
        }
        response = handle_request(request=request)
        assert response is not None
        assert response["id"] == 42
        assert response["result"] == {}

    def test_unknown_method_error(self) -> None:
        request: dict[str, Any] = {
            "jsonrpc": "2.0",
            "id": 99,
            "method": "unknown/method",
        }
        response = handle_request(request=request)
        assert response is not None
        assert response["id"] == 99
        assert "error" in response
        assert response["error"]["code"] == -32601

    def test_tools_list_schema_validity(self) -> None:
        request: dict[str, Any] = {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/list",
        }
        response = handle_request(request=request)
        assert response is not None
        tools = response["result"]["tools"]
        assert len(tools) >= 12

        tool_names = [t["name"] for t in tools]
        expected_tools = [
            "ast_find_symbol",
            "ast_get_outline",
            "ast_get_signature",
            "ast_get_body",
            "ast_get_callers",
            "ast_get_subclasses",
            "ast_get_impact",
            "ast_find_tests",
            "ast_get_map",
            "ast_get_modules",
            "ast_get_imports",
            "ast_get_test_func",
        ]
        for exp in expected_tools:
            assert exp in tool_names

        # Verify schema integrity
        for t in tools:
            assert "name" in t
            assert "description" in t
            assert "inputSchema" in t
            schema = t["inputSchema"]
            assert schema.get("type") == "object"
            assert "properties" in schema
            assert isinstance(schema.get("required"), list)


class TestAstMcpToolsExecution:
    """Test suite for individual AST tool invocations."""

    def test_tools_call_invalid_params(self) -> None:
        request: dict[str, Any] = {
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call",
            "params": {"name": 123},
        }
        response = handle_request(request=request)
        assert response is not None
        assert response["id"] == 5
        assert "error" in response
        assert response["error"]["code"] == -32602

    def test_tool_find_symbol(self) -> None:
        text, is_err = execute_ast_tool(name="ast_find_symbol", arguments={"name": "SceneManager"})
        assert not is_err
        assert "SceneManager" in text

    def test_tool_find_symbol_missing_arg(self) -> None:
        text, is_err = execute_ast_tool(name="ast_find_symbol", arguments={})
        assert is_err
        assert "Missing required argument" in text

    def test_tool_get_outline(self) -> None:
        text, is_err = execute_ast_tool(
            name="ast_get_outline",
            arguments={"path": "src/pacframework/core/scene/scene_manager.py"},
        )
        assert not is_err
        assert "Module Outline" in text
        assert "SceneManager" in text

    def test_tool_get_outline_invalid_file(self) -> None:
        text, is_err = execute_ast_tool(
            name="ast_get_outline",
            arguments={"path": "non_existent_file_xyz.py"},
        )
        assert is_err
        assert "Could not resolve file" in text

    def test_tool_get_signature(self) -> None:
        text, is_err = execute_ast_tool(
            name="ast_get_signature",
            arguments={
                "path": "src/pacframework/core/scene/scene_manager.py",
                "symbol": "SceneManager.load_scene",
            },
        )
        assert not is_err
        assert "def load_scene" in text

    def test_tool_get_body(self) -> None:
        text, is_err = execute_ast_tool(
            name="ast_get_body",
            arguments={
                "path": "src/pacframework/core/scene/scene_manager.py",
                "symbol": "SceneManager.__init__",
            },
        )
        assert not is_err
        assert "def __init__" in text

    def test_tool_get_subclasses(self) -> None:
        text, is_err = execute_ast_tool(
            name="ast_get_subclasses",
            arguments={"base_class": "EngineError", "search_path": "src"},
        )
        assert not is_err
        assert "Subclasses" in text

    def test_tool_find_tests(self) -> None:
        text, is_err = execute_ast_tool(
            name="ast_find_tests",
            arguments={"target": "scene_manager"},
        )
        assert not is_err
        assert "Test" in text

    def test_tool_get_impact(self) -> None:
        text, is_err = execute_ast_tool(
            name="ast_get_impact",
            arguments={"symbol": "SceneManager", "search_path": "src/pacframework/core/scene"},
        )
        assert not is_err
        assert "SceneManager" in text

    def test_tool_get_impact_missing_arg(self) -> None:
        text, is_err = execute_ast_tool(name="ast_get_impact", arguments={})
        assert is_err
        assert "Missing required argument" in text

    def test_tool_get_map(self) -> None:
        text, is_err = execute_ast_tool(name="ast_get_map", arguments={})
        assert not is_err
        assert "pacframework" in text

    def test_tool_get_map_filtered(self) -> None:
        text, is_err = execute_ast_tool(name="ast_get_map", arguments={"package": "canvaspane"})
        assert not is_err
        assert "canvaspane" in text

    def test_tool_get_modules(self) -> None:
        text, is_err = execute_ast_tool(
            name="ast_get_modules",
            arguments={"package": "src/pacframework/core/scene"},
        )
        assert not is_err
        assert "scene_manager" in text

    def test_tool_get_modules_missing_arg(self) -> None:
        text, is_err = execute_ast_tool(name="ast_get_modules", arguments={})
        assert is_err
        assert "Missing required argument" in text

    def test_tool_get_imports(self) -> None:
        text, is_err = execute_ast_tool(
            name="ast_get_imports",
            arguments={"path": "tools/ast_mcp/server.py"},
        )
        assert not is_err
        assert "json" in text

    def test_tool_get_imports_invalid_file(self) -> None:
        text, is_err = execute_ast_tool(
            name="ast_get_imports",
            arguments={"path": "non_existent_module_xyz.py"},
        )
        assert is_err
        assert "Could not resolve file" in text

    def test_tool_get_test_func(self) -> None:
        text, is_err = execute_ast_tool(
            name="ast_get_test_func",
            arguments={
                "path": "tests/tools/test_ast_mcp_server.py",
                "func_name": "TestAstMcpServerLifecycle.test_ping_request",
            },
        )
        assert not is_err
        assert "def test_ping_request" in text

    def test_tool_get_test_func_resolves_unqualified_class_method(self) -> None:
        text, is_err = execute_ast_tool(
            name="ast_get_test_func",
            arguments={
                "path": "tests/tools/test_ast_mcp_server.py",
                "func_name": "test_ping_request",
            },
        )
        assert not is_err
        assert "TestAstMcpServerLifecycle.test_ping_request" in text
        assert "def test_ping_request" in text

    def test_tool_get_test_func_missing_arg(self) -> None:
        text, is_err = execute_ast_tool(
            name="ast_get_test_func",
            arguments={"path": "tests/tools/test_ast_mcp_server.py"},
        )
        assert is_err
        assert "Missing required arguments" in text

    def test_tools_call_via_server_request(self) -> None:
        request: dict[str, Any] = {
            "jsonrpc": "2.0",
            "id": 10,
            "method": "tools/call",
            "params": {
                "name": "ast_find_symbol",
                "arguments": {"name": "SceneManager"},
            },
        }
        response = handle_request(request=request)
        assert response is not None
        assert response["id"] == 10
        assert "result" in response
        result = response["result"]
        assert not result["isError"]
        assert len(result["content"]) == 1
        assert result["content"][0]["type"] == "text"
        assert "SceneManager" in result["content"][0]["text"]
