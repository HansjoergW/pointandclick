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
├── run_qa.py                             # Framework QA Quality Gate
│
└── demo_game/                            # [NEW] Standalone Demo Adventure Game Project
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
- [x] **Test & Compliance Alignment:**
  - Framework tests in `tests/functional/` and `tests/compliance/` must pass cleanly without referencing demo game assets (using synthetic assets in `tests/resources/`).
  - Game tests moved to `demo_game/tests/test_main.py`.
  - Add compliance check `ARC-LAY-001-C-02` verifying framework root contains zero non-schema game data or unmanaged asset files.
  - QA runner `run_qa.py` passes 100%.
- [x] **Documentation & Rule Synchronization:**
  - Update `docs/engineering/guidelines/architecture/layers_module_guideline.md` (`ARC-LAY-001`) with physical project decoupling standards.
  - Update `README.md` to present the framework cleanly with clear separation between engine and `demo_game/`.
  - Update `.agents/AGENTS.md` (Section 0) directory and resource mapping.
  - Update `docs/product/architecture/asset_directory.md` to reflect the game-relative asset paths.
- [x] **Compliance & QA Gate:**
  - `poetry run python run_qa.py` in root passes 100% for the engine.
  - Running `poetry run python src/game/main.py` inside `demo_game/` launches the game seamlessly.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Guidelines & Documentation
- [x] **Component: Architecture Guidelines**
  - [MODIFY] [layers_module_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/architecture/layers_module_guideline.md) (`ARC-LAY-001`)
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

#### Test Code Updates
- [x] Move game integration tests into [test_main.py](file:///c:/ieu/projects/pointAndClick/demo_game/tests/test_main.py).
- [x] Add compliance test `test_framework_root_cleanliness` for `ARC-LAY-001-C-02` in [test_layers.py](file:///c:/ieu/projects/pointAndClick/tests/compliance/architecture/test_layers.py).
- [x] Update compliance tests ([test_asset_catalog.py](file:///c:/ieu/projects/pointAndClick/tests/compliance/document/test_asset_catalog.py), [test_i18n_parity.py](file:///c:/ieu/projects/pointAndClick/tests/compliance/i18n/test_i18n_parity.py), [test_ink_knots.py](file:///c:/ieu/projects/pointAndClick/tests/compliance/code/test_ink_knots.py)) to point to `demo_game/assets/`.

### 3. Execution Log / Notes
- Successfully segregated root engine framework (`pacframework`) and standalone demo game project (`demo_game`).
- Executed `run_qa.py` on framework: 212 tests passed, 92.61% coverage, all linters and typecheckers green.
- Executed `demo_game/tests/`: 2 passed.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Engine QA Suite:** `poetry run python run_qa.py` -> 212 passed, 92.61% coverage
- [x] **Demo Game Tests:** `poetry run pytest demo_game/tests/ -v` -> 2 passed

### 2. Compliance Check
- [x] Zero game code or assets in root `src/` or `data/` (only `data/schemas/` remains).
- [x] Framework is 100% standalone and redistributable.

### 3. Test & Verification Output
```text
========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check
  [PASS]  Ruff Lint Check
  [PASS]  Pyright Type Check
  [PASS]  Pytest Execution (212 passed)
  [PASS]  Coverage Thresholds (Per-Module >= 80%, Total: 92.61% > 90%)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-077-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-077-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
