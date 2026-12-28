---
id: TASK-330
title: Implement Stage 2 Asset Validators and Game-Dev Storyboard and Asset Skills
type: task
status: validating
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-330: Implement Stage 2 Asset Validators and Game-Dev Storyboard and Asset Skills."
tags: [task, feature_implementation]
---

# TASK-330: Implement Stage 2 Asset Validators and Game-Dev Storyboard and Asset Skills

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Specification: [FW-TESTING.md](../../../product/specs/fw/FW-TESTING.md) (`F-FW-TESTING-002-C-006..007`, `F-FW-TESTING-005-C-005..006`)
  - Architecture Blueprint: [game_production_ecosystem.md](../../../product/architecture/game_production_ecosystem.md)
  - Backlog: [game_production_ecosystem_backlog.md](../../../IdeasGathering/game_production_ecosystem_backlog.md) (`B-06a` / `SKL-04`, `B-07a` / `SKL-05`, `B-08a` / `SKL-06`, `SKL-07`)
  - User Playbook: [storyboard-and-cutscenes.md](../../../user/gamedev/storyboard-and-cutscenes.md), [art-bible-and-assets.md](../../../user/gamedev/art-bible-and-assets.md)
  - Domain Rules: [domain_rules.md](../../../domain/domain_rules.md) (`DR-007`)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (`CDE-PYT-018`, `CDE-TST-001`, `CDE-TST-011`, `DOC-SPC-002`, `DOC-SPC-006`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `ca186cae-6a8f-4991-89ec-c6a2a48f0a41`
  - **Implementation Conversation ID:** `20e6f409-9293-4565-a51a-b842ac1fe7ec`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-330-thoughts.md](../../../scratch/TASK-330-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-330-preparation-logs.zip](./TASK-330-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-330-logs.zip](./TASK-330-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-330-retro-logs.zip](./TASK-330-retro-logs.zip) (Optional)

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
Deliver Stage 2 storyboard, cutscene, and asset production tooling as one cohesive package across `pointAndClick` and `pac-demo-project`:
1. Extend `pacframework.testing` (`SPEC-FW-TESTING`) with hard media manifest validators (`Object-Sheet Manifest` pixel-bounds checks and `Sprite-Sheet Manifest` image/grid checks) and `doc/`-gated Stage 2 pre-production validators (`doc/04_storyboard/` ↔ `asset_tracker.md` / `assets/scenes/` 1:1 mirror and LPC character credits verification) so every PAC game project catches broken manifests, out-of-bounds prop crops, zone mismatches, and missing attributions automatically via `pytest -p pacframework.testing.pytest_plugin --pac-game-root=.`.
2. Build and verify the Stage 2 Game-Dev Skills (`scene-storyboarder` / `SKL-04`, `scene-parallax-generator` / `SKL-05` with deterministic Pillow post-processing script, `object-sheet-builder` / `SKL-06` with deterministic Pillow sheet packer) and upgrade the existing `lpc-sprite-builder` (`SKL-07`) inside `C:\ieu\projects\pac-demo-project\.agents\skills/`.

### 2. Functional & Technical Acceptance Criteria
- [x] **Media Manifest Hard Validators (`F-FW-TESTING-002-C-006`, `F-FW-TESTING-002-C-007`):**
  - `validate_object_sheet_manifests` (`DOC-OBJ-001`) discovers all `Object-Sheet Manifest` files under `assets/shared/objects/` and `assets/scenes/**/objects/`, validates schema via `ObjectSheetManifestModel`, verifies backing PNG existence, and verifies via Pillow that every `ObjectRegionModel` `(x, y, width, height)` lies strictly within the backing PNG dimensions.
  - `validate_sprite_manifests` (`DOC-SPR-001`) discovers all `Sprite-Sheet Manifest` files under `assets/shared/sprites/` and `assets/scenes/**/sprites/` (skipping non-manifest build configs such as `*_definition.yaml`), validates schema via `SpriteManifestModel`, verifies backing spritesheet PNG existence, and checks that declared frame grid coordinates fit within the backing PNG dimensions.
  - Both validators are wired into `pytest_plugin.py` and pass cleanly against `demo_game/`.
