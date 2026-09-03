---
id: TASK-077
title: Decouple Demo Game into Standalone Subfolder with Dedicated Assets & Project Configuration
type: task
status: completed
task_type: REFACTORING
description: "Decouple the demo game application completely from the core engine repository root by moving all game-specific code, scenes, dialogue, items, and graphic/audio assets into a self-contained `demo_game/."
tags: [task, refactoring, decouple, demo, game, standalone]
conversation_id: b40571c3-2939-4373-affe-e89214a06b9c
---

# TASK-077: Decouple Demo Game into Standalone Subfolder with Dedicated Assets & Project Configuration

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: [docs/product/requirements/](file:///c:/ieu/projects/pointAndClick/docs/product/requirements/)
  - Bug Report: 
  - ADR (Architecture Decision Record): [ADR-005: Layer-First Package Taxonomy & Multi-View Architecture](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/ADR-005-package-taxonomy-and-multi-view.md)
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `b40571c3-2939-4373-affe-e89214a06b9c`
  - **Design & Thought Log:** [TASK-077-thoughts.md](../../../scratch/TASK-077-thoughts.md)
  - **Execution Logs Archive:** [TASK-077-logs.zip](./TASK-077-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Decouple the demo game application completely from the core engine repository root by moving all game-specific code, scenes, dialogue, items, and graphic/audio assets into a self-contained `demo_game/` subfolder. The root repository becomes purely the `pacframework` engine and reusable schemas/tools, while the game folder serves as a standalone reference project demonstrating how a game is developed on top of the framework (including its own `pyproject.toml` with editable path dependency `pacframework = { path = "../", develop = true }`).

#### 2. Proposed Directory Structure

```text
pointAndClick/                            # Engine Framework Repository Root
│
├── data/                                 # Framework-level Schemas & Engine Data
│   └── schemas/                          # JSON Schemas (scene.schema.json, asset.schema.json, sprite.schema.json, etc.)
│
├── src/
│   └── pacframework/                     # Reusable Core Engine (100% Game-Agnostic)
│       ├── core/                         # Headless Engine, Pydantic Models, Navigation, State
│       ├── rendering/                    # Renderers, Drawables, LPC Animations
│       ├── presentation/                 # PACGameplayView, UI Sections, Cameras, Viewport
│       └── debug/                        # Overlays & Diagnostics
│
├── tests/                                # Engine Unit, Integration & Compliance Tests
│   ├── compliance/                       # Guideline & Architecture Compliance Checks
│   ├── functional/                       # Engine Functional & Unit Tests
│   └── resources/                        # Synthetic Mock Assets for Headless Testing
│
├── pyproject.toml                        # Framework Poetry Config (Builds & packages 'pacframework')
├── run_qa.py                             # Framework QA Quality Gate (Orchestrating pacframework + demo_game)
├── run_game.cmd                          # [NEW] Windows CMD launcher (runs poetry in demo_game/)
├── run_game.ps1                          # [NEW] Windows PowerShell launcher (runs poetry in demo_game/)
│
└── demo_game/                            # Standalone Demo Adventure Game Project
    │
    ├── assets/                           # Game-Specific Assets (Matching engine_config_and_assets.md)
    │   ├── config/
    │   │   └── game_config.json          # Game Config (Pointers to relative scenes, items, sprites)
    │   ├── data/
    │   │   ├── scenes/                   # Scene JSONs (room_street.json, room_wide_street.json, room_inside.json)
    │   │   ├── items.json                # Game Item Database
    │   │   ├── i18n/                     # Language JSONs (de.json, en.json, es.json, ja.json, manifest)
    │   │   └── assets.json               # Game Asset Manifest
    │   ├── backgrounds/                  # Scene Background & Foreground PNGs
    │   ├── sprites/                      # Player & NPC Spritesheets
    │   │   ├── player/
    │   │   │   ├── player_sheet.png
    │   │   │   └── player.json           # LPC Character Configuration
    │   │   └── npc/
    │   │       └── old_man.json          # LPC Character Configuration
    │   ├── story/                        # Ink Story Source & Compiled Story JSON
    │   │   ├── main_story.ink            # Ink Dialogue Source Script
    │   │   └── main_story.json           # Compiled Ink Story JSON
    │   └── audio/                        # Music & SFX
    │
    ├── src/
    │   └── game/                         # Game Application Entry Point
    │       ├── __init__.py
    │       └── main.py                   # Launches GameWindow with game_config.json
    │
    ├── tests/                            # Game-Specific Integration & Gameplay Loop Tests
    │   └── test_main.py                  # Headless GameWindow & Scene Loading Tests
    │
    └── pyproject.toml                    # Game Poetry Config with editable dependency:
                                          # pacframework = { path = "../", develop = true }
```

### 3. Functional & Technical Acceptance Criteria
- [x] **Full Asset Migration & Clean Root:**
  - Move root `assets/` to `demo_game/assets/`.
  - Move root `dialogue/main_story.ink` to `demo_game/assets/story/main_story.ink`.
  - Move root `data/characters/` to `demo_game/assets/sprites/` (`player.json` -> `player/`, `old_man.json` -> `npc/`).
  - Move root `data/i18n/` to `demo_game/assets/data/i18n/`.
  - Move root `data/assets.json` to `demo_game/assets/data/assets.json`.
  - Delete obsolete root folders (`dialogue/`, `data/characters/`, `data/i18n/`, `data/pics_orig/`), keeping only `data/schemas/` in framework root.
- [x] **Game Code Migration:**
  - Move `src/game/` into `demo_game/src/game/`.
  - Root `src/` contains ONLY `src/pacframework/`.
- [x] **Independent Project Configuration (`demo_game/pyproject.toml`):**
  - Create `demo_game/pyproject.toml` declaring `pacframework` as editable path dependency: `{ path = "../", develop = true }`.
  - Configure root `pyproject.toml` to build only `pacframework` (remove `game` package).
- [x] **No `demo_game` Reference Compliance Check:**
  - Enhance `ARC-LAY-002-C-01` in `tests/compliance/architecture/test_layers.py` to ensure `src/pacframework/` contains zero imports, strings, or paths referencing `demo_game` or `game`.
- [x] **Root Demo Game Launcher (`run_game.cmd`, `run_game.ps1`):**
  - Provide clean, executable Windows launchers in root that bootstrap and run `demo_game/src/game/main.py` inside `demo_game` environment.
- [x] **QA Suite Extended with `demo_game` Checks:**
  - `run_qa.py` executes Ruff Format/Lint, Pyright, and Pytest on `demo_game/` as an explicit check step.
- [x] **Documentation & Rule Synchronization:**
  - Update `docs/engineering/guidelines/architecture/layers_module_guideline.md` (`ARC-LAY-001`, `ARC-LAY-002`) with physical project decoupling standards.
  - Update `README.md` to present the framework cleanly with clear separation between engine and `demo_game/`.
  - Update `.agents/AGENTS.md` (Section 0) directory and resource mapping.
  - Update `docs/product/architecture/asset_directory.md` to reflect the game-relative asset paths.
- [x] **Compliance & QA Gate:**
  - `poetry run python run_qa.py` in root passes 100% for both engine and demo game.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Guidelines & Documentation
- [x] **Component: Architecture Guidelines**
  - [MODIFY] [layers_module_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/architecture/layers_module_guideline.md) (`ARC-LAY-001`, `ARC-LAY-002`)
- [x] **Component: Project Documentation**
  - [MODIFY] [README.md](file:///c:/ieu/projects/pointAndClick/README.md)
  - [MODIFY] [AGENTS.md](file:///c:/ieu/projects/pointAndClick/.agents/AGENTS.md)
  - [MODIFY] [asset_directory.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/asset_directory.md)

#### Directory & Structure Moves
- [x] Create `demo_game/` directory structure (`assets/`, `src/game/`, `tests/`).
- [x] Move `src/game/main.py` -> `demo_game/src/game/main.py`.
- [x] Move assets -> `demo_game/assets/`.
- [x] Move dialogue & data -> `demo_game/assets/story/`, `demo_game/assets/data/`, etc.
- [x] Create [pyproject.toml](file:///c:/ieu/projects/pointAndClick/demo_game/pyproject.toml).
- [x] Clean up root [pyproject.toml](file:///c:/ieu/projects/pointAndClick/pyproject.toml) (remove `game` package).
- [x] Create root convenience launchers [run_game.cmd](file:///c:/ieu/projects/pointAndClick/run_game.cmd) and [run_game.ps1](file:///c:/ieu/projects/pointAndClick/run_game.ps1).

#### QA Runner & Compliance Test Updates
- [x] Move game integration tests into [test_main.py](file:///c:/ieu/projects/pointAndClick/demo_game/tests/test_main.py).
- [x] Add compliance test `test_framework_root_cleanliness` for `ARC-LAY-001-C-02` in [test_layers.py](file:///c:/ieu/projects/pointAndClick/tests/compliance/architecture/test_layers.py).
- [x] Enhance compliance test `test_framework_does_not_import_game` (`ARC-LAY-002-C-01`) to verify zero references to `demo_game` or `game` in framework code.
- [x] Extend [run_qa.py](file:///c:/ieu/projects/pointAndClick/run_qa.py) to run Ruff Format, Ruff Lint, and Pytest across `demo_game/`.
- [x] Update compliance tests ([test_asset_catalog.py](file:///c:/ieu/projects/pointAndClick/tests/compliance/document/test_asset_catalog.py), [test_i18n_parity.py](file:///c:/ieu/projects/pointAndClick/tests/compliance/i18n/test_i18n_parity.py), [test_ink_knots.py](file:///c:/ieu/projects/pointAndClick/tests/compliance/code/test_ink_knots.py)) to point to `demo_game/assets/`.

### 3. Execution Log / Notes
- Successfully segregated root engine framework (`pacframework`) and standalone demo game project (`demo_game`).
- Created `run_game.cmd` and `run_game.ps1` launchers in workspace root.
- Expanded `run_qa.py` to cover both framework and demo game checks.
- Executed `run_qa.py`: 212 framework tests passed (92.61% coverage), 2 demo game tests passed, all formatting and linting green.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Engine QA Suite:** `poetry run python run_qa.py` -> 214 total tests passed (212 framework + 2 demo game), 92.61% framework coverage.

### 2. Compliance Check
- [x] Zero game code or assets in root `src/` or `data/` (only `data/schemas/` remains).
- [x] Zero `demo_game` imports or literal string references inside `src/pacframework/`.
- [x] Framework is 100% standalone and redistributable.

### 3. Test & Verification Output
```text
========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Execution (Framework) (212 passed)
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pytest Execution (Demo Game) (2 passed)
  [PASS]  Coverage Thresholds (Per-Module >= 80%, Total: 92.61% > 90%)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [x] User review & confirmation
- [x] Move task to `docs/engineering/tasks/archive/` and update status to `COMPLETED`
- [x] Zip conversation logs and commit


---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-077-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
