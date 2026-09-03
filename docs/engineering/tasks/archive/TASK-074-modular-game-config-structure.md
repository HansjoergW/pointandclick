---
id: TASK-074
title: Modular GameConfig Structure with Nested Sub-Configs and Defaults
type: task
status: completed
task_type: REFACTORING
description: "Refactor `PACGameConfig` from a flat, monolithic list of attributes into structured, nested Pydantic configuration blocks (`AssetConfig`, `I18nConfig`, `WindowConfig`, `ResolutionConfig`, `GameplayCon."
tags: [task, refactoring, modular, game, config, structure]
conversation_id: b40571c3-2939-4373-affe-e89214a06b9c
---

# TASK-074: Modular GameConfig Structure with Nested Sub-Configs and Defaults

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
  - **Design & Thought Log:** [TASK-074-thoughts.md](../../../scratch/TASK-074-thoughts.md)
  - **Execution Logs Archive:** [TASK-074-logs.zip](./TASK-074-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Refactor `PACGameConfig` from a flat, monolithic list of attributes into structured, nested Pydantic configuration blocks (`AssetConfig`, `I18nConfig`, `WindowConfig`, `ResolutionConfig`, `GameplayConfig`). Provide sensible relative default paths based on `assets_dir` (e.g. `scenes_dir="data/scenes"`, `items_file="data/items.json"`, `player_spritesheet="sprites/player/player_sheet.png"`, `ink_story_file="story/main_story.json"`), so minimal configuration is needed in code or via JSON files. Support loading the complete game configuration directly from a JSON file (`PACGameConfig.from_json(path)`).

### 2. Functional & Technical Acceptance Criteria
- [ ] **Nested Configuration Models (Pydantic):**
  - `AssetConfig`: Manages `assets_dir: Path`, `scenes_dir: Path` (default: `<assets_dir>/data/scenes`), `items_file: Path` (default: `<assets_dir>/data/items.json`), `player_spritesheet: Path` (default: `<assets_dir>/sprites/player/player_sheet.png`), `ink_story_file: Path | None = None` (default: `<assets_dir>/story/main_story.json` if exists, else `None`).
    - Relative paths are automatically resolved against `assets_dir`.
  - `I18nConfig`: Manages `i18n_dir: Path | None = None` (default: `<assets_dir>/data/i18n` or `<assets_dir>/i18n` if exists), `default_language: str = "en"`, `fallback_language: str = "en"`.
  - `WindowConfig`: Manages window display settings (`width: int = 1280`, `height: int = 720`, `title: str = "Point & Click Adventure"`, `fullscreen: bool = False`). (Existing `WindowConfig` reused).
  - `ResolutionConfig`: Manages virtual resolution (`virtual_width: int = 1280`, `virtual_height: int = 720`, `pixel_perfect_filter: bool = True`). (Existing `ResolutionConfig` reused).
  - `GameplayConfig`: Manages `starting_scene: str = "room_street"`, `player_start_position: tuple[float, float] = (160.0, 90.0)`, `initial_items: list[str] = field(default_factory=list)`, `fallback_use_item_payload: str = "ink:fallback_use_item"`.
- [ ] **Top-Level `PACGameConfig` Composition:**
  - `PACGameConfig` embeds:
    - `assets: AssetConfig`
    - `window: WindowConfig = Field(default_factory=WindowConfig)`
    - `resolution: ResolutionConfig = Field(default_factory=ResolutionConfig)`
    - `i18n: I18nConfig = Field(default_factory=I18nConfig)`
    - `gameplay: GameplayConfig = Field(default_factory=GameplayConfig)`
  - Forwarding convenience properties on `PACGameConfig` (e.g., `config.assets_dir`, `config.scenes_dir`, `config.items_file`, `config.player_spritesheet`, `config.ink_story_file`, `config.i18n_dir`, `config.default_language`, `config.virtual_width`, `config.virtual_height`, `config.window_width`, `config.window_height`, `config.screen_width`, `config.screen_height`, `config.screen_title`, `config.starting_scene`, `config.player_start_position`, `config.initial_items`, `config.fallback_use_item_payload`) so that consumers (`PACGameplayView`, `GameWindow`) have full zero-boilerplate access without violating encapsulation.
- [ ] **JSON Configuration Loading:**
  - `PACGameConfig.from_json(path: Path | str, base_dir: Path | None = None) -> PACGameConfig` loads and parses JSON directly with encoding `utf-8`.
  - `PACGameConfig.from_dict(data: dict, base_dir: Path | None = None) -> PACGameConfig` parses nested dictionaries (as well as legacy flat structures if encountered) with path resolution.
- [ ] **Clean Separation & No Dead Legacy Aliasing:**
  - Strict Pydantic typing, clean validation error messages when required files/paths are missing.
  - `src/game/main.py` updated to use structured JSON loading (`game_config.json`) or clean minimal code instantiation.
  - Full test coverage for nested serialization, deserialization, default resolution, and overrides.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Package Layout (`src/pacframework/core/engine/`):**
  - `asset_config.py`: `AssetConfig(BaseModel)`
  - `i18n_config.py`: `I18nConfig(BaseModel)`
  - `window.py`: `WindowConfig(BaseModel)` (bestehend)
  - `resolution.py`: `ResolutionConfig(BaseModel)` (bestehend)
  - `gameplay_config.py`: `GameplayConfig(BaseModel)`
  - `game_config.py`: `PACGameConfig(BaseModel)`
  - `__init__.py`: Clean exports of all config classes.
- **Pydantic Model Validations & Defaults:**
  - Pydantic v2 `model_validator(mode="before")` or `field_validator` in `AssetConfig` ensuring paths are resolved relative to `assets_dir` or `base_dir`.
  - Seamless JSON schema generation via Pydantic (`PACGameConfig.model_json_schema()`).
- **Data & Demo Game Integration:**
  - Add `assets/config/game_config.json` (or `data/config/game_config.json`) as standard reference config for the demo game.
  - `src/game/main.py` demonstrates loading via `PACGameConfig.from_json(PROJECT_ROOT / "assets" / "config" / "game_config.json")`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Engine Configuration (`pacframework.core.engine`)**
  - [NEW] [asset_config.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/engine/asset_config.py)
  - [NEW] [i18n_config.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/engine/i18n_config.py)
  - [NEW] [gameplay_config.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/engine/gameplay_config.py)
  - [MODIFY] [game_config.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/engine/game_config.py)
  - [MODIFY] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/engine/__init__.py)
  - [NEW] [game_config.json](file:///c:/ieu/projects/pointAndClick/assets/config/game_config.json)
  - [MODIFY] [main.py](file:///c:/ieu/projects/pointAndClick/src/game/main.py)

#### Test Code Changes
- [x] **Unit & Compliance Tests**
  - [MODIFY] [test_game_config.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/engine/test_game_config.py)
  - [MODIFY] [test_layers.py](file:///c:/ieu/projects/pointAndClick/tests/compliance/architecture/test_layers.py)

### 3. Execution Log / Notes
- Created `AssetConfig`, `I18nConfig`, `GameplayConfig` as Pydantic models under `pacframework.core.engine`.
- Reused existing `WindowConfig` and `ResolutionConfig` models.
- Refactored `PACGameConfig` to composite all modular sub-configurations while providing forwarding properties for seamless backward/forward compatibility.
- Added `PACGameConfig.from_json` and `PACGameConfig.from_dict` with relative path resolution.
- Updated `src/game/main.py` to bootstrap from `assets/config/game_config.json`.
- All 210 tests passed with 92.37% coverage.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/ -v --tb=short` -> 210 passed
- [x] **Compliance Tests:** `poetry run pytest tests/compliance/ -v` -> 17 passed
- [x] **Static Code Analysis (Linting/Formatting/Types):** `poetry run python run_qa.py` -> All passed

### 2. Compliance Check
- [x] Layer boundaries are respected (0% UI/Arcade imports in `pacframework.core.engine`).
- [x] Test coverage meets framework threshold (> 90% total: 92.37%, >= 80% per module).

### 3. Test & Verification Output
```text
========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check
  [PASS]  Ruff Lint Check
  [PASS]  Pyright Type Check
  [PASS]  Pytest Execution (210 passed)
  [PASS]  Coverage Thresholds (Per-Module >= 80%, Total: 92.37% > 90%)
  [PASS]  Branch Safety Check (No direct src/tests changes on main)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-074-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
