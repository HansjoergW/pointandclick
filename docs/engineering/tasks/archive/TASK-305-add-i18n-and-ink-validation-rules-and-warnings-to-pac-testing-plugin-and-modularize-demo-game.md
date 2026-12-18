---
id: TASK-305
title: Add i18n and Ink Validation Rules and Warnings to PAC Testing Plugin and Modularize Demo Game
type: task
status: active
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-305: Add i18n and Ink Validation Rules and Warnings to PAC Testing Plugin and Modularize Demo Game."
tags: [task, feature_implementation]
---

# TASK-305: Add i18n and Ink Validation Rules and Warnings to PAC Testing Plugin and Modularize Demo Game

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Specifications: [FW-I18N.md](../../../product/specs/fw/FW-I18N.md), [FW-NARRATIVE-CUTSCENES.md](../../../product/specs/fw/FW-NARRATIVE-CUTSCENES.md)
  - Active Guidelines: [code.md](../../guidelines/code.md), [tests.md](../../guidelines/tests.md), [game.md](../../guidelines/game.md)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `7dad19a2-5d0c-4b92-82fb-187c21ae958c`
  - **Implementation Conversation ID:** `7dad19a2-5d0c-4b92-82fb-187c21ae958c`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-305-thoughts.md](../../../scratch/TASK-305-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-305-preparation-logs.zip](./TASK-305-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-305-logs.zip](./TASK-305-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-305-retro-logs.zip](./TASK-305-retro-logs.zip) (Optional)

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
Extend the zero-boilerplate game testing suite under `src/pacframework/testing/` (`validators_i18n.py`, `validators_story.py`, and `pytest_plugin.py`) with concrete default checks covering both **hard rules** (failing tests on broken i18n/Ink contracts) and **advisory warnings** (emitting structured pytest warnings for maintainability/hygiene smells without blocking builds):
- **Hard Rules (Fail Test):** Duplicate i18n keys across YAML/JSON files within a language; referential integrity ensuring all i18n keys referenced in scenes, `items.yaml`, and `.ink` story outputs exist in the default catalog; compiled Ink story freshness (`main_story.json` up to date with `.ink` sources); non-empty translation values and `{placeholder}` parity across languages.
- **Warnings (Advisory Only):** Modularity/file-size threshold advisories for `.ink` and i18n YAML files; orphan/unused i18n keys; unreferenced Ink knots; key-to-file namespace alignment; and identical-to-default translation advisories.

Subsequently, refactor `demo_game/` to adopt the modular authoring layout — splitting `main_story.ink` into per-scene `.ink` modules via Ink `INCLUDE` directives (`common/fallbacks.ink`, `scenes/street.ink`, `scenes/alley.ink`, `scenes/inside.ink`) and splitting `dialogues/main_story.yaml` into per-scene `dialogues/<scene>.yaml` + `dialogues/common.yaml` catalogs across all languages — so `demo_game` passes all new default checks cleanly.

### 2. Functional & Technical Acceptance Criteria
- [x] **Hard Rule — Duplicate i18n Keys (`I18N-DUP-001`):** `validate_i18n_no_duplicate_keys` fails with `AssertionError` listing exact conflicting keys and file paths when two YAML/JSON files within the same language directory define the same flattened key.
- [x] **Hard Rule — Non-Empty Values & Placeholder Parity (`I18N-VAL-001`):** `validate_i18n_values_and_placeholders` fails with `AssertionError` if any translation value is empty/whitespace-only or `None`, or if any target language's `{placeholder}` token set diverges from the default language.
- [x] **Hard Rule — i18n Key Referential Integrity (`I18N-REF-001`):** `validate_i18n_key_references` fails with `AssertionError` if any i18n key referenced by scene definitions (`hotspot.name`, `hotspot.actions.look`, cutscene `start_dialog` non-`ink:` keys), `items.yaml` (`name`, `description`), or Ink dialogue outputs is missing from the default language catalog.
- [x] **Hard Rule — Compiled Ink Story Freshness (`CDE-INK-003-C-03`):** `validate_ink_story_freshness` resolves `main_story.ink` and all recursively `INCLUDE`d `.ink` files and fails with `AssertionError` if any `.ink` source file has a newer modification timestamp than `main_story.json`.
- [x] **Advisory Warnings (`PACContentAdvisoryWarning`):** Dedicated warning subclass `PACContentAdvisoryWarning(UserWarning)` is emitted via `warnings.warn(...)` (never failing the test by default, promotable via `-W error::pacframework.testing.PACContentAdvisoryWarning`) for:
  - `.ink` or i18n `.yaml` files exceeding the configurable line threshold (default `300` lines),
  - orphan/unused i18n keys in the default catalog (excluding configurable prefixes such as `ui.`),
  - unreferenced Ink knots not reachable from scenes, `game_config.yaml` (`fallback_use_item_payload`), or internal Ink diverts,
  - key-to-file namespace mismatches (e.g. `dialogue.<scope>.*` placed in `dialogues/<other>.yaml` or `scene.<scope>.*` in `scenes/<other>.yaml`),
  - target-language strings identical to the default language (for values with length `>= 4`).