- [x] **Stage 2 Pre-Production Sync Validators (`F-FW-TESTING-005-C-005`, `F-FW-TESTING-005-C-006`):**
  - `validate_storyboard_bundle_sync` (`PRE-STB-001`) scans non-placeholder `doc/04_storyboard/zones/<zone>/<scene_id>/scene_brief.md` files (when `doc/04_storyboard/zones/` exists), failing if any documented scene is missing from `doc/06_production/asset_tracker.md` (when present) or if a corresponding runtime `Scene Bundle` under `assets/scenes/` resides in a different `<zone>`.
  - `validate_lpc_sprite_credits` (`PRE-LPC-001`) scans `Sprite-Sheet Manifest` files under `assets/` (when `<game_root>/doc/` exists) whose backing PNG is a standard `832x1344` LPC sheet and fails if companion `<stem>_credits.csv` or `<stem>_credits.txt` attribution files are missing or empty.
  - Both validators are wired into `build_preproduction_checks()` and remain silent no-ops when `<game_root>/doc/` is absent.
- [x] **Stage 2 Game-Dev Skills in `pac-demo-project` (`SKL-04`..`SKL-07`):**
  - `scene-storyboarder` (`SKL-04`) provides pre-flight context chaining from `00_concept`..`03_art_bible`, bundled templates (`zone_overview_template.md`, `scene_brief_template.md`, `cutscene_template.md`), and exit-gate checks for `world_map.md` connectivity and Two-Tier Cutscene beat tables.
  - `scene-parallax-generator` (`SKL-05`) provides Dual-Mode (Mode A Prompt-Export default / Mode B optional `image-generator`) 5-block prompt templates plus deterministic `scripts/process_parallax.py` (Pillow crop, nearest-neighbor/crisp resize to target virtual height, L1 100%-opaque verification, and L2/L3/L5 PNG alpha verification, prototyping `CLI-04`).
  - `object-sheet-builder` (`SKL-06`) provides Dual-Mode prop prompt templates plus deterministic `scripts/pack_object_sheet.py` (Pillow tight-trim/padding/shelf-pack of transparent prop PNGs into a composite `Object Sheet` PNG + `ObjectSheetManifestModel`-valid YAML manifest, prototyping `CLI-03`).
  - `lpc-sprite-builder` (`SKL-07`, upgraded in place) adds Phase 1/3 character-sheet context chaining (`doc/01_story/characters/<id>.md` + `style_bible.md` + zone palette), an LPC layer discovery helper command, and `doc/06_production/asset_tracker.md` status sync.
  - `pac-demo-project/.agents/AGENTS.md` and `pac-demo-project/.agents/skills/init-session/SKILL.md` register `SKL-04`..`SKL-07` and Phase 4/5 onboarding checks; `docs/IdeasGathering/game_production_ecosystem_backlog.md` aligns `SKL-07` naming to `lpc-sprite-builder`.
- [x] **Verification & QA:**
  - All new Pillow helper scripts in `pac-demo-project` are smoke-tested on synthetic PNG inputs (without committing temporary artifacts) and produce manifests validated by `validate_object_sheet_manifests`.
  - `poetry run python run_qa.py` passes cleanly in `pointAndClick` (≥90% coverage, 0 Ruff/Pyright/compliance errors), and `poetry run pytest` passes in `pac-demo-project`.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `F-FW-TESTING-002-C-006` | Constraint | `validate_object_sheet_manifests` (`DOC-OBJ-001`) validates Object-Sheet Manifest schema, backing PNG existence, and Pillow pixel region bounds. | [x] | [x] | [x] |
