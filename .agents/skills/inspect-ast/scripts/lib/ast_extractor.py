"""AST extraction functions for inspect_ast CLI: signatures, bodies, docstrings, and outline."""

from __future__ import annotations

import ast
import inspect
from pathlib import Path

SymbolNode = ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef


def resolve_file_path(*, raw_path: str) -> Path:
    """Resolve file path, dotted module path, or loose filename to an existing Python file."""
    path = Path(raw_path)
    if path.is_file():
        return path
    if path.suffix != ".py":
        py_cand = path.with_suffix(".py")
        if py_cand.is_file():
            return py_cand
    # Check if raw_path is dotted module notation, e.g. pacframework.core.engine
    module_path = Path(*raw_path.split("."))
    if module_path.with_suffix(".py").is_file():
        return module_path.with_suffix(".py")
    # Also check if it's under src/
    src_module_path = Path("src") / Path(*raw_path.split("."))
    if src_module_path.with_suffix(".py").is_file():
        return src_module_path.with_suffix(".py")

    # Loose filename search under src/ or tests/ (ignoring .venv and site-packages)
    target_name = path.name if path.suffix == ".py" else f"{path.name}.py"
    candidates: list[Path] = []
    for base in [Path("src"), Path("tests"), Path("demo_game/src"), Path("demo_game/tests")]:
        if base.is_dir():
            for f in base.rglob(target_name):
                if f.is_file() and not any(part.startswith((".", "_")) for part in f.parts):
                    candidates.append(f)

    if len(candidates) == 1:
        return candidates[0]
    if len(candidates) > 1:
        cand_str = "\n".join(f"- `{c.as_posix()}`" for c in candidates)
        raise ValueError(
            f"Ambiguous file name '{raw_path}'. Multiple candidates found:\n{cand_str}\n"
            "Please specify the path explicitly."
        )

    raise FileNotFoundError(f"Python source file not found: '{raw_path}'")


def _find_method_in_class(*, class_node: ast.ClassDef, method_name: str) -> tuple[SymbolNode, str | None]:
    """Find a method node and its docstring in a ClassDef."""
    for sub_node in class_node.body:
        if isinstance(sub_node, (ast.FunctionDef, ast.AsyncFunctionDef)) and sub_node.name == method_name:
            doc = ast.get_docstring(sub_node)
            return sub_node, doc
    raise ValueError(f"Method '{method_name}' not found in class '{class_node.name}'.")


def find_symbol_node(
    *,
    tree: ast.Module,
    symbol_name: str,
) -> tuple[SymbolNode, str | None]:
    """Locate symbol node (FunctionDef, AsyncFunctionDef, ClassDef) in AST tree.

    Supports top-level symbols ('my_func') and class methods ('MyClass.my_method').
    """
    parts = symbol_name.split(".")
    if len(parts) == 1:
        target = parts[0]
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.name == target:
                doc = ast.get_docstring(node)
                return node, doc
        raise ValueError(f"Symbol '{symbol_name}' not found in module.")

    if len(parts) == 2:
        class_name, method_name = parts
        for node in tree.body:
            if isinstance(node, ast.ClassDef) and node.name == class_name:
                return _find_method_in_class(class_node=node, method_name=method_name)
        raise ValueError(f"Class '{class_name}' not found in module.")

    raise ValueError(f"Unsupported symbol path nesting: '{symbol_name}'")


def format_signature_header(*, node: SymbolNode, source_lines: list[str]) -> str:
    """Extract signature header lines up to the colon / docstring start."""
    start_line = node.lineno - 1  # 0-indexed
    if node.body:
        first_body_line = node.body[0].lineno - 1
        raw_slice = source_lines[start_line:first_body_line]
        clean_lines: list[str] = []
        for line in raw_slice:
            clean_lines.append(line)
        header = "\n".join(clean_lines).rstrip()
        if header.endswith(":"):
            return header
        if not header.endswith(":"):
            for idx in range(first_body_line - 1, start_line - 1, -1):
                if ":" in source_lines[idx]:
                    return "\n".join(source_lines[start_line : idx + 1]).rstrip()
        return header

    return source_lines[start_line].strip()


def get_signature_markdown(*, file_path: Path, symbol_name: str) -> str:
    """Extract symbol signature, parameter types, return types, and docstrings."""
    content = file_path.read_text(encoding="utf-8")
    tree = ast.parse(content, filename=str(file_path))
    node, docstring = find_symbol_node(tree=tree, symbol_name=symbol_name)
    source_lines = content.splitlines()

    sig_header = format_signature_header(node=node, source_lines=source_lines)

    lines: list[str] = [
        f"### Symbol: `{symbol_name}`",
        f"- **File:** `{file_path}` [L{node.lineno}]",
        "```python",
        sig_header,
        "```",
    ]

    if docstring:
        clean_doc = inspect.cleandoc(docstring)
        lines.append("\n**Docstring:**\n```markdown")
        lines.append(clean_doc)
        lines.append("```")
    return "\n".join(lines)


def get_symbol_overview_markdown(*, file_path: Path, symbol_name: str) -> str:
    """Extract symbol signature, docstrings, line range, and for classes: list of methods."""
    content = file_path.read_text(encoding="utf-8")
    tree = ast.parse(content, filename=str(file_path))
    node, docstring = find_symbol_node(tree=tree, symbol_name=symbol_name)
    source_lines = content.splitlines()

    sig_header = format_signature_header(node=node, source_lines=source_lines)
    start_line = node.lineno
    end_line = getattr(node, "end_lineno", start_line)

    lines: list[str] = [
        f"### Symbol: `{symbol_name}` [L{start_line}-L{end_line}]",
        f"- **File:** `{file_path}`",
        "```python",
        sig_header,
        "```",
    ]

    if docstring:
        clean_doc = inspect.cleandoc(docstring)
        lines.append("\n**Docstring:**\n```markdown")
        lines.append(clean_doc)
        lines.append("```")

    if isinstance(node, ast.ClassDef):
        methods: list[str] = []
        for item in node.body:
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                item_end = getattr(item, "end_lineno", item.lineno)
                methods.append(f"- `{item.name}` [L{item.lineno}-L{item_end}]")
        if methods:
            lines.append("\n**Methods & Functions:**")
            lines.extend(methods)

    return "\n".join(lines)