- [x] **Zero-Boilerplate Pytest Plugin Integration:** `PACComplianceFile` in `src/pacframework/testing/pytest_plugin.py` automatically collects and executes all 4 new hard rules and 5 advisory checks for any PAC game project without extra game-side test boilerplate.
- [x] **`demo_game` Modularization:** `demo_game/assets/story/main_story.ink` is refactored into `main_story.ink` (global `VAR`s + `INCLUDE`s) + `common/fallbacks.ink`, `scenes/street.ink`, `scenes/alley.ink`, `scenes/inside.ink`, and recompiled to `main_story.json` via `localtools/inklecate/inklecate.exe`.
- [x] **`demo_game` i18n Split & Key Namespacing:** Across all 4 languages (`de`, `en`, `es`, `ja`), `dialogues/main_story.yaml` is split into `dialogues/common.yaml`, `dialogues/street.yaml`, and `dialogues/alley.yaml` with scene-scoped dialogue keys (`dialogue.street.*`, `dialogue.alley.*`, `dialogue.common.*`), and all `demo_game` tests (including the new plugin hard rules and advisories) pass with zero errors and zero `PACContentAdvisoryWarning`s.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `F-FW-I18N-004` | Feature | Automated translation completeness, duplicate-key, value/placeholder, and reference validation + content advisories | [x] | [x] | [x] |
| `F-FW-NARRATIVE-CUTSCENES-001` | Feature | Ink story loading, knot evaluation, compiled freshness check, and modular `INCLUDE` source graph | [x] | [x] | [x] |

- **Data Model Changes:** None (purely validation utilities in `pacframework.testing` and content/data layout refactoring in `demo_game/assets/`).
- **Interface & API Changes:**
  - `src/pacframework/testing/validators_i18n.py`:
    - `validate_i18n_no_duplicate_keys(*, i18n_dir: Path, default_language: str = "en") -> None`
    - `validate_i18n_values_and_placeholders(*, i18n_dir: Path, default_language: str = "en") -> None`
    - `validate_i18n_key_references(*, i18n_dir: Path, default_language: str = "en", scenes_dir: Path | None = None, items_path: Path | None = None, story_ink_path: Path | None = None, story_json_path: Path | None = None) -> None`
  - `src/pacframework/testing/validators_story.py`:
    - `collect_ink_source_files(*, root_ink_path: Path) -> list[Path]`
    - `validate_ink_story_freshness(*, story_json_path: Path, root_ink_path: Path | None = None) -> None`
    - `extract_ink_dialogue_keys(*, story_ink_path: Path | None = None, story_json_path: Path | None = None) -> set[str]`
  - `src/pacframework/testing/validators_advisories.py` *(NEW)*:
    - `class PACContentAdvisoryWarning(UserWarning)`
    - `check_content_file_size_advisories(*, i18n_dir: Path | None = None, story_ink_path: Path | None = None, max_lines: int = 300) -> list[str]`
    - `check_orphan_i18n_keys(*, i18n_dir: Path, default_language: str = "en", scenes_dir: Path | None = None, items_path: Path | None = None, story_ink_path: Path | None = None, story_json_path: Path | None = None, ignored_prefixes: tuple[str, ...] = ("ui.",)) -> list[str]`
    - `check_unreferenced_ink_knots(*, story_json_path: Path, scenes_dir: Path | None = None, story_ink_path: Path | None = None, extra_referenced_knots: set[str] | None = None) -> list[str]`
    - `check_i18n_key_namespace_alignment(*, i18n_dir: Path, default_language: str = "en") -> list[str]`
    - `check_identical_to_default_translations(*, i18n_dir: Path, default_language: str = "en", min_length: int = 4) -> list[str]`
  - `src/pacframework/testing/__init__.py`: Re-export `PACContentAdvisoryWarning` and all new validator/advisory functions.
  - `src/pacframework/testing/pytest_plugin.py`: Decompose `PACComplianceFile._collect_config_items(...)` into `_collect_i18n_items(...)`, `_collect_story_items(...)`, and `_collect_advisory_items(...)` to register all new hard-rule and advisory `PACComplianceItem` entries cleanly.