| `F-FW-TESTING-002-C-007` | Constraint | `validate_sprite_manifests` (`DOC-SPR-001`) validates Sprite-Sheet Manifest schema, backing PNG existence, and frame grid bounds (skipping `*_definition.yaml`). | [x] | [x] | [x] |
| `F-FW-TESTING-005-C-005` | Constraint | `validate_storyboard_bundle_sync` (`PRE-STB-001`) validates `doc/04_storyboard/zones/<zone>/<scene_id>/scene_brief.md` against `asset_tracker.md` and runtime `Scene Bundle` zone placement. | [x] | [x] | [x] |
| `F-FW-TESTING-005-C-006` | Constraint | `validate_lpc_sprite_credits` (`PRE-LPC-001`) validates companion `*_credits.csv` and `*_credits.txt` attribution files for `832x1344` LPC sheets in `doc/`-enabled projects. | [x] | [x] | [x] |

- **Data Model Changes:** None. Reuses existing `ObjectSheetManifestModel`, `ObjectRegionModel` (`src/pacframework/rendering/object_sheet.py`), and `SpriteManifestModel` (`src/pacframework/rendering/animation/models.py`).
- **Interface & API Changes:**
  - New module `src/pacframework/testing/validators_media.py` exporting keyword-only public functions:
    - `validate_object_sheet_manifests(*, game_root: Path) -> None`
    - `validate_sprite_manifests(*, game_root: Path) -> None`
  - Extended `src/pacframework/testing/validators_preproduction.py` exporting keyword-only public functions:
    - `validate_storyboard_bundle_sync(*, game_root: Path) -> None`
    - `validate_lpc_sprite_credits(*, game_root: Path) -> None`
  - Re-export all four validators in `src/pacframework/testing/__init__.py` (`__all__`).
  - Register `DOC-OBJ-001` and `DOC-SPR-001` in `PACComplianceFile.collect()` (`src/pacframework/testing/pytest_plugin.py`) and `PRE-STB-001` and `PRE-LPC-001` in `build_preproduction_checks()`.
- **Design Decisions & Patterns:**
  - **Decompose Media Validators (`CDE-PYT-018`):** Place Object-Sheet and Sprite-Sheet validators in a dedicated `src/pacframework/testing/validators_media.py` module rather than growing `pytest_plugin.py` (currently 433 LOC) or `validators_scenes.py`.
  - **Skip Non-Manifest Build Configs:** `validate_sprite_manifests` skips files ending in `_definition.{yaml,yml,json}` (and files lacking `animations`/`spritesheet` keys if they are LPC builder configs) so `demo_game` and standalone projects never trigger false positives on non-runtime definitions.
  - **Lazy Pillow Header Inspection:** Open PNG headers via `PIL.Image.open(path)` inside `with` context managers to check `.size` without decoding full pixel buffers into memory.
  - **Prototype Future CLI Tools Inside Skills (`CLI-03`, `CLI-04`):** Implement `process_parallax.py` and `pack_object_sheet.py` as clean, self-contained, CLI-argument-driven Python scripts under `pac-demo-project/.agents/skills/<skill>/scripts/` so Stage 4 (`B-12a`) can promote them directly into `src/paccli/` with minimal refactoring.