def get_body_markdown(*, file_path: Path, symbol_name: str) -> str:
    """Extract exact source code lines for a given symbol."""
    content = file_path.read_text(encoding="utf-8")
    tree = ast.parse(content, filename=str(file_path))
    node, _ = find_symbol_node(tree=tree, symbol_name=symbol_name)
    source_lines = content.splitlines()

    start_line = node.lineno
    end_line = getattr(node, "end_lineno", start_line)
    body_slice = source_lines[start_line - 1 : end_line]
    body_text = "\n".join(body_slice)

    lines: list[str] = [
        f"### Symbol Body: `{symbol_name}` [L{start_line}-L{end_line}]",
        f"- **File:** `{file_path}`",
        "```python",
        body_text,
        "```",
    ]
    return "\n".join(lines)


def _format_node_doc_summary(*, docstring: str | None) -> str:
    """Return single-line summary of docstring or empty string."""
    if not docstring:
        return ""
    first_line = inspect.cleandoc(docstring).splitlines()[0].strip()
    return f" - _{first_line}_" if first_line else ""


def get_module_outline_markdown(*, file_path: Path) -> str:
    """Extract high-level outline of a module: docstring, constants, classes, and functions."""
    content = file_path.read_text(encoding="utf-8")
    tree = ast.parse(content, filename=str(file_path))
    source_lines = content.splitlines()

    module_doc = ast.get_docstring(tree)
    doc_summary = _format_node_doc_summary(docstring=module_doc)

    lines: list[str] = [
        f"### Module Outline: `{file_path}`",
        f"- **Summary:**{doc_summary if doc_summary else ' _(No module docstring)_'}",
        f"- **Total Lines:** {len(source_lines)}",
        "",
    ]

    imports: list[str] = []
    constants: list[str] = []
    classes: list[str] = []
    functions: list[str] = []

    for node in tree.body:
        # Imports
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.append(node.module)

        # Constants / type aliases
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id.isupper():
                    constants.append(f"`{target.id}` [L{node.lineno}]")
        elif isinstance(node, ast.AnnAssign):
            if isinstance(node.target, ast.Name) and (node.target.id.isupper() or "Type" in node.target.id):
                constants.append(f"`{node.target.id}` [L{node.lineno}]")

        # Top-level classes
        elif isinstance(node, ast.ClassDef):
            start = node.lineno
            end = getattr(node, "end_lineno", start)
            bases: list[str] = []
            for base in node.bases:
                if isinstance(base, ast.Name):
                    bases.append(base.id)
                elif isinstance(base, ast.Attribute):
                    bases.append(base.attr)
            base_str = f"({', '.join(bases)})" if bases else ""
            c_doc = _format_node_doc_summary(docstring=ast.get_docstring(node))
            classes.append(f"- **`class {node.name}{base_str}`** [L{start}-L{end}]{c_doc}")

        # Top-level functions
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            start = node.lineno
            end = getattr(node, "end_lineno", start)
            prefix = "async def " if isinstance(node, ast.AsyncFunctionDef) else "def "
            f_doc = _format_node_doc_summary(docstring=ast.get_docstring(node))
            functions.append(f"- **`{prefix}{node.name}(...)`** [L{start}-L{end}]{f_doc}")

    if imports:
        # Summarize unique root packages / modules imported
        unique_roots = sorted({imp.split(".")[0] for imp in imports})
        lines.append(f"**Dependencies / Imported Packages ({len(unique_roots)}):**")
        lines.append(", ".join(f"`{r}`" for r in unique_roots))
        lines.append("")

    if constants:
        lines.append(f"**Top-Level Constants & Aliases ({len(constants)}):**")
        lines.append(", ".join(constants))
        lines.append("")

    if classes:
        lines.append(f"**Classes ({len(classes)}):**")
        lines.extend(classes)
        lines.append("")

    if functions:
        lines.append(f"**Functions ({len(functions)}):**")
        lines.extend(functions)
        lines.append("")

    if not classes and not functions:
        lines.append("_No top-level classes or functions found._")

    return "\n".join(lines).rstrip()


def get_module_imports_markdown(*, file_path: Path) -> str:
    """Extract detailed list of all imported modules and symbols from a file."""
    content = file_path.read_text(encoding="utf-8")
    tree = ast.parse(content, filename=str(file_path))

    import_statements: list[str] = []
    for node in tree.body:
        if isinstance(node, ast.Import):
            for alias in node.names:
                as_clause = f" as {alias.asname}" if alias.asname else ""
                import_statements.append(f"- `import {alias.name}{as_clause}` [L{node.lineno}]")
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or "." * node.level
            symbols = ", ".join(
                f"{a.name}" + (f" as {a.asname}" if a.asname else "") for a in node.names
            )
            import_statements.append(f"- `from {mod} import {symbols}` [L{node.lineno}]")

    lines = [
        f"### Imports for `{file_path}`",
        f"- **Total Import Statements:** {len(import_statements)}",
        "",
    ]
    if not import_statements:
        lines.append("_No imports found in this module._")
    else:
        lines.extend(import_statements)

    return "\n".join(lines)