- **Design Decisions & Patterns:**
  - **Layer Compliance (`ARC-LAY`):** All validation helpers reside in `src/pacframework/testing/` (infrastructure/testing layer) with zero imports from `demo_game/` or `presentation/`.
  - **Recursive `INCLUDE` Traversal:** `collect_ink_source_files` parses `INCLUDE <relative_path>` directives recursively with cycle protection (`visited: set[Path]`), enabling accurate freshness checks, dialogue-key extraction, and file-size advisories on modular Ink projects.
  - **Warning Subclassing:** All advisory checks return `list[str]` findings (for easy unit testing) AND emit `warnings.warn(msg, PACContentAdvisoryWarning, stacklevel=2)` when findings are non-empty, allowing pytest to surface advisories cleanly without breaking builds.
  - **Keyword-Only Policy:** Every new public function enforces keyword-only parameters (`*`).
- **Declarative Overrides & Behavior Suppression:** Not applicable (no runtime gameplay behavior suppressed; pytest `-W` flags provide standard declarative warning control).
- **Target Files & Work Packages:**
  - [x] **WP1: Hard i18n & Ink Story Validators**
    - Source: `src/pacframework/testing/validators_i18n.py`, `src/pacframework/testing/validators_story.py`
    - Tests: `tests/functional/unit/pacframework/testing/test_validators_i18n.py`, `tests/functional/unit/pacframework/testing/test_validators_story.py`
    - Gate: `poetry run pytest tests/functional/unit/pacframework/testing/test_validators_i18n.py tests/functional/unit/pacframework/testing/test_validators_story.py` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: Advisory Content Validators & Warning Type**
    - Source: `src/pacframework/testing/validators_advisories.py` (NEW), `src/pacframework/testing/__init__.py`
    - Tests: `tests/functional/unit/pacframework/testing/test_validators_advisories.py` (NEW)
    - Gate: `poetry run pytest tests/functional/unit/pacframework/testing/test_validators_advisories.py` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: Pytest Plugin Auto-Discovery Integration**
    - Source: `src/pacframework/testing/pytest_plugin.py`
    - Tests: `tests/functional/unit/pacframework/testing/test_pytest_plugin.py`
    - Gate: `poetry run pytest tests/functional/unit/pacframework/testing/test_pytest_plugin.py` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP4: `demo_game` Ink & i18n Modularization & Verification**
    - Assets/Content: `demo_game/assets/story/main_story.ink`, `demo_game/assets/story/common/fallbacks.ink`, `demo_game/assets/story/scenes/{street,alley,inside}.ink`, `demo_game/assets/story/main_story.json` (recompiled via `localtools/inklecate/inklecate.exe`), `demo_game/assets/data/i18n/{de,en,es,ja}/dialogues/{common,street,alley}.yaml` (replacing `dialogues/main_story.yaml`)
    - Tests: `demo_game/tests/` (verify zero failures and zero `PACContentAdvisoryWarning`s; update any tests asserting old flat dialogue keys if present)
    - Gate: `poetry run pytest demo_game/tests/ -W error::pacframework.testing.PACContentAdvisoryWarning` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP5: Compliance, Independent Audit & Full Quality Gate**
    - Verification: Sync `docs/product/specs/fw/FW-I18N.md` & `docs/product/specs/fw/FW-NARRATIVE-CUTSCENES.md` if applicable, run `poetry run python run_qa.py` (full monolithic QA gate), execute independent read-only subagent audit -> final atomic commit
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :---: | :---: | :--- |
  | `src/pacframework/testing/validators_i18n.py` | Source | 126 | +150 | Keep (~276 LOC, green zone) |
  | `src/pacframework/testing/validators_story.py` | Source | 157 | +110 | Keep (~267 LOC, green zone) |
  | `src/pacframework/testing/validators_advisories.py` | Source (NEW) | 0 | +230 | New cohesive module (~230 LOC, green zone) |
  | `src/pacframework/testing/pytest_plugin.py` | Source | 359 | +110 | Keep (~469 LOC, green zone; decompose collector helpers) |
  | `src/pacframework/testing/__init__.py` | Source | 47 | +25 | Keep (~72 LOC, green zone) |
  | `tests/functional/unit/pacframework/testing/test_validators_i18n.py` | Test | 110 | +140 | Keep (~250 LOC, green zone) |
  | `tests/functional/unit/pacframework/testing/test_validators_story.py` | Test | 109 | +110 | Keep (~219 LOC, green zone) |
  | `tests/functional/unit/pacframework/testing/test_validators_advisories.py` | Test (NEW) | 0 | +220 | New mirrored test module (~220 LOC, green zone) |
  | `tests/functional/unit/pacframework/testing/test_pytest_plugin.py` | Test | 385 | +95 | Keep (~480 LOC, green zone; split advisory plugin tests if >500 LOC) |
