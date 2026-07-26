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
| **Data Validation** | jsonschema | `>=4.0` | Validation of scenes, sprites, and inventory JSON files against schemas. |

---

## 2. Development, QA & Tooling

| Tool | Category | Target / Config | Description |
| :--- | :--- | :--- | :--- |
| **Package Manager** | Poetry | `pyproject.toml` | Dependency, lockfile, and virtual environment manager. |
| **Linter / Formatter** | Ruff | `ruff check`, `ruff format` | Code style enforcement (rules: pyflakes, pycodestyle, isort, bugbear, etc.). |
| **Type Checker** | Pyright | `pyrightconfig.json` | Static type checker running in `standard` mode (disabled rules in `tests/`). |
| **Test Framework** | pytest | `tests/` | Unit, integration, and compliance test runner. |
| **Coverage Tool** | pytest-cov | `>=90%` | Test coverage enforcement. |
| **QA Script** | run_qa.py | Root | Orchestrator script to run all checks (Ruff, Pyright, pytest + coverage). |

---

## 3. Asset Pipeline

- **Aseprite CLI:** Used for automated pixel art sprite sheet rendering and atlas packing.
- **Ink Compiler (inklecate):** Located under `localtools/inklecate/` to compile `.ink` files into `.json` narrative assets.
- **Python Manifest Exporter:** Automatically generates JSON manifests matching `sprite.schema.json`.
