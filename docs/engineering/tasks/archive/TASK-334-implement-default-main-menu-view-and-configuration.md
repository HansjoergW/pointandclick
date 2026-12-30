---
id: TASK-334
title: Implement Default Main Menu View and Configuration
type: task
status: validating
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-334: Implement Default Main Menu View and Configuration."
tags: [task, feature_implementation]
---

# TASK-334: Implement Default Main Menu View and Configuration

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Specification: [FW-ENGINE-BOOTSTRAP.md](../../../product/specs/fw/FW-ENGINE-BOOTSTRAP.md) (`F-FW-ENGINE-BOOTSTRAP-001-C-005`, `F-FW-ENGINE-BOOTSTRAP-004-C-004`), [FW-UI-HUD.md](../../../product/specs/fw/FW-UI-HUD.md) (`F-FW-UI-HUD-007`, `F-FW-UI-HUD-007-C-001..004`)
  - Use Cases: [UC-FW-009](../../../product/usecases/fw/UC-FW-009-ui-hud-modals-and-custom-hooks.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (`CDE-PYT-018`, `CDE-TST-001`, `CDE-TST-011`, `DOC-SPC-002`, `DOC-SPC-006`, `P-CDE-PYT-007`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `02b827ac-a213-4147-882d-a09be06a37c4`
  - **Implementation Conversation ID:** `02b827ac-a213-4147-882d-a09be06a37c4`
  - **Retrospective Conversation ID:** `02b827ac-a213-4147-882d-a09be06a37c4`
  - **Design & Thought Log:** [TASK-334-thoughts.md](../../../scratch/TASK-334-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-334-preparation-logs.zip](./TASK-334-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-334-logs.zip](./TASK-334-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-334-retro-logs.zip](./TASK-334-retro-logs.zip) (Optional)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST MCP -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or call `call_mcp_tool(ServerName="ast-inspector", ToolName="ast_get_map", Arguments={})` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation (MCP Primary):** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites directly via `call_mcp_tool(ServerName="ast-inspector", ...)` (`ast_get_map`, `ast_get_modules`, `ast_find_symbol`, `ast_get_outline`, `ast_get_imports`, `ast_get_signature`, `ast_get_body`, `ast_get_callers`, `ast_get_subclasses`, `ast_get_impact`, `ast_find_tests`, `ast_get_test_func`). Fall back to `inspect_ast.py` CLI only if the MCP server is unavailable.
  3. **Targeted View Only:** Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited. `view_file` is reserved exclusively for pinpointing exact line ranges immediately before applying edits with `replace_file_content`.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)
<!--
To be filled out during the task planning phase and frozen after review. 
No modifications allowed during implementation without moving the task back to UNDER_REVIEW.
-->

### 1. Goal
Provide a minimal, ready-to-use default startup Main Menu (`PACMainMenuView`) displayed when launching a PAC game, offering **Play**, **Load**, **Language** (cycle), and **Quit** actions with optional declarative title and background image configuration (`MainMenuConfig`). Game developers can customize it declaratively via `game_config.yaml` or replace it entirely with a custom `arcade.View` via `MainMenuViewProtocol` and `GameEnvironmentBuilder.with_main_menu_view(...)`, while `pac preview` and `GameEnvironmentBuilder.build_default(...)` continue launching directly into `PACGameplayView`.

### 2. Functional & Technical Acceptance Criteria
- [x] **AC-1 (`MainMenuConfig`):** `PACGameConfig` exposes `main_menu: MainMenuConfig` (`enabled: bool = True`, `title: str | None = None`, `background_image: str | None = None`) loaded cleanly from YAML/JSON with sensible defaults.
- [x] **AC-2 (`PACMainMenuView` Rendering & Input):** `PACMainMenuView` renders on the fixed virtual canvas (`ViewportManager` + `Camera2D`), displays `main_menu.title` (falling back to `window.title`) and optional `main_menu.background_image`, and exposes vertically stacked buttons (**Play**, **Load**, **Language**, **Quit**) operable via both mouse hover/click and keyboard (`UP`/`DOWN`/`ENTER`/`SPACE`).
- [x] **AC-3 (Play, Load & Quit Flows):** Activating **Play** invokes `on_play()` to transition into a fresh `PACGameplayView`; activating **Load** opens `SaveLoadModalUI` in `LOAD` mode (routing input exclusively to the modal, with `ESCAPE` returning to the menu) and delegates slot selection to `on_load_slot(slot_id)`; activating **Quit** invokes `on_quit()` (or closes the attached window).
- [x] **AC-4 (Live Language Cycling):** Activating **Language** cycles through `LocalizationManager.get_available_languages()`, updates active language via `set_language(...)`, refreshes menu labels live, and carries the chosen language into `PACGameplayView` via the shared `GameContext`. When `<= 1` language is configured, the Language button is hidden.
- [x] **AC-5 (Builder & Custom Replacement Hook):** `GameEnvironmentBuilder` provides `with_main_menu_view(main_menu_factory=...)`, `build_main_menu(...)`, and `build_start_view(...)` (respecting `config.main_menu.enabled`), while `build_default(...)` continues returning `PACGameplayView` directly (preserving `pac preview` and existing callers).
- [x] **AC-6 (Demo Game, E2E & Docs):** `demo_game/src/game/main.py` launches via `build_start_view()`, all 4 `demo_game` locales define `ui.menu.play`, `UC-FW-009` + `e2e_coverage.yaml` + E2E tests cover the new Main Menu workflows, user guides under `docs/user/framework/` are updated, and `poetry run python run_qa.py` passes with ≥90% coverage.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `F-FW-ENGINE-BOOTSTRAP-001-C-005` | Constraint | `PACGameConfig.main_menu: MainMenuConfig` (`enabled`, `title`, `background_image`) | [x] | [x] | [x] |
| `F-FW-ENGINE-BOOTSTRAP-004-C-004` | Constraint | `GameEnvironmentBuilder` `build_main_menu`, `build_start_view`, `with_main_menu_view` | [x] | [x] | [x] |
| `F-FW-UI-HUD-007` | Feature | Default Startup Main Menu View & Custom Replacement Hook | [x] | [x] | [x] |
| `F-FW-UI-HUD-007-C-001` | Constraint | `PACMainMenuView` virtual canvas, title/background, mouse & keyboard navigation | [x] | [x] | [x] |
| `F-FW-UI-HUD-007-C-002` | Constraint | Play, Load (`SaveLoadModalUI` LOAD mode), and Quit action flows | [x] | [x] | [x] |
| `F-FW-UI-HUD-007-C-003` | Constraint | Language cycle button, live label refresh, hidden when `<= 1` language | [x] | [x] | [x] |
| `F-FW-UI-HUD-007-C-004` | Constraint | Custom `arcade.View` replacement via `MainMenuViewProtocol` & `with_main_menu_view` | [x] | [x] | [x] |

- **Data Model Changes:**
  - Add `MainMenuConfig(BaseModel)` in `src/pacframework/core/engine/game_config.py`:
    - `enabled: bool = True`
    - `title: str | None = None`
    - `background_image: str | None = None`
  - Add `main_menu: MainMenuConfig = Field(default_factory=MainMenuConfig)` on `PACGameConfig`.
  - Export `MainMenuConfig` from `pacframework.core.engine`.
- **Interface & API Changes:**
  - New `src/pacframework/presentation/views/protocols.py`:
    - `MainMenuViewProtocol(Protocol)` defining view lifecycle (`setup`, `on_draw`, `on_update`, `on_resize`, `on_mouse_press`, `on_mouse_motion`, `on_key_press`).
    - `MainMenuViewFactory(Protocol)` with keyword-only `__call__(self, *, context: GameContext, on_play: Callable[[], None], on_load_slot: Callable[[str], None], on_quit: Callable[[], None]) -> arcade.View`.
  - New `src/pacframework/presentation/views/main_menu_view.py`:
    - `PACMainMenuView(arcade.View)` with keyword-only `__init__(self, *, context: GameContext, on_play: Callable[[], None], on_load_slot: Callable[[str], None], on_quit: Callable[[], None] | None = None)`.
    - Decomposed private helpers (`_build_buttons`, `_compute_button_rects`, `_draw_background`, `_draw_title`, `_draw_buttons`, `_activate_button`, `_cycle_language`, `_open_load_modal`, `_close_load_modal`) to keep methods flat and compliant with Ruff complexity limits.
    - Embeds `SaveLoadModalUI` (opened in `SaveLoadMode.LOAD`) for slot selection; subscribes to `context.localization.add_language_changed_listener` (unsubscribed in `on_hide_view`).
  - `GameEnvironmentBuilder` (`src/pacframework/builder/environment_builder.py`):
    - `with_main_menu_view(self, *, main_menu_factory: MainMenuViewFactory) -> Self`
    - `build_main_menu(self, *, context: GameContext | None = None, on_play: Callable[[], None] | None = None, on_load_slot: Callable[[str], None] | None = None, on_quit: Callable[[], None] | None = None) -> arcade.View`
    - `build_start_view(self, *, context: GameContext | None = None) -> arcade.View` (returns `build_main_menu(...)` if `config.main_menu.enabled` else `build(...)`)
    - Default `on_play` builds `PACGameplayView` with the shared `ctx`, switches window view, and calls `gameplay_view.setup()`.
    - Default `on_load_slot(slot_id)` builds `PACGameplayView` with the shared `ctx`, switches window view, calls `gameplay_view.setup()`, and publishes `LoadGameRequestedEvent(slot_id=slot_id)`.
  - Export `PACMainMenuView`, `MainMenuViewProtocol`, `MainMenuViewFactory` from `pacframework.presentation.views` and `PACMainMenuView`, `MainMenuConfig` from `pacframework`.
- **Design Decisions & Patterns:**
  - Standalone `arcade.View` (`PACMainMenuView`) rather than a gameplay modal overlay: avoids loading the starting scene, walkboxes, or scene audio until Play or Load is chosen, allows clean custom View replacement, and keeps `pac preview` / `build_default()` booting straight into `PACGameplayView`.
  - Keyword-only public APIs (`*`), zero `hasattr`/`getattr`, and Arcade 3.3.3 `LBWH` / `Camera2D` / `ViewportManager` usage verified against `arcade-guide`.
- **Declarative Overrides & Behavior Suppression:**
  - `main_menu.enabled: false` in `game_config.yaml` declaratively skips the startup menu when using `build_start_view()`.
- **Target Files & Work Packages:**
  - [x] **WP1: Declarative `MainMenuConfig` & View Protocols**
    - Source: `src/pacframework/core/engine/game_config.py`, `src/pacframework/core/engine/__init__.py`, `src/pacframework/presentation/views/protocols.py`
    - Tests: `tests/functional/unit/pacframework/core/engine/test_game_config.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: Default `PACMainMenuView` Implementation & Unit Tests**
    - Source: `src/pacframework/presentation/views/main_menu_view.py`, `src/pacframework/presentation/views/__init__.py`, `src/pacframework/__init__.py`
    - Tests: `tests/functional/unit/pacframework/presentation/views/test_main_menu_view.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: `GameEnvironmentBuilder` Wiring & `demo_game` Integration**
    - Source: `src/pacframework/builder/environment_builder.py`, `demo_game/src/game/main.py`, `demo_game/assets/shared/i18n/{en,de,es,ja}/ui.yaml`
    - Tests: `tests/functional/unit/pacframework/builder/test_environment_builder.py`, `demo_game/tests/test_main.py`
    - Gate: Targeted pytest (framework + `demo_game/tests/test_main.py`) + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP4: E2E Coverage, Use Case, Spec Sync & User Documentation**
    - Docs & Specs: `docs/product/specs/fw/FW-ENGINE-BOOTSTRAP.md`, `docs/product/specs/fw/FW-UI-HUD.md`, `docs/product/usecases/fw/UC-FW-009-ui-hud-modals-and-custom-hooks.md`, `docs/product/usecases/fw/e2e_coverage.yaml`, `docs/user/framework/content-author/project-and-config.md`, `docs/user/framework/game-developer/bootstrap-and-extensibility.md`, `docs/user/framework/game-developer/ui-and-hud.md`
    - Tests: `tests/functional/e2e/pacframework/test_e2e_fw_ui_and_hud.py`
    - Gate: Targeted pytest (`test_e2e_fw_ui_and_hud.py`) + `poetry run python -m tools.ase_compliance e2e-coverage --context fw --only-uncovered` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP5: Compliance, Independent Audit & Full Quality Gate**
    - Verification: `poetry run python run_qa.py` (Full monolithic QA gate) + independent read-only subagent audit -> final atomic commit

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacframework/core/engine/game_config.py` | Source | 433 | +25 | Keep (~458 LOC, green zone) |
  | `src/pacframework/core/engine/__init__.py` | Source | 23 | +2 | Keep (~25 LOC, green zone) |
  | `src/pacframework/presentation/views/protocols.py` | Source | 0 (NEW) | +65 | New cohesive protocol module |
  | `src/pacframework/presentation/views/main_menu_view.py` | Source | 0 (NEW) | +320 | New cohesive view module |
  | `src/pacframework/presentation/views/__init__.py` | Source | 5 | +10 | Keep (~15 LOC, green zone) |
  | `src/pacframework/builder/environment_builder.py` | Source | 396 | +85 | Keep (~481 LOC, green zone) |
  | `src/pacframework/__init__.py` | Source | 18 | +6 | Keep (~24 LOC, green zone) |
  | `demo_game/src/game/main.py` | Source | 80 | +15 | Keep (~95 LOC, green zone) |
  | `tests/functional/unit/pacframework/core/engine/test_game_config.py` | Test | 372 | +45 | Keep (~417 LOC, green zone) |
  | `tests/functional/unit/pacframework/presentation/views/test_main_menu_view.py` | Test | 0 (NEW) | +280 | New mirrored unit test |
  | `tests/functional/unit/pacframework/builder/test_environment_builder.py` | Test | 84 | +110 | Keep (~194 LOC, green zone) |
  | `demo_game/tests/test_main.py` | Test | 93 | +25 | Keep (~118 LOC, green zone) |
  | `tests/functional/e2e/pacframework/test_e2e_fw_ui_and_hud.py` | Test | 92 | +90 | Keep (~182 LOC, green zone) |
- **ADR Reference:** None (follows existing Arcade `View` and `GameEnvironmentBuilder` architecture).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///path/to/guidelines).
*(Note: `on_load_slot` uses a dedicated keyword-only `LoadSlotCallback` protocol `(*, slot_id: str) -> None` to satisfy `CDE-PYT-001` strictly.)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Core Engine Config & View Protocols (WP1)**
  - [MODIFY] [game_config.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/engine/game_config.py) (`MainMenuConfig` + `PACGameConfig.main_menu`)
  - [MODIFY] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/engine/__init__.py) (export `MainMenuConfig`)
  - [NEW] [protocols.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/views/protocols.py) (`MainMenuViewProtocol`, `MainMenuViewFactory`)
- [x] **Component: Default Startup Main Menu View (WP2)**
  - [NEW] [main_menu_view.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/views/main_menu_view.py) (`PACMainMenuView`)
  - [MODIFY] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/views/__init__.py) (export `PACMainMenuView`, `MainMenuViewProtocol`, `MainMenuViewFactory`)
  - [MODIFY] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/__init__.py) (export `PACMainMenuView`, `MainMenuConfig`)
- [x] **Component: Builder Wiring & Demo Game Startup (WP3)**
  - [MODIFY] [environment_builder.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/builder/environment_builder.py) (`with_main_menu_view`, `build_main_menu`, `build_start_view`)
  - [MODIFY] [main.py](file:///c:/ieu/projects/pointAndClick/demo_game/src/game/main.py) (boot into `build_start_view()`, expose `start_view` and `gameplay_view` property)
  - [MODIFY] `demo_game/assets/shared/i18n/{en,de,es,ja}/ui.yaml` (add `ui.menu.play` across all 4 locales)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests (WP1–WP3)**
  - [MODIFY] [test_game_config.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/engine/test_game_config.py) (`test_main_menu_config_defaults_and_overrides`)
  - [NEW] [test_main_menu_view.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/views/test_main_menu_view.py) (`TestPACMainMenuView`)
  - [MODIFY] [test_environment_builder.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/builder/test_environment_builder.py) (`test_build_start_view_and_main_menu_transitions`, `test_with_main_menu_view_custom_factory_replacement`)
  - [MODIFY] [test_main.py](file:///c:/ieu/projects/pointAndClick/demo_game/tests/test_main.py) (verify startup `PACMainMenuView` -> Play -> `PACGameplayView` transition)
- [x] **E2E Tests, Specs & User Docs (WP4)**
  - [MODIFY] [bootstrap_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacframework/support/bootstrap_driver.py) (`boot_start_view`, `click_main_menu_button`, `press_main_menu_key`)
  - [MODIFY] [test_e2e_fw_ui_and_hud.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacframework/test_e2e_fw_ui_and_hud.py) (`UC-FW-009` Scenario C)
  - [MODIFY] [UC-FW-009-ui-hud-modals-and-custom-hooks.md](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/fw/UC-FW-009-ui-hud-modals-and-custom-hooks.md) & [e2e_coverage.yaml](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/fw/e2e_coverage.yaml)
  - [MODIFY] [FW-ENGINE-BOOTSTRAP.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/fw/FW-ENGINE-BOOTSTRAP.md) & [FW-UI-HUD.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/fw/FW-UI-HUD.md) (synced `IMPLEMENTED` / `true`)
  - [MODIFY] `docs/user/framework/` (`project-and-config.md`, `bootstrap-and-extensibility.md`, `ui-and-hud.md`)

### 3. Execution Log / Notes
- **WP1:** Implemented `MainMenuConfig` on `PACGameConfig`, exported it from `pacframework.core.engine`, and added `MainMenuViewProtocol` / `MainMenuViewFactory` in `pacframework.presentation.views.protocols`. Verified 15/15 unit tests in `test_game_config.py` and `--preflight`.
- **WP2:** Implemented `PACMainMenuView` with virtual canvas letterboxing, declarative title/background, Play/Load/Language/Quit buttons, embedded `SaveLoadModalUI` (`LOAD` mode), live language cycling, and keyboard/mouse navigation. Verified `test_main_menu_view.py` and `--preflight`.
- **WP3:** Added `with_main_menu_view`, `build_main_menu`, and `build_start_view` on `GameEnvironmentBuilder`, updated `demo_game` to boot into `PACMainMenuView` with `ui.menu.play` localized across all 4 locales, and verified builder + `demo_game` tests and `--preflight`.
- **WP4:** Added `UC-FW-009` Scenario C E2E test and `BootstrapAppDriver` facade helpers, registered all 6 new constraints in `e2e_coverage.yaml` (0 uncovered items), synced `FW-ENGINE-BOOTSTRAP.md` and `FW-UI-HUD.md` to `IMPLEMENTED`/`true`, and updated user guides under `docs/user/framework/`.
- **WP5 (Independent Audit):** Independent read-only `research` subagent (`2178f88a-d4f2-444e-bdca-e16501b9b0c0`) returned **VERDICT: PASS** confirming 100% Spec Traceability (`F-FW-ENGINE-BOOTSTRAP-001-C-005`, `F-FW-ENGINE-BOOTSTRAP-004-C-004`, `F-FW-UI-HUD-007` + `C-001..004`), guardrails (0 `hasattr`/`getattr`, keyword-only APIs, downward layer flow, `build_default()` invariant), and user documentation accuracy. Also polished `demo_game/src/game/main.py` module docstring per minor audit note.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit & E2E Tests:** `poetry run python run_qa.py` -> All 15/15 checks passed (Framework functional + E2E, Scene Designer E2E, Tools, Scripts, Skills, Demo Game functional + compliance).
- [x] **Static Code Analysis (Linting/Formatting/Types/Compliance):** `poetry run python run_qa.py` -> Ruff, Pyright, ASE Static Compliance, and `DOC-SPC-002` archive drift (`[]`) all passed.

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.52s)
  [PASS]  Ruff Lint Check (Framework) (0.49s)
  [PASS]  Pyright Type Check (Framework) (50.68s)
  [PASS]  ASE Static Compliance Check (59.90s)
  [PASS]  Pytest Functional (Framework) (71.63s)
  [PASS]  Pytest E2E (Scene Designer) (22.24s)
  [PASS]  Pytest E2E (Framework) (15.31s)
  [PASS]  Pytest Tools (57.31s)
  [PASS]  Pytest Repository Scripts (18.02s)
  [PASS]  Pytest Agent Skills (56.74s)
  [PASS]  Ruff Format Check (Demo Game) (0.29s)
  [PASS]  Ruff Lint Check (Demo Game) (0.30s)
  [PASS]  Pyright Type Check (Demo Game) (6.93s)
  [PASS]  Pytest Functional (Demo Game) (17.63s)
  [PASS]  Pytest Compliance (Demo Game) (13.52s)
========================================================================
  All checks passed! (112.30s elapsed)
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 7 user turns / 123 agent steps
- **Phases (Tools & Turns):** Prep: 13 tools (1 user turns) | Impl: 213 tools (6 user turns)
- **Orientation Overhead:** Impl Orient: 88 calls (before first code edit) | Prep Orient: 13 calls
- **Total Tool Invocations:** 226
- **Top Tools:** `edit_file`: 57 (25.2%), `read_file`: 54 (23.9%), `call_mcp_tool`: 44 (19.5%), `run_command`: 35 (15.5%), `update_focus`: 19 (8.4%)
- **Code Churn:** +2057 / -522 lines (Net: +1535, Total: 2579 across 27 files)
- **Read-to-Write Ratio:** 1.30 | **AST-to-View Ratio:** 0.81 | **Targeted Inspection Ratio:** 0.83

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (88 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 Multiple failed commands detected (9 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (9 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- Audited `docs/engineering/lessons_learned.md` for `TASK-334` (no recurring repo-wide friction; noted one-off API details: `arcade.Window.context` is a read-only OpenGL property so subclasses should use `game_context`, and `SaveLoadModalUI.close()` invokes `on_close` directly).


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-334-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

