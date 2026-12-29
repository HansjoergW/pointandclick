"""AST Inspector MCP tools implementation."""

from __future__ import annotations

import ast
import sys
from pathlib import Path
from typing import Any

# Ensure .agents/skills/inspect-ast/scripts is on sys.path to leverage tested AST engines
_REPO_ROOT = Path(__file__).resolve().parent.parent.parent
_SCRIPTS_DIR = _REPO_ROOT / ".agents" / "skills" / "inspect-ast" / "scripts"
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from lib.ast_extractor import (  # ruff: ignore[module-import-not-at-top-of-file] # type: ignore
    get_body_markdown,
    get_module_imports_markdown,
    get_module_outline_markdown,
    get_signature_markdown,
    resolve_file_path,
)
from lib.index_query import (  # ruff: ignore[module-import-not-at-top-of-file] # type: ignore
    find_symbol_in_code_index_markdown,
    find_tests_in_test_index_markdown,
)
from lib.module_mapper import (  # ruff: ignore[module-import-not-at-top-of-file] # type: ignore
    get_module_map_markdown,
    get_package_modules_markdown,
    resolve_package_path,
)
from lib.workspace_search import (  # ruff: ignore[module-import-not-at-top-of-file] # type: ignore
    find_callers_markdown,
    find_impact_markdown,
    find_subclasses_markdown,
)

TOOL_DEFINITIONS: list[dict[str, Any]] = [
    {
        "name": "ast_find_symbol",
        "description": (
            "Searches for symbol definitions across the project using the codebase index. "
            "Returns file path, symbol kind, and definition overview."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "Symbol name to look up across the project (e.g. 'SceneManager', 'load_scene')",
                },
                "overview": {
                    "type": "boolean",
                    "description": "If true, also displays the symbol signature and overview. Defaults to true.",
                },
            },
            "required": ["name"],
        },
    },
    {
        "name": "ast_get_outline",
        "description": (
            "Extracts high-level module outline: summary, dependencies, constants, classes, "
            "and top-level functions with line ranges."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": (
                        "Relative file path or dotted module name "
                        "(e.g. 'src/pacframework/core/engine/game_config.py' or 'game_config')"
                    ),
                }
            },
            "required": ["path"],
        },
    },
    {
        "name": "ast_get_signature",
        "description": "Extracts exact function or method signature, parameter types, return types, and docstring.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Relative file path or module name",
                },
                "symbol": {
                    "type": "string",
                    "description": "Class or function name (e.g. 'GameConfig' or 'SceneManager.load_scene')",
                },
            },
            "required": ["path", "symbol"],
        },
    },
    {
        "name": "ast_get_body",
        "description": "Extracts the exact source code body of a symbol with line numbers.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Relative file path or module name",
                },
                "symbol": {
                    "type": "string",
                    "description": "Class, function, or method name",
                },
            },
            "required": ["path", "symbol"],
        },
    },
    {
        "name": "ast_get_callers",
        "description": "Finds all AST call sites of a symbol across the workspace (under src/ or specified path).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "symbol": {
                    "type": "string",
                    "description": "Function or class name to search callers for",
                },
                "search_path": {
                    "type": "string",
                    "description": "Subdirectory to search (defaults to 'src')",
                },
            },
            "required": ["symbol"],
        },
    },
    {
        "name": "ast_get_subclasses",
        "description": "Finds all classes across the workspace that inherit from a specific base class.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "base_class": {
                    "type": "string",
                    "description": "Base class or interface name",
                },
                "search_path": {
                    "type": "string",
                    "description": "Subdirectory to search (defaults to 'src')",
                },
            },
            "required": ["base_class"],
        },
    },
    {
        "name": "ast_get_impact",
        "description": (
            "Analyzes downstream dependents, callers, attribute usages, and keyword arguments for safe refactoring."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "symbol": {
                    "type": "string",
                    "description": "Symbol, attribute, or kwarg name to scan for refactoring impact",
                },
                "search_path": {
                    "type": "string",
                    "description": "Optional subdirectory to restrict search (defaults to src/, tests/, demo_game/)",
                },
            },
            "required": ["symbol"],
        },
    },
    {
        "name": "ast_find_tests",
        "description": (
            "Finds test suites, cases, and compliance rules covering a given module or symbol using test_index.json."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "target": {
                    "type": "string",
                    "description": "Module path, test file name, or symbol name to find tests for",
                }
            },
            "required": ["target"],
        },
    },
    {
        "name": "ast_get_map",
        "description": (
            "Displays architectural layer groups and packages from docs/product/architecture/module_map.md."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "package": {
                    "type": "string",
                    "description": "Optional package name filter (e.g. 'pacframework', 'canvaspane')",
                }
            },
            "required": [],
        },
    },
    {
        "name": "ast_get_modules",
        "description": (
            "Lists all Python modules in a package with LOC metrics, symbol counts, and docstring summaries."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "package": {
                    "type": "string",
                    "description": (
                        "Package path or dotted name (e.g. 'pacframework.core.scene' or 'src/pacdesigner/app')"
                    ),
                }
            },
            "required": ["package"],
        },
    },
    {
        "name": "ast_get_imports",
        "description": "Extracts all import statements and imported symbols from a Python module.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Path to Python file or dotted module name",
                }
            },
            "required": ["path"],
        },
    },
    {
        "name": "ast_get_test_func",
        "description": (
            "Extracts the exact source body and line range of a test function from a test file "
            "without loading the entire test file."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Path to test file (e.g. 'tests/tools/test_ast_mcp_server.py')",
                },
                "func_name": {
                    "type": "string",
                    "description": "Name of the test function or TestClass.test_method",
                },
            },
            "required": ["path", "func_name"],
        },
    },
]


