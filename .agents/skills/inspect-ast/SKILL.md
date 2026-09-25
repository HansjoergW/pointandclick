---
name: inspect-ast
description: MANDATORY tool for inspecting Python symbol signatures, docstrings, exact function/method bodies, class inheritance hierarchies, and call sites without loading entire files into conversation context. You MUST trigger this skill before inspecting Python source files for classes, methods, or signatures to prevent token overflow. Prohibits full view_file reads on files >200 lines.
---

# Inspect AST Skill (Token-Efficient Code Inspection via AST)

This skill provides targeted, on-the-fly AST code inspection using `scripts/inspect_ast.py`. It serves as the developer's and agent's "magnifying glass" for symbol details, preventing large token consumption from `view_file` on entire 200–400 line Python modules.

---

## 1. When to Use

- Inspecting a function, method, or class **Signature** and **Docstring** without viewing the full file.
- Viewing the exact source code **Body** and line range `[L<start>-L<end>]` of a function or method.
- Finding all **Subclasses** inheriting from a specific base class across the repository.
- Locating all AST **Call Sites / Usages** of a function or method across the codebase.

> [!TIP]
> Use `docs/product/architecture/code_index.json` as the global map of modules/symbols, and use `inspect_ast.py` to drill down into symbol signatures and bodies. Avoid using `view_file` on large files when you only need to understand one method or signature!

---

## 2. CLI Inspection Commands

All commands run via `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py <subcommand>`.

### A. Extract Symbol Signature & Docstring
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

### B. Extract Symbol Source Body
Extracts the exact source lines of a symbol with line range metadata `[L<start>-L<end>]`:
```bash
poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py body <file_or_module> <symbol>
```
*Example:*
```bash
poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py body src/pacframework/builder/environment_builder.py GameEnvironmentBuilder.build
```

### C. Find Class Subclasses
Scans Python files under `--path` (default: `src`) to find all classes inheriting from `<base_class>`:
```bash
poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py subclasses <base_class> [--path PATH]
```
*Example:*
```bash
poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py subclasses PriorityUIModal --path src/pacframework
```

### D. Find Callers / Call Sites
Scans Python files under `--path` (default: `src`) for AST `Call` sites:
```bash
poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py callers <symbol_name> [--path PATH]
```
*Example:*
```bash
poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py callers set_target --path src/pacframework
```

---

## 3. Best Practices & Token Economy

1. **Signature First:** When checking parameters, types, or protocol compliance, always run `signature` before reading bodies.
2. **Targeted Body Slice:** If you need to understand or edit a method, run `body` to get the exact lines without reading unrelated code.
3. **Use Line Anchors for Edits:** The `body` command outputs `[L<start>-L<end>]`, which provides exact start and end line ranges for `replace_file_content`.
