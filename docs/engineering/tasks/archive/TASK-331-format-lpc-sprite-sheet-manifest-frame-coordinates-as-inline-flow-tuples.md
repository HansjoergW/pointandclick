---
id: TASK-331
title: Format LPC Sprite-Sheet Manifest Frame Coordinates as Inline Flow Tuples
type: task
status: validating
task_type: BUG_FIX
description: "Task TASK-331: Format LPC Sprite-Sheet Manifest Frame Coordinates as Inline Flow Tuples."
tags: [task, bug_fix]
---

# TASK-331: Format LPC Sprite-Sheet Manifest Frame Coordinates as Inline Flow Tuples

## metadata
- **Status:** COMPLETED
- **Task Type:** BUG_FIX
- **References:**
  - Specification: [FW-CLI.md](../../../product/specs/fw/FW-CLI.md) (`F-FW-CLI-004-C-003`), [FW-LPC-CLI.md](../../../product/specs/fw/FW-LPC-CLI.md) (`F-FW-LPC-CLI-001-C-005`), [DSN-LPC-SPRITE-CREATOR.md](../../../product/specs/dsn/DSN-LPC-SPRITE-CREATOR.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (`CDE-PYT-018`, `CDE-TST-001`, `CDE-TST-011`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `20e6f409-9293-4565-a51a-b842ac1fe7ec`
  - **Implementation Conversation ID:** `8f29612f-37e2-43c8-9ce3-fea28c9edc73`
  - **Retrospective Conversation ID:** `8f29612f-37e2-43c8-9ce3-fea28c9edc73`
  - **Design & Thought Log:** [TASK-331-thoughts.md](../../../scratch/TASK-331-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-331-preparation-logs.zip](./TASK-331-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-331-logs.zip](./TASK-331-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-331-retro-logs.zip](./TASK-331-retro-logs.zip) (Optional)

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
Fix YAML serialization of LPC `Sprite-Sheet Manifest` files (`pac sprite build`, `pac lpc setup`, and `pacdesigner`'s `pac lpc-creator` exporter) so that 2-element `[col, row]` frame coordinates are emitted as compact inline YAML flow sequences (`- [0, 8]`) matching `demo_game/assets/shared/sprites/player/player.yaml` instead of verbose nested block lists (`- - 0` / `  - 8`).

### 2. Functional & Technical Acceptance Criteria
- [x] `dump_sprite_manifest_yaml(*, manifest_data: Mapping[str, Any]) -> str` serializes 2-element integer `[col, row]` frame coordinate pairs as inline YAML flow sequences (`- [0, 8]`) while preserving block style for top-level keys, `frame_size`, `animations`, and `frames` list items, and round-trips identically through `yaml.safe_load` / `SpriteManifestModel.model_validate`.
- [x] `pac sprite build` (`src/paccli/commands/sprite.py`) emits companion `<character_id>.yaml` manifests with inline `[col, row]` frame pairs (e.g. `- [0, 8]`, not `- - 0`).
- [x] `pac lpc setup` (`src/paccli/commands/lpc_setup.py`) emits example character `<character_id>.yaml` manifests with inline `[col, row]` frame pairs.
- [x] `pacdesigner`'s LPC Sprite Creator exporter (`src/pacdesigner/sprite_creator/exporter.py`) emits `<character_id>.yaml` manifests with inline `[col, row]` frame pairs.
- [x] Existing manifest loading (`ManifestSpriteSheet`, `validate_sprite_manifests`) and full QA suite (`poetry run python run_qa.py`) pass cleanly with ≥90% coverage.

### 3. Architecture & Design Specification (The "Design-Freeze")
<!-- 
Architecture and design decisions must be clarified during the review phase. 
This prevents the agent or developer from making ad-hoc structural decisions during implementation.
If a decision affects the global architecture, write an ADR first or update the global Guidelines.
-->
#### Bug Reproduction & Root Cause
- **Observed Behavior:** Running `pac sprite build`, `pac lpc setup`, or `pac lpc-creator` exports `Sprite-Sheet Manifest` YAML with multi-line nested block lists for `[col, row]` frame coordinates (`frames:\n- - 0\n  - 8`), making generated manifests verbose and hard to read/edit.
- **Expected Behavior:** Frame coordinate pairs are serialized as inline YAML flow sequences (`frames:\n- [0, 8]`) while keeping top-level sections and `animations:` mappings in readable block style.
- **Root Cause Hypothesis:** `src/paccli/commands/sprite.py`, `src/paccli/commands/lpc_setup.py`, and `src/pacdesigner/sprite_creator/exporter.py` all call default `yaml.safe_dump(..., sort_keys=False)` without a custom `SafeDumper` flow-sequence representer (unlike `src/pacdesigner/state/scene_io.py`'s `CustomYamlDumper`).

- **Data Model Changes:** None (`SpriteManifestModel` and `AnimationConfigModel` remain unchanged; `[col, row]` coordinates remain standard YAML sequences when parsed).
- **Interface & API Changes:**
  - Add keyword-only helper `dump_sprite_manifest_yaml(*, manifest_data: Mapping[str, Any]) -> str` in `src/pacframework/rendering/animation/models.py` and re-export in `src/pacframework/rendering/animation/__init__.py`.
  - Wire `dump_sprite_manifest_yaml(manifest_data=...)` into:
    - `src/paccli/commands/sprite.py` (`build_cmd`)
    - `src/paccli/commands/lpc_setup.py` (`generate_example_spritesheets`)
    - `src/pacdesigner/sprite_creator/exporter.py` (`export_sprite`)
- **Design Decisions & Patterns:**
  - Define a lightweight private `_SpriteManifestYamlDumper(yaml.SafeDumper)` subclass in `src/pacframework/rendering/animation/models.py` with a representer for 2-element integer coordinate pairs (via a private `_InlineFrameCoord(list)` wrapper or conditional `list` representer that emits `flow_style=True` exclusively for 2-element `int` lists `[col, row]` and `flow_style=False` for outer lists).
  - Keeping the helper in `pacframework.rendering.animation.models` preserves strict downward layer dependencies (`paccli` and `pacdesigner` both already depend on `pacframework.rendering.animation`).
- **Declarative Overrides & Behavior Suppression:** Not applicable.
- **Target Files & Work Packages:**
  - [x] **WP1: Bug Reproduction & Regression Tests (`DOC-TSK-005`)**
    - Source: None
    - Tests: `tests/functional/unit/paccli/commands/test_sprite.py`, `tests/functional/unit/paccli/commands/test_lpc_setup.py`, `tests/functional/unit/pacdesigner/sprite_creator/test_exporter.py`
    - Gate: Run targeted pytest confirming the new inline `[0, 8]` formatting assertions **fail** against current `yaml.safe_dump` output -> `git commit`
  - [x] **WP2: Implement `dump_sprite_manifest_yaml` & Wire All Three Exporters**
    - Source: `src/pacframework/rendering/animation/models.py`, `src/pacframework/rendering/animation/__init__.py`, `src/paccli/commands/sprite.py`, `src/paccli/commands/lpc_setup.py`, `src/pacdesigner/sprite_creator/exporter.py`
    - Tests: `tests/functional/unit/pacframework/rendering/animation/test_models.py`, `tests/functional/unit/paccli/commands/test_sprite.py`, `tests/functional/unit/paccli/commands/test_lpc_setup.py`, `tests/functional/unit/pacdesigner/sprite_creator/test_exporter.py`
    - Gate: Targeted pytest passes + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: Compliance & Full Quality Gate**
    - Verification: `poetry run python run_qa.py` (Full monolithic QA gate) -> final atomic commit
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :---: | :---: | :--- |
  | `src/pacframework/rendering/animation/models.py` | Source | 37 | ~40 | Keep (~77 LOC, green zone) |
  | `src/pacframework/rendering/animation/__init__.py` | Source | 13 | ~2 | Keep (~15 LOC, green zone) |
  | `src/paccli/commands/sprite.py` | Source | 155 | ~2 | Keep (~157 LOC, green zone) |
  | `src/paccli/commands/lpc_setup.py` | Source | 398 | ~2 | Keep (~400 LOC, green zone) |
  | `src/pacdesigner/sprite_creator/exporter.py` | Source | 191 | ~2 | Keep (~193 LOC, green zone) |
  | `tests/functional/unit/pacframework/rendering/animation/test_models.py` | Test | 50 | ~35 | Keep (~85 LOC, green zone) |
  | `tests/functional/unit/paccli/commands/test_sprite.py` | Test | 147 | ~20 | Keep (~167 LOC, green zone) |
  | `tests/functional/unit/paccli/commands/test_lpc_setup.py` | Test | 291 | ~15 | Keep (~306 LOC, green zone) |
  | `tests/functional/unit/pacdesigner/sprite_creator/test_exporter.py` | Test | 89 | ~15 | Keep (~104 LOC, green zone) |
- **ADR Reference:** None (standard PyYAML `SafeDumper` formatting pattern already established in `src/pacdesigner/state/scene_io.py`).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](../../guidelines/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Framework Animation Manifest Serialization**
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/animation/models.py) — Added `_SpriteManifestYamlDumper`, `_represent_manifest_list`, and `dump_sprite_manifest_yaml(*, manifest_data: Mapping[str, Any]) -> str`.
  - [MODIFY] [`__init__.py`](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/animation/__init__.py) — Re-exported `dump_sprite_manifest_yaml`.
- [x] **Component: CLI & Designer LPC Exporters**
  - [MODIFY] [sprite.py](file:///c:/ieu/projects/pointAndClick/src/paccli/commands/sprite.py) — Wired `dump_sprite_manifest_yaml` into `build_cmd`.
  - [MODIFY] [lpc_setup.py](file:///c:/ieu/projects/pointAndClick/src/paccli/commands/lpc_setup.py) — Wired `dump_sprite_manifest_yaml` into `generate_example_spritesheets`.
  - [MODIFY] [exporter.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/sprite_creator/exporter.py) — Wired `dump_sprite_manifest_yaml` into `export_sprite`.

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_models.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/rendering/animation/test_models.py) — Added `test_dump_sprite_manifest_yaml_formats_inline_coord_pairs_and_round_trips`.
  - [MODIFY] [test_sprite.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/paccli/commands/test_sprite.py) — Assert inline `- [0, 8]` flow tuple formatting and absence of `- - 0` block lists in `test_sprite_build_command`.
  - [MODIFY] [test_lpc_setup.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/paccli/commands/test_lpc_setup.py) — Assert inline `- [0, 8]` flow tuple formatting in `test_generate_example_spritesheets_and_missing_layer_error`.
  - [MODIFY] [test_exporter.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/sprite_creator/test_exporter.py) — Assert inline `- [0, 8]` flow tuple formatting in `test_export_sprite_writes_yaml_and_invokes_builder`.

### 3. Execution Log / Notes
- **WP1:** Added inline flow-tuple reproduction assertions to all three exporter unit test suites (`test_sprite.py`, `test_lpc_setup.py`, `test_exporter.py`). Targeted pytest confirmed all 3 tests fail against current `yaml.safe_dump` output (`- - 0\n  - 8` instead of `- [0, 8]`).
- **WP2:** Implemented `dump_sprite_manifest_yaml` in `pacframework.rendering.animation.models`, re-exported it, wired all three exporters (`sprite.py`, `lpc_setup.py`, `exporter.py`), added unit test in `test_models.py`, and synced docstring audit cache. Targeted pytest (23 passed) and `run_qa.py --preflight` passed.
- **WP3:** Executed full `poetry run python run_qa.py` quality gate — all 15 checks passed cleanly (115.23s).

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** Targeted exporter & model tests (`23 passed`) and full pytest suites -> `poetry run python run_qa.py`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py` (Ruff Format/Lint, Pyright, ASE Static Compliance)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Reproduction test confirmed failing before fix and passing after fix

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (115.23s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.33s)
  [PASS]  Ruff Lint Check (Framework) (0.33s)
  [PASS]  Pyright Type Check (Framework) (49.82s)
  [PASS]  ASE Static Compliance Check (53.81s)
  [PASS]  Pytest Functional (Framework) (73.76s)
  [PASS]  Pytest E2E (Scene Designer) (24.20s)
  [PASS]  Pytest E2E (Framework) (14.02s)
  [PASS]  Pytest Tools (74.63s)
  [PASS]  Pytest Repository Scripts (21.13s)
  [PASS]  Pytest Agent Skills (82.42s)
  [PASS]  Ruff Format Check (Demo Game) (0.25s)
  [PASS]  Ruff Lint Check (Demo Game) (0.24s)
  [PASS]  Pyright Type Check (Demo Game) (9.03s)
  [PASS]  Pytest Functional (Demo Game) (22.74s)
  [PASS]  Pytest Compliance (Demo Game) (14.71s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 4 user turns / 32 agent steps
- **Phases (Tools & Turns):** Prep: 13 tools (2 user turns) | Impl: 61 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 18 calls (before first code edit) | Prep Orient: 13 calls
- **Total Tool Invocations:** 74
- **Top Tools:** `read_file`: 23 (31.1%), `edit_file`: 16 (21.6%), `run_command`: 11 (14.9%), `call_mcp_tool`: 10 (13.5%), `update_focus`: 7 (9.5%)
- **Code Churn:** +243 / -115 lines (Net: +128, Total: 358 across 10 files)
- **Read-to-Write Ratio:** 2.80 | **AST-to-View Ratio:** 0.43 | **Targeted Inspection Ratio:** 0.48

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (18 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.

### 4. Actionable Lessons Learned for Repository
- Audited `docs/engineering/lessons_learned.md` for `TASK-331`: clean TDD bug-fix execution across WP1–WP3 with zero new operational pitfalls. Reused the existing `# ruff: ignore[too-many-positional-arguments]` convention for PyYAML `SafeDumper.add_representer` callbacks.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-331-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