def _tool_find_symbol(*, arguments: dict[str, Any]) -> tuple[str, bool]:
    symbol_name = str(arguments.get("name", "")).strip()
    if not symbol_name:
        return "Error: Missing required argument 'name'.", True
    overview = bool(arguments.get("overview", True))
    result = find_symbol_in_code_index_markdown(symbol_name=symbol_name, inspect_direct=overview)
    return result, result.startswith("Error:")


def _tool_get_outline(*, arguments: dict[str, Any]) -> tuple[str, bool]:
    path_arg = str(arguments.get("path", "")).strip()
    if not path_arg:
        return "Error: Missing required argument 'path'.", True
    try:
        resolved = resolve_file_path(raw_path=path_arg)
    except Exception as err:
        return f"Error: Could not resolve file for '{path_arg}': {err}", True
    if not resolved.exists():
        return f"Error: Could not resolve file for '{path_arg}'.", True
    result = get_module_outline_markdown(file_path=resolved)
    return result, result.startswith("Error:")


def _tool_get_signature(*, arguments: dict[str, Any]) -> tuple[str, bool]:
    path_arg = str(arguments.get("path", "")).strip()
    symbol_arg = str(arguments.get("symbol", "")).strip()
    if not path_arg or not symbol_arg:
        return "Error: Missing required arguments 'path' and 'symbol'.", True
    try:
        resolved = resolve_file_path(raw_path=path_arg)
    except Exception as err:
        return f"Error: Could not resolve file for '{path_arg}': {err}", True
    if not resolved.exists():
        return f"Error: Could not resolve file for '{path_arg}'.", True
    result = get_signature_markdown(file_path=resolved, symbol_name=symbol_arg)
    return result, result.startswith("Error:")


def _tool_get_body(*, arguments: dict[str, Any]) -> tuple[str, bool]:
    path_arg = str(arguments.get("path", "")).strip()
    symbol_arg = str(arguments.get("symbol", "")).strip()
    if not path_arg or not symbol_arg:
        return "Error: Missing required arguments 'path' and 'symbol'.", True
    try:
        resolved = resolve_file_path(raw_path=path_arg)
    except Exception as err:
        return f"Error: Could not resolve file for '{path_arg}': {err}", True
    if not resolved.exists():
        return f"Error: Could not resolve file for '{path_arg}'.", True
    result = get_body_markdown(file_path=resolved, symbol_name=symbol_arg)
    return result, result.startswith("Error:")


def _tool_get_callers(*, arguments: dict[str, Any]) -> tuple[str, bool]:
    symbol_arg = str(arguments.get("symbol", "")).strip()
    search_path_arg = str(arguments.get("search_path", "src")).strip() or "src"
    if not symbol_arg:
        return "Error: Missing required argument 'symbol'.", True
    search_dir = _REPO_ROOT / search_path_arg
    result = find_callers_markdown(symbol_name=symbol_arg, search_path=search_dir)
    return result, result.startswith("Error:")


def _tool_get_subclasses(*, arguments: dict[str, Any]) -> tuple[str, bool]:
    base_class_arg = str(arguments.get("base_class", "")).strip()
    search_path_arg = str(arguments.get("search_path", "src")).strip() or "src"
    if not base_class_arg:
        return "Error: Missing required argument 'base_class'.", True
    search_dir = _REPO_ROOT / search_path_arg
    result = find_subclasses_markdown(base_class=base_class_arg, search_path=search_dir)
    return result, result.startswith("Error:")


def _tool_get_impact(*, arguments: dict[str, Any]) -> tuple[str, bool]:
    symbol_arg = str(arguments.get("symbol", "")).strip()
    search_path_arg = str(arguments.get("search_path", "")).strip()
    if not symbol_arg:
        return "Error: Missing required argument 'symbol'.", True
    search_paths = [_REPO_ROOT / search_path_arg] if search_path_arg else None
    result = find_impact_markdown(symbol_name=symbol_arg, search_paths=search_paths)
    return result, result.startswith("Error:")


