---
id: ARC-TECH-STACK
title: Tech Stack
type: architecture
status: approved
description: Architecture specification for Tech Stack.
tags: [architecture, subsystem, tech, stack]
---

# Technology Stack

This document serves as the single source of truth for all technologies, frameworks, and libraries utilized in the Point & Click Adventure Engine project.

> [!IMPORTANT]
> **Synchronisation Rule:** This document **must** be updated immediately whenever dependencies or tool configurations are modified in `pyproject.toml` or `pyrightconfig.json`.

---

## 1. Core Stack

| Component | Technology | Version / Range | Description |
| :--- | :--- | :--- | :--- |
| **Programming Language** | Python | `>=3.12` | Core programming language for engine, game logic, and scripting. |
| **Graphics Engine** | Arcade | `>=3.0` | OpenGL-accelerated 2D graphics framework used for window management, drawing, and input. |
| **Dialogue Engine** | Ink | `bink>=0.7.1` | Narrative scripting language for dialogue flow and puzzle state. |
| **Data Validation** | Pydantic & jsonschema | `pydantic>=2.13`, `jsonschema>=4.0` | Validation of scenes, sprites, models, and configuration. |
| **YAML Parser** | PyYAML | `pyyaml>=6.0` | Transparent YAML file parsing for configuration, scenes, items, and manifests. |
| **CLI Framework** | Click | `>=8.1` | Command Line Interface framework for framework tools and developer commands (`pac`). |
| **GUI Framework (Editor)** | PySide6 | `>=6.8` | Qt 6 bindings used for the standalone scene designer visual editor (`pacdesigner`). |


---

## 2. Development, QA & Tooling

| Tool | Category | Target / Config | Description |
| :--- | :--- | :--- | :--- |
| **Package Manager** | Poetry | `pyproject.toml` | Dependency, lockfile, and virtual environment manager. |
| **Linter / Formatter** | Ruff | `ruff check`, `ruff format` | Code style enforcement (rules: pyflakes, pycodestyle, isort, bugbear, etc.). |
| **Type Checker** | Pyright | `pyrightconfig.json` | Static type checker running in `standard` mode (disabled rules in `tests/`). |
| **Test Framework** | pytest | `tests/` | Unit, integration, and compliance test runner. |
| **Parallel Test Runner** | pytest-xdist | `>=3.8` | Multi-process parallel execution for framework functional tests (`-n 4 --dist loadscope`). |
| **Qt Test Extension** | pytest-qt | `>=4.4` | Headless widget testing harness and `qtbot` fixtures for PySide6 components. |
| **Coverage Tool** | pytest-cov | `>=90%` | Test coverage enforcement. |
| **Codebase Indexer** | update_code_index.py | `docs/product/architecture/code_index.json` | AST-based codebase symbol, layer, docstring and integrity hash index generator. |
| **Test Indexer** | update_test_index.py | `docs/product/architecture/test_index.json` | AST-based test codebase index generator (suites, cases, markers, hashes). |
| **QA Script** | run_qa.py | Root | Orchestrator script to run all checks (Ruff, Pyright, pytest + coverage). |

---

## 3. Asset Pipeline

- **Aseprite CLI:** Used for automated pixel art sprite sheet rendering and atlas packing.
- **Ink Compiler (inklecate):** Located under `localtools/inklecate/` to compile `.ink` files into `.json` narrative assets.
- **Python Manifest Exporter:** Automatically generates JSON manifests matching `sprite.schema.json`.

---

## 4. Directory Structure

```
├── .agents/                    # Custom agent loops and local skills
├── assets/                     # Consolidated runtime game resources
│   ├── backgrounds/            # Scene background and foreground PNGs
│   ├── data/                   # Runtime scenes and items databases
│   │   └── scenes/             # Scene JSON definitions
│   │       └── room_*.json
│   │   └── items.json          # Global items database
│   ├── sprites/                # Spritesheets and animation JSON manifests
│   └── story/                  # Compiled Ink story JSON files (main_story.json)
├── data/                       # Source configs and validation schemas
│   ├── characters/             # Character LPCG layout files (build source)
│   └── schemas/                # JSON schemas for scenes, sprites, assets validation
├── demo_game/                  # Standalone reference demo game project
│   ├── assets/                 # Demo game specific assets and configs
│   ├── src/                    # Demo game application entry
│   └── tests/                  # Demo game specific tests
├── dialogue/                   # Narrative dialogue sources
│   └── main_story.ink          # Raw Ink narrative story script
├── localtools/                 # Local binaries and resources (inklecate, spritesheets)
├── scripts/                    # Asset compilation and helper developer tools
├── src/                        # Python codebase
│   ├── pacdesigner/            # Standalone visual scene designer tooling (PySide6)
│   └── pacframework/           # Generic reusable point-and-click engine framework
└── tests/                      # pytest test suite
    ├── compliance/             # Guidelines enforcement and architecture compliance tests
    └── functional/             # Headless functional unit and integration tests
```

