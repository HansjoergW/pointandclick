---
id: ARC-CLI-SUBSYSTEM
title: CLI Subsystem
type: architecture
status: approved
description: Architecture specification for the PACFramework Command Line Interface (CLI).
tags: [architecture, subsystem, cli, click, tooling]
---

# Subsystem: PACFramework CLI Tooling & Command Architecture

## 1. Overview & Purpose

The **PACFramework CLI** (`pac`) provides an extensible, modular command-line interface for point-and-click adventure game developers. It serves as the primary toolchain for inspecting engine metadata, scaffolding projects, validating assets, compiling narrative stories, and exporting schemas.

The CLI is built using **Click** and is exposed as:
1. **Console Script Entrypoint:** `pac <command> [OPTIONS]` (configured in `pyproject.toml`).
2. **Python Executable Module:** `python -m pacframework.cli <command> [OPTIONS]`.

---

## 2. Package & Layer Architecture

The CLI lives in `src/pacframework/cli/` and acts as an outer interface/tooling boundary.

```mermaid
graph TD
    subgraph Execution_Entrypoints ["Entry Points"]
        Console["Console script 'pac'"]
        Module["python -m pacframework.cli"]
    end

    subgraph CLI_Subsystem ["pacframework.cli"]
        Init["__init__.py (exports cli)"]
        MainRunner["__main__.py (module runner)"]
        Main["main.py (Root Click Group 'cli')"]
        
        subgraph Subcommands ["commands/"]
            Info["info.py (pac info)"]
            FutureSchema["schema.py (pac schema export - TASK-086)"]
            FutureValidate["validate.py (pac validate scenes)"]
        end
    end

    subgraph Framework_Core ["pacframework Engine Core"]
        CoreEngine["core.engine (PACGameConfig)"]
        SceneMod["core.scene (SceneModel, SceneManager)"]
        Narrative["core.narrative (InkRunner)"]
    end

    Console --> Main
    Module --> MainRunner
    MainRunner --> Main
    Main --> Subcommands
    Subcommands --> Framework_Core
```

### File Responsibilities
- **`main.py`:** Defines the root `@click.group(name="pac")`, global options (`--version`, `--help`), and imports/registers all subcommands from `commands/`.
- **`__main__.py`:** Standard Python module execution trampoline. Invokes `main()` when run as `python -m pacframework.cli`.
- **`commands/`:** Subpackage where each CLI command or command-group resides in its own focused module (e.g. `info.py`, `schema.py`).

---

## 3. Layering & Decoupling Rules (`ARC-LAY-008`)

To maintain clean architectural boundaries:
- **Dependency Flow:** The CLI interface layer may import from `pacframework.core`, `pacframework.rendering`, `pacframework.presentation`, and `pacframework.testing`.
- **Prohibition:** Engine internals (`core/`, `presentation/`, `rendering/`, `testing/`) must **NEVER** import from `pacframework.cli`.
- **Enforcement:** Enforced via automated compliance test `tests/compliance/architecture/test_layers.py::test_no_internal_imports_from_cli`.

---

## 4. Current & Planned Command Set

### Available Commands
| Command | Options | Description |
| :--- | :--- | :--- |
| `pac --version` | `-V, --version` | Displays the current installed engine version (e.g., `pacframework, version 0.1.0`). |
| `pac --help` | `-h, --help` | Displays the help text, options, and list of registered subcommands. |
| `pac info` | None | Prints detailed runtime information: engine version, Python path/version, OS platform, Arcade backend. |
| `pac schema export` | `-o, --out-dir`, `-s, --schema`, `-f, --format`, `-h, --help` | Exports JSON/YAML Draft-07 Schemas generated dynamically from Pydantic models (`scene`, `game_config`, `inventory`, `sprite`, `object_sheet`, `i18n`, `asset`). |

### Planned Commands (Roadmap)
- `pac validate scenes <PATH>`: Validate all scene JSON files against Pydantic models before runtime.
- `pac i18n check <PATH>`: Verify translation key parity across languages.
- `pac init game <NAME>`: Scaffold a new standalone adventure game template.


---

## 5. Testing & Verification

CLI commands are tested using Click's isolated `CliRunner` under `tests/functional/unit/pacframework/cli/`:
- `test_main.py`: Tests root group options (`--version`, `--help`) and execution wrappers.
- `test___main__.py`: Tests `python -m pacframework.cli` execution via `runpy`.
- `commands/test_info.py`: Tests output formatting and status assertions of `pac info`.