def _tool_find_tests(*, arguments: dict[str, Any]) -> tuple[str, bool]:
    target_arg = str(arguments.get("target", "")).strip()
    if not target_arg:
        return "Error: Missing required argument 'target'.", True
    result = find_tests_in_test_index_markdown(target=target_arg)
    return result, result.startswith("Error:")


def _tool_get_map(*, arguments: dict[str, Any]) -> tuple[str, bool]:
    raw_package = arguments.get("package")
    package_arg = str(raw_package).strip() or None if raw_package is not None else None
    result = get_module_map_markdown(package=package_arg)
    return result, result.startswith("Error:")


def _tool_get_modules(*, arguments: dict[str, Any]) -> tuple[str, bool]:
    package_arg = str(arguments.get("package", "")).strip()
    if not package_arg:
        return "Error: Missing required argument 'package'.", True
    try:
        pkg_path = resolve_package_path(raw_path=package_arg)
    except Exception as err:
        return f"Error: Could not resolve package for '{package_arg}': {err}", True
    result = get_package_modules_markdown(package_path=pkg_path)
    return result, result.startswith("Error:")


def _tool_get_imports(*, arguments: dict[str, Any]) -> tuple[str, bool]:
    path_arg = str(arguments.get("path", "")).strip()
    if not path_arg:
        return "Error: Missing required argument 'path'.", True
    try:
        resolved = resolve_file_path(raw_path=path_arg)
    except Exception as err:
        return f"Error: Could not resolve file for '{path_arg}': {err}", True
    if not resolved.exists():
        return f"Error: Could not resolve file for '{path_arg}'.", True
    result = get_module_imports_markdown(file_path=resolved)
    return result, result.startswith("Error:")


def _resolve_unqualified_class_method(*, file_path: Path, method_name: str) -> list[str]:
    """Find top-level classes in file_path defining a method named method_name."""
    tree = ast.parse(file_path.read_text(encoding="utf-8"), filename=str(file_path))
    matches: list[str] = []
    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            for item in node.body:
                if isinstance(item, ast.FunctionDef | ast.AsyncFunctionDef) and item.name == method_name:
                    matches.append(f"{node.name}.{method_name}")
                    break
    return matches


def _tool_get_test_func(*, arguments: dict[str, Any]) -> tuple[str, bool]:
    path_arg = str(arguments.get("path", "")).strip()
    func_arg = str(arguments.get("func_name", "")).strip()
    if not path_arg or not func_arg:
        return "Error: Missing required arguments 'path' and 'func_name'.", True
    try:
        resolved = resolve_file_path(raw_path=path_arg)
    except Exception as err:
        return f"Error: Could not resolve file for '{path_arg}': {err}", True
    if not resolved.exists():
        return f"Error: Could not resolve file for '{path_arg}'.", True
    try:
        result = get_body_markdown(file_path=resolved, symbol_name=func_arg)
    except ValueError:
        if "." in func_arg:
            raise
        matches = _resolve_unqualified_class_method(file_path=resolved, method_name=func_arg)
        if len(matches) == 1:
            result = get_body_markdown(file_path=resolved, symbol_name=matches[0])
        elif len(matches) > 1:
            return (
                f"Error: Ambiguous test method '{func_arg}' found in multiple classes: "
                f"{', '.join(matches)}. Qualify as 'ClassName.{func_arg}'.",
                True,
            )
        else:
            raise
    return result, result.startswith("Error:")


_DISPATCH_MAP = {
    "ast_find_symbol": _tool_find_symbol,
    "ast_get_outline": _tool_get_outline,
    "ast_get_signature": _tool_get_signature,
    "ast_get_body": _tool_get_body,
    "ast_get_callers": _tool_get_callers,
    "ast_get_subclasses": _tool_get_subclasses,
    "ast_get_impact": _tool_get_impact,
    "ast_find_tests": _tool_find_tests,
    "ast_get_map": _tool_get_map,
    "ast_get_modules": _tool_get_modules,
    "ast_get_imports": _tool_get_imports,
    "ast_get_test_func": _tool_get_test_func,
}


def execute_ast_tool(*, name: str, arguments: dict[str, Any]) -> tuple[str, bool]:
    """Execute an AST tool and return (content_text, is_error)."""
    handler = _DISPATCH_MAP.get(name)
    if handler is None:
        return f"Error: Unknown tool '{name}'.", True
    try:
        return handler(arguments=arguments)
    except Exception as exc:
        return f"Error executing tool '{name}': {exc}", True