- **ADR Reference:** None required (extends existing `pacframework.testing` plugin architecture and standard Ink `INCLUDE` / recursive i18n loading).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](../../guidelines/code.md).
*(If deviations were necessary, document them here explicitly with justification)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: `pacframework.testing` Hard Validators (WP1)**
  - [MODIFY] [validators_i18n.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/testing/validators_i18n.py) — Added `validate_i18n_no_duplicate_keys`, `validate_i18n_values_and_placeholders`, `collect_referenced_i18n_keys`, `validate_i18n_key_references`.
  - [MODIFY] [validators_story.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/testing/validators_story.py) — Added `collect_ink_source_files`, `validate_ink_story_freshness`, `extract_ink_dialogue_keys`.
- [x] **Component: `pacframework.testing` Advisory Validators (WP2)**
  - [NEW] [validators_advisories.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/testing/validators_advisories.py) — Added `PACContentAdvisoryWarning` and 5 advisory check functions.
  - [MODIFY] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/testing/__init__.py) — Re-exported all new hard and advisory validators + `PACContentAdvisoryWarning`.
- [x] **Component: `pacframework.testing` Pytest Plugin (WP3)**
  - [MODIFY] [pytest_plugin.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/testing/pytest_plugin.py) — Decomposed `PACComplianceFile` collectors (`_collect_i18n_items`, `_collect_story_items`, `_collect_advisory_items`) and wired all 4 hard rules + 5 advisory checks.
- [x] **Component: `demo_game` Modular Ink & i18n Assets (WP4)**
  - [MODIFY] [main_story.ink](file:///c:/ieu/projects/pointAndClick/demo_game/assets/story/main_story.ink) + [NEW] `common/fallbacks.ink`, `scenes/{street,alley,inside}.ink` + recompiled [main_story.json](file:///c:/ieu/projects/pointAndClick/demo_game/assets/story/main_story.json).
  - [NEW/DELETE] Split `dialogues/main_story.yaml` into `dialogues/{common,street,alley}.yaml` across `de`, `en`, `es`, `ja` with scene-scoped dialogue keys; removed unused orphan key `dialogue.npc.old_man`.
  - [MODIFY/NEW] Localized missing `scene.street.hotspot.exit_wide_street.name` and `room_wide_street.yaml` hotspots (`scenes/wide_street.yaml` across `de`, `en`, `es`, `ja`).

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_validators_i18n.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/testing/test_validators_i18n.py)
  - [MODIFY] [test_validators_story.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/testing/test_validators_story.py)
  - [NEW] [test_validators_advisories.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/testing/test_validators_advisories.py)
  - [MODIFY] [test_pytest_plugin.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/testing/test_pytest_plugin.py)

