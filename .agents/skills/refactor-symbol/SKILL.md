---
name: refactor-symbol
description: Execute semantic, AST-based symbol renamings (classes, functions, methods, modules, variables) across the pacframework, demo_game, and tests using Rope and scripts/refactor_symbol.py. Use whenever refactoring, renaming classes/methods, or restructuring Python code without risk of text-matching side effects.
---

# Refactor Symbol Skill (Semantic AST Refactoring via Rope)

This skill provides deterministic, workspace-wide symbol renaming powered by Python AST analysis (`rope`). It replaces error-prone text-based find-and-replace.

---

## 1. When to Use

- Renaming a **Class** across the engine, demo game, and tests.
- Renaming a **Method** or **Function** across multiple modules.
- Renaming a **Module** or package component.
- Renaming public **Variables** or **Constants**.

> [!CAUTION]
> Never use `replace_file_content` or string find-and-replace across files for Python symbols. Always use this skill and `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`.

---

## 2. CLI Refactoring Commands

### A. Renaming by Symbol Name (Recommended)
Locates the identifier in the definition file and renames all semantic occurrences across the workspace:
```bash
poetry run python .agents/skills/refactor-symbol/scripts/refactor_symbol.py --file src/pacframework/path/to/module.py --symbol OldSymbolName --new-name NewSymbolName
```

### B. Dry-Run Preview (Diff Check)
To preview unified diffs before writing any changes:
```bash
poetry run python .agents/skills/refactor-symbol/scripts/refactor_symbol.py --file src/pacframework/path/to/module.py --symbol OldSymbolName --new-name NewSymbolName --dry-run
```

### C. Renaming by Line and Column
If multiple symbols share the same name in one file, target the exact line & column:
```bash
poetry run python .agents/skills/refactor-symbol/scripts/refactor_symbol.py --file src/pacframework/path/to/module.py --line 45 --col 7 --new-name NewSymbolName
```

---

## 3. Post-Refactoring Verification Workflow

1. **Verify Python Type Integrity:**
   Run Pyright to ensure all references, type annotations, and imports resolved properly:
   ```bash
   poetry run pyright
   ```

2. **Check Non-Python Asset Files (Schemas, Configs, Story):**
   Rope refactors Python ASTs. If the renamed symbol corresponds to a string identifier in JSON schemas (`data/schemas/`), YAML configs (`demo_game/assets/config/`), or Ink stories (`demo_game/assets/story/`), use `grep_search` to verify and update those string configurations.

3. **Run Full QA Gate:**
   ```bash
   poetry run python run_qa.py
   ```