- **Declarative Overrides & Behavior Suppression:** Not applicable (read-only static/content validators and external authoring skills).
- **Target Files & Work Packages:**
  - [x] **WP1: Spec First (`SPEC-FW-TESTING` & `e2e_coverage.yaml`)**
    - Source: `docs/product/specs/fw/FW-TESTING.md`, `docs/product/usecases/fw/e2e_coverage.yaml`
    - Tests: `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-SPC-002` + `e2e-coverage --context fw --only-uncovered`
    - Gate: Spec hashes regenerated & valid -> `git commit`
  - [x] **WP2: Media Manifest Hard Validators (`validators_media.py`) & Pytest Plugin Wiring**
    - Source: `src/pacframework/testing/validators_media.py` (NEW), `src/pacframework/testing/__init__.py`, `src/pacframework/testing/pytest_plugin.py`
    - Tests: `tests/functional/unit/pacframework/testing/test_validators_media.py` (NEW), `tests/functional/unit/pacframework/testing/test_pytest_plugin.py`
    - Gate: `poetry run pytest tests/functional/unit/pacframework/testing/ demo_game/tests/` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: Stage 2 Pre-Production Sync Validators (`validators_preproduction.py`)**
    - Source: `src/pacframework/testing/validators_preproduction.py`, `src/pacframework/testing/__init__.py`
    - Tests: `tests/functional/unit/pacframework/testing/test_validators_preproduction.py`
    - Gate: `poetry run pytest tests/functional/unit/pacframework/testing/` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP4: Stage 2 Game-Dev Skills & Pillow Scripts in `pac-demo-project` (`SKL-04`..`SKL-07`)**
    - Source (`pac-demo-project`):
      - `.agents/skills/scene-storyboarder/SKILL.md` + `resources/{zone_overview_template.md,scene_brief_template.md,cutscene_template.md}` (NEW)
      - `.agents/skills/scene-parallax-generator/SKILL.md` + `resources/parallax_prompt_template.md` + `scripts/process_parallax.py` (NEW)
      - `.agents/skills/object-sheet-builder/SKILL.md` + `resources/prop_prompt_template.md` + `scripts/pack_object_sheet.py` (NEW)
      - `.agents/skills/lpc-sprite-builder/SKILL.md` (UPGRADE)
      - `.agents/AGENTS.md`, `.agents/skills/init-session/SKILL.md` (UPDATE)
    - Source (`pointAndClick`): `docs/IdeasGathering/game_production_ecosystem_backlog.md` (align `SKL-07` naming & mark `B-06a`..`B-08a` done upon completion)
    - Verification: Synthetic PNG smoke tests for `process_parallax.py` and `pack_object_sheet.py` + `poetry run pytest` in `pac-demo-project` -> commit in `pac-demo-project` and `pointAndClick`
  - [x] **WP5: Compliance, Spec Promotion, Independent Audit & Full Quality Gate**
    - Source: `docs/product/specs/fw/FW-TESTING.md` (promote `C-006..007`, `C-005..006` to `IMPLEMENTED` / `Tested: true`), regenerated spec overview/hashes
    - Verification: `poetry run python run_qa.py` (Full monolithic QA gate) + independent read-only subagent audit -> final atomic commit

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :---: | :---: | :--- |
  | `src/pacframework/testing/validators_media.py` | Source (NEW) | 0 | ~180 | Keep (green zone) |
  | `src/pacframework/testing/validators_preproduction.py` | Source | 214 | ~110 | Keep (~325 LOC, green zone) |
  | `src/pacframework/testing/pytest_plugin.py` | Source | 433 | ~15 | Keep (~448 LOC, stays <500 LOC) |
  | `src/pacframework/testing/__init__.py` | Source | 81 | ~10 | Keep (~91 LOC, green zone) |
  | `tests/functional/unit/pacframework/testing/test_validators_media.py` | Test (NEW) | 0 | ~220 | Keep (green zone, mirrors `validators_media.py`) |
  | `tests/functional/unit/pacframework/testing/test_validators_preproduction.py` | Test | 177 | ~130 | Keep (~307 LOC, green zone) |
  | `tests/functional/unit/pacframework/testing/test_pytest_plugin.py` | Test | 459 | ~15 | Keep (~474 LOC, stays <500 LOC) |
- **ADR Reference:** None (extends existing `SPEC-FW-TESTING` validator architecture and `ARC-GAME-PROD-ECOSYSTEM`).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).
*(If deviations were necessary, document them here explicitly with justification)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Media Manifest Hard Validators (`pacframework.testing`)**
  - [NEW] [validators_media.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/testing/validators_media.py)
  - [MODIFY] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/testing/__init__.py)
  - [MODIFY] [pytest_plugin.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/testing/pytest_plugin.py)