### 3. Execution Log / Notes
- **WP1 (`0118a786`):** Implemented hard i18n and Ink story validators (`validate_i18n_no_duplicate_keys`, `validate_i18n_values_and_placeholders`, `validate_i18n_key_references`, `collect_ink_source_files`, `validate_ink_story_freshness`, `extract_ink_dialogue_keys`) + 13 unit tests; `--preflight` passed.
- **WP2 (`7cb55ffb`):** Implemented `validators_advisories.py` with `PACContentAdvisoryWarning(UserWarning)` and 5 advisory checks + 5 unit tests; `--preflight` passed.
- **WP3 (`fa53c9aa`):** Wired all 4 hard rules and 5 advisory checks into `PACComplianceFile` in `pytest_plugin.py`; 11 plugin tests + `--preflight` passed.
- **WP4 (`5d60b61f`):** Modularized `demo_game` Ink (`INCLUDE` per scene, recompiled via `inklecate.exe`) and i18n (`dialogues/{common,street,alley}.yaml` + `scenes/wide_street.yaml`). The new `I18N-REF-001` rule caught 5 pre-existing missing/hardcoded keys in `room_street.yaml` and `room_wide_street.yaml`, all fixed.
- **WP5 (Independent Read-Only Audit & Final QA):** Independent `research` subagent (`23cf9cbe-8e08-4bae-adb7-3b88a47b3e8f`) verified guardrails (keyword-only args, no `hasattr`/`getattr`, layer boundaries, 1:1 test mirroring, LOC `< 500`) and identified 3 actionable edge cases: (1) `sequential` composite cutscene step recursion in `validators_i18n.py` and `validators_advisories.py`, (2) stripping `//` comments before matching diverts in `_collect_ink_internal_diverts`, and (3) excluding universal UI cognates (`_DEFAULT_IGNORED_COGNATES`) in `check_identical_to_default_translations` so `[de] ui.menu.pause == 'Pause'` does not fail `-W error::pacframework.testing.PACContentAdvisoryWarning`. All 3 resolved and verified: `tests/functional/unit/pacframework/testing/` (`52/52` passed) and `demo_game/tests/ -W error::pacframework.testing.PACContentAdvisoryWarning` (`32/32` passed, 0 advisory warnings).

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacframework/testing/ -q` (`52 passed`) & `poetry run pytest demo_game/tests/ -W error::pacframework.testing.PACContentAdvisoryWarning -q` (`32 passed`, 0 `PACContentAdvisoryWarning`)
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py` (15/15 checks passed)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```bash
poetry run python run_qa.py -> All 15 checks passed (Ruff Format/Lint, Pyright, ASE Static Compliance, Pytest Functional/E2E/Tools/Scripts/Skills, Demo Game Functional & Compliance)
poetry run pytest demo_game/tests/ -W error::pacframework.testing.PACContentAdvisoryWarning -q -> 32 passed
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 9 user turns / 93 agent steps
- **Phases (Tools & Turns):** Prep: 57 tools (7 user turns) | Impl: 114 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 10 calls (before first code edit) | Prep Orient: 57 calls
- **Total Tool Invocations:** 171
- **Top Tools:** `read_file`: 46 (26.9%), `run_command`: 34 (19.9%), `edit_file`: 31 (18.1%), `write_file`: 23 (13.5%), `call_mcp_tool`: 12 (7.0%)
- **Code Churn:** +300 / -9 lines (Net: +291, Total: 309 across 37 files)
- **Read-to-Write Ratio:** 7.90 | **AST-to-View Ratio:** 0.26 | **Targeted Inspection Ratio:** 0.28

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file re-editing detected (8 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- Independent read-only subagent audit (`23cf9cbe`) caught 3 concrete edge cases (`sequential` cutscene recursion, commented Ink diverts, universal UI cognates) before archiving, validating the mandatory WP5 audit gate.
- Dogfooding the new `I18N-REF-001` validator against `demo_game` immediately surfaced 5 pre-existing missing/hardcoded scene i18n keys, confirming high ROI of zero-boilerplate pytest plugin checks.
- Audited `docs/engineering/lessons_learned.md` for `TASK-305` (no recurring operational friction patterns triggered).


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-305-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

