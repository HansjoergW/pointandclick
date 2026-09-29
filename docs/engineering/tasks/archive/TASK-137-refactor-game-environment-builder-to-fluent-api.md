---
id: TASK-137
title: Refactor GameEnvironmentBuilder to Fluent API and Eliminate Legacy Aliases
type: task
status: COMPLETED
task_type: REFACTORING
description: Modernize GameEnvironmentBuilder by replacing the bloated multi-argument parameter lists with a clean, strongly-typed fluent builder API, and eliminate legacy parameter aliases like audio_manager.
tags: [task, refactoring, builder, fluent-api, environment-builder, game-context]
conversation_id: "74a92c96-8973-42d3-a9aa-5da1f95b3fc0"
references:
  requirement: null
  bug_report: null
  adr: "docs/product/architecture/adr/ADR-008-game-context-and-environment-builder.md"
---

# TASK-137: Refactor GameEnvironmentBuilder to Fluent API and Eliminate Legacy Aliases

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): [ADR-008: GameContext Runtime Separation and GameEnvironmentBuilder Bootstrapping](../../../product/architecture/adr/ADR-008-game-context-and-environment-builder.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `74a92c96-8973-42d3-a9aa-5da1f95b3fc0`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:** [TASK-137-logs.zip](./TASK-137-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code (specifically remove `audio_manager` alias).
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **AST- & Index-First Code Exploration:** Investigating, navigating, or inspecting symbol signatures, bodies, inheritance, and test mappings must strictly use AST inspection tools (`inspect-ast` / `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py`) and indices (`code_index.json`, `test_index.json`). Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Currently, `GameEnvironmentBuilder.build_context(...)` and `GameEnvironmentBuilder.build(...)` accept long lists of parameters typed as `Optional[...] = None` solely to support dependency injection / overrides for testing. Additionally, legacy aliases like `audio_manager` exist alongside `audio`.
The goal is to transition `GameEnvironmentBuilder` into an expressive, fluent builder pattern (e.g. `GameEnvironmentBuilder.create(config=cfg).with_audio(mock).build_context()`, `builder.build()`), remove all backwards compatibility shims / aliases (`audio_manager`), while retaining convenient factory helpers (`GameEnvironmentBuilder.build_default(config=cfg)` or retaining `build(config=cfg)` without overrides) to keep simple call-sites clean.

### 2. Functional & Technical Acceptance Criteria
- [ ] `GameEnvironmentBuilder` supports fluent configuration chaining:
  - `.with_event_bus(bus: EventBus)`
  - `.with_scene_manager(scene_manager: SceneManager)`
  - `.with_inventory(inventory: InventoryManager)`
  - `.with_player(player: PlayerCharacterEntity)`
  - `.with_audio(audio: AudioManager)` (no `audio_manager` alias allowed)
  - `.with_save_manager(save_manager: SaveGameManager)`
  - `.with_ink_runner(ink_runner: InkRunner)`
  - `.with_localization(loc: LocalizationManager)`
  - `.with_cutscene_runner(cutscene_runner: CutsceneRunner)`
  - `.with_ink_event_registry(registry: InkEventRegistry)`
  - `.with_hotspot_action_registry(registry: HotspotActionRegistry)`
  - `.with_input_action_registry(registry: InputActionRegistry)`
  - `.with_ui_manager(ui_manager: PriorityUIManager)`
  - `.with_ui(ui: UIContainer)`
  - `.with_dialog_ui(dialog_ui: DialogUIProtocol)`
  - `.with_inventory_ui(inventory_ui: InventoryUIProtocol)`
  - `.with_menu_ui(menu_ui: MenuUIProtocol)`
- [ ] All methods return `Self` for fluent chaining.
- [ ] Construction methods:
  - `.build_context() -> GameContext`: Instantiates defaults for all unconfigured subsystems and returns a complete, strongly-typed `GameContext`.
  - `.build() -> PACGameplayView`: Assembles `GameContext`, UI overlays, HUD controller, and Camera, returning a ready-to-run `PACGameplayView`.
- [ ] Legacy aliases like `audio_manager` are completely removed across production and test code.
- [ ] Direct convenience shortcut `GameEnvironmentBuilder.build(config=config)` or `create(config=config).build()` works seamlessly without overriding arguments.
- [ ] Existing call sites across tests and documentation are updated cleanly to the new fluent API.
- [ ] Full quality gate passes (`poetry run python run_qa.py` with 100% linter/typing/test compliance).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None. `GameContext` remains an immutable, fully-populated dataclass.
- **Interface & API Changes:**
  - `GameEnvironmentBuilder` transitions from a purely static/classmethod utility to an instantiable Builder or provides a fluent entry point `GameEnvironmentBuilder(config=config)` / `GameEnvironmentBuilder.create(config=config)`.
  - Removal of `audio_manager: AudioManager | None = None` and `**context_overrides: Any`.
  - Static convenience methods (e.g. `GameEnvironmentBuilder.build(config=config)`) delegate internally to `GameEnvironmentBuilder.create(config=config).build()`.
- **Target Files & Symbol Contracts (from `code_index.json` & `test_index.json`):**
  - **WP1: Builder Core Refactoring**
    - Source: `src/pacframework/builder/environment_builder.py` (`GameEnvironmentBuilder`)
    - Tests: `tests/functional/unit/pacframework/builder/test_environment_builder.py`
  - **WP2: View and Integration Call-site Refactoring**
    - Source: `src/pacframework/presentation/views/gameplay_view.py`
    - Tests: `tests/functional/unit/pacframework/presentation/views/test_gameplay_view.py`, `tests/functional/unit/pacframework/presentation/views/test_gameplay_view_audio.py`, `tests/functional/presentation/test_dialog_event_pacing.py`
  - **WP3: Documentation & Subsystem Specs Synchronization**
    - Docs: `docs/product/architecture/subsystems/engine_config_and_assets.md`, `docs/product/architecture/code_index.json`, `docs/product/architecture/test_index.json`
  - **WP4: Verification & QA Gate**
    - Verification: `poetry run python run_qa.py`

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Environment Builder**
  - [x] [MODIFY] `src/pacframework/builder/environment_builder.py` (Implemented fluent builder API: `__init__`, `create()`, `with_*()` methods returning `Self`, `build_context()`, `build()`, and `build_default()` classmethod; completely removed `audio_manager` alias and untyped `**context_overrides`; line count kept under limit at 396 lines).
  - [x] [NEW] `src/pacframework/builder/ui_builder.py` (Extracted `GameUIBuilder.build_ui` modal and presentation bar wiring; 120 lines).
  - [x] [NEW] `src/pacframework/builder/context_builder.py` (Extracted `GameContextBuilder.build_context` core subsystem initialization; 171 lines).
  - [x] [NEW] `src/pacframework/builder/__init__.py` (Exposed `GameEnvironmentBuilder`, `GameUIBuilder`, and `GameContextBuilder`).
  - [x] [MODIFY] `demo_game/src/game/main.py` (Updated `GameEnvironmentBuilder.build()` invocation to `GameEnvironmentBuilder.build_default()`).

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [x] [MODIFY] `tests/functional/unit/pacframework/builder/test_environment_builder.py` (Added tests for fluent chaining, `build_context()`, `build()`, and `build_default()`).
  - [x] [NEW] `tests/functional/unit/pacframework/builder/test_context_builder.py` (Mirrored unit tests for `GameContextBuilder`).
  - [x] [NEW] `tests/functional/unit/pacframework/builder/test_ui_builder.py` (Mirrored unit tests for `GameUIBuilder`).
  - [x] [MODIFY] `tests/functional/unit/pacframework/presentation/views/test_gameplay_view.py` (Updated to `build_default`).
  - [x] [MODIFY] `tests/functional/unit/pacframework/presentation/views/test_gameplay_view_audio.py` (Updated to fluent builder with `.with_audio()`).
  - [x] [MODIFY] `tests/functional/unit/pacframework/presentation/views/test_gameplay_view_camera.py` (Updated to `build_default`).
- [x] **Integration & Presentation Tests**
  - [x] [MODIFY] `tests/functional/presentation/test_dialog_event_pacing.py` (Updated to fluent builder with `.with_inventory()`).
  - [x] [MODIFY] `tests/functional/integration/game/views/test_gameplay_camera.py` (Updated to `build_default`).
  - [x] [MODIFY] `tests/functional/integration/game/views/test_gameplay_loop.py` (Updated to `build_default`).

### 3. Execution Log / Notes
- **WP1 completed & modularized under CDE-PYT-018 limit:**
  - `GameEnvironmentBuilder` transformed into an instantiable fluent builder with `create(config=config)` and full method chaining.
  - Subsystems configurable via explicit methods (`with_event_bus`, `with_scene_manager`, `with_inventory`, `with_player`, `with_audio`, `with_save_manager`, `with_ink_runner`, `with_localization`, `with_cutscene_runner`, `with_ink_event_registry`, `with_hotspot_action_registry`, `with_input_action_registry`, `with_ui_manager`, `with_ui`, `with_dialog_ui`, `with_inventory_ui`, `with_menu_ui`).
  - Completely purged legacy `audio_manager` alias and `**context_overrides: Any`.
  - Modularized builder package to adhere to `CDE-PYT-018` (<400 lines per module):
    - `environment_builder.py`: 396 lines (orchestration, fluent interface, full Google-format docstrings).
    - `ui_builder.py`: 120 lines (presentation modals & bars).
    - `context_builder.py`: 171 lines (engine subsystems & evaluation setup).
- **WP2 completed (Call-Site Refactoring):**
  - All test call-sites using overrides transitioned to fluent chaining (`with_audio`, `with_inventory`).
  - All test and game entry points using default wiring transitioned to `GameEnvironmentBuilder.build_default(config=...)`.
  - Removed old temporary test file `test_builders_subsystems.py` and replaced with strictly mirrored `test_context_builder.py` and `test_ui_builder.py` to satisfy `CDE-TST-001` and `CDE-TST-004`.
- **WP3 completed (Documentation & Index Sync):**
  - Updated `docs/product/architecture/subsystems/engine_config_and_assets.md`.
  - Codebase AST index synchronized: `docs/product/architecture/code_index.json`.
  - Test index synchronized: `docs/product/architecture/test_index.json`.
- **WP4 completed (Full QA Gate):**
  - All 11 QA stages passed via `poetry run python run_qa.py`.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacframework/builder/test_environment_builder.py`
- [x] **View Tests:** `poetry run pytest tests/functional/unit/pacframework/presentation/views/`
- [x] **Static Code Analysis & QA Gate:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] No legacy shims or backwards compatibility aliases (`audio_manager`) remain.
- [x] Zero positional arguments policy enforced.
- [x] All public builder methods are type-annotated and documented with Google-style docstrings (`CDE-PYT-016`).
- [x] Test coverage meets framework threshold (>90%).
- [x] Test structure mirroring verified (`CDE-TST-001`, `CDE-TST-004`).
- [x] Module size limit (<400 lines) verified (`CDE-PYT-018`).

### 3. Test & Verification Output
```bash
========================================================================
  SUMMARY (68.01s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
  [PASS]  Pytest Agent Skills
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
  [PASS]  Pytest Functional (Demo Game)
  [PASS]  Pytest Compliance (Demo Game)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-137-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