- [x] **Component: Stage 2 Pre-Production Sync Validators (`pacframework.testing`)**
  - [MODIFY] [validators_preproduction.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/testing/validators_preproduction.py)
- [x] **Component: Stage 2 Game-Dev Skills & Pillow Scripts (`pac-demo-project` + backlog)**
  - [NEW] `C:\ieu\projects\pac-demo-project\.agents\skills\scene-storyboarder\{SKILL.md,resources/*}`
  - [NEW] `C:\ieu\projects\pac-demo-project\.agents\skills\scene-parallax-generator\{SKILL.md,resources/parallax_prompt_template.md,scripts/process_parallax.py}`
  - [NEW] `C:\ieu\projects\pac-demo-project\.agents\skills\object-sheet-builder\{SKILL.md,resources/prop_prompt_template.md,scripts/pack_object_sheet.py}`
  - [MODIFY] `C:\ieu\projects\pac-demo-project\.agents\skills\lpc-sprite-builder\SKILL.md`, `AGENTS.md`, `init-session\SKILL.md`
  - [MODIFY] [game_production_ecosystem_backlog.md](file:///c:/ieu/projects/pointAndClick/docs/IdeasGathering/game_production_ecosystem_backlog.md)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] [test_validators_media.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/testing/test_validators_media.py)
  - [MODIFY] [test_validators_preproduction.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/testing/test_validators_preproduction.py)
  - [MODIFY] [test_pytest_plugin.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/testing/test_pytest_plugin.py)
- [ ] **Integration & Smoke Tests**
  - [NEW/MODIFY/DELETE] [test_it_filename.py](file:///absolute/path/to/test_it_filename.py)

### 3. Execution Log / Notes
- **WP1:** Moved TASK-330 to `active/` (`IN_PROGRESS`) on branch `feat/task-330-stage-2-asset-validators-and-skills`. Added `validators_media.py` to `FW-TESTING.md` scope/references and registered `F-FW-TESTING-002-C-006..007` and `F-FW-TESTING-005-C-005..006` in `docs/product/usecases/fw/e2e_coverage.yaml`. Verified `DOC-SPC-002` (0 violations) and `e2e-coverage --context fw --only-uncovered` (0 uncovered).
- **WP2:** Implemented `validate_object_sheet_manifests` (`DOC-OBJ-001`) and `validate_sprite_manifests` (`DOC-SPR-001`) in `src/pacframework/testing/validators_media.py`, wired into `PACComplianceFile.collect()` and `__init__.py`, and added unit tests in `test_validators_media.py` and `test_pytest_plugin.py`. Verified 78 unit tests pass + 21 `demo_game` plugin compliance checks pass + `run_qa.py --preflight` pass.
- **WP3:** Implemented `validate_storyboard_bundle_sync` (`PRE-STB-001`) and `validate_lpc_sprite_credits` (`PRE-LPC-001`) in `src/pacframework/testing/validators_preproduction.py`, wired into `build_preproduction_checks()` and `__init__.py`, and added unit tests in `test_validators_preproduction.py` and `test_pytest_plugin.py`. Verified targeted pytest + `run_qa.py --preflight` pass.
- **WP4:** Authored `scene-storyboarder` (`SKL-04`), `scene-parallax-generator` (`SKL-05` + `scripts/process_parallax.py`), `object-sheet-builder` (`SKL-06` + `scripts/pack_object_sheet.py`), upgraded `lpc-sprite-builder` (`SKL-07`), and updated `pac-demo-project/.agents/{AGENTS.md,skills/init-session/SKILL.md}` plus `docs/IdeasGathering/game_production_ecosystem_backlog.md`. Smoke-tested both Pillow scripts on synthetic PNGs (verified `DOC-OBJ-001` pass on packed sheet) and verified `pac-demo-project` pytest passes.
- **WP5 (Audit & Spec Promotion):** Promoted `F-FW-TESTING-002-C-006..007` and `F-FW-TESTING-005-C-005..006` in `FW-TESTING.md` to `IMPLEMENTED` / `Tested: true` (`0` `DOC-SPC-002` drift). Independent read-only `research` subagent audit (`018282f9-50b2-4f85-90e3-f0a70fedf36f`) returned `DEFECTS_FOUND` (1 blocking, 2 medium, 1 minor), all resolved:
  1. Gated `validate_lpc_sprite_credits` (`PRE-LPC-001`) on canonical pre-production directories (`doc/03_art_bible/` or `doc/06_production/`) so legacy `demo_game/doc/` remains a silent no-op.
  2. Updated `process_parallax.py` to center-pad alpha layers (`L2/L3/L5`) and reject narrow opaque `L1` layers instead of horizontally stretching pixel art.
  3. Updated `pack_object_sheet.py` to trim via `img.getchannel("A").getbbox()` so transparent-white `(255,255,255,0)` borders trim cleanly.
  4. Aligned `SKL-05` description in `game_production_ecosystem_backlog.md` to `L1 opaque + L2/L3/L5 transparent PNGs`.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacframework/testing/` + `demo_game` compliance tests + `pac-demo-project` pytest
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```bash
========================================================================
  SUMMARY (95.58s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.32s)
  [PASS]  Ruff Lint Check (Framework) (0.32s)
  [PASS]  Pyright Type Check (Framework) (46.25s)
  [PASS]  ASE Static Compliance Check (47.23s)
  [PASS]  Pytest Functional (Framework) (58.15s)
  [PASS]  Pytest E2E (Scene Designer) (18.44s)
  [PASS]  Pytest E2E (Framework) (16.37s)
  [PASS]  Pytest Tools (49.07s)
  [PASS]  Pytest Repository Scripts (16.19s)
  [PASS]  Pytest Agent Skills (49.36s)
  [PASS]  Ruff Format Check (Demo Game) (0.23s)
  [PASS]  Ruff Lint Check (Demo Game) (0.21s)
  [PASS]  Pyright Type Check (Demo Game) (6.58s)
  [PASS]  Pytest Functional (Demo Game) (15.33s)
  [PASS]  Pytest Compliance (Demo Game) (13.91s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 4 user turns / 67 agent steps
- **Phases (Tools & Turns):** Prep: 14 tools (2 user turns) | Impl: 133 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 44 calls (before first code edit) | Prep Orient: 14 calls
- **Total Tool Invocations:** 147
- **Top Tools:** `read_file`: 35 (23.8%), `edit_file`: 30 (20.4%), `run_command`: 24 (16.3%), `call_mcp_tool`: 19 (12.9%), `write_file`: 12 (8.2%)
- **Code Churn:** +1841 / -286 lines (Net: +1555, Total: 2127 across 24 files)
- **Read-to-Write Ratio:** 1.00 | **AST-to-View Ratio:** 0.54 | **Targeted Inspection Ratio:** 0.57

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (44 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 Frequent file re-editing detected (3 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- Gate new `doc/`-scoped pre-production validators on canonical pre-production subdirectories (`doc/00_concept/`, `doc/03_art_bible/`, `doc/06_production/`, etc.) rather than bare `doc/` existence so legacy `demo_game/doc/` remains a silent no-op.
- When trimming RGBA sprite/prop PNGs with Pillow, use `img.getchannel("A").getbbox()` instead of `img.getbbox()` so transparent-white `(255, 255, 255, 0)` margins are trimmed accurately.
- The mandatory pre-QA independent `research` subagent audit (`HRN-TSK-001`) caught all 4 defects prior to running `run_qa.py`, enabling a clean 15/15 first-pass full QA run.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-330-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

