---
id: TASK-303
title: Graduate 8 Escalated Lessons Learned into Engineering Guidelines and Compliance Checks
type: task
status: active
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-303: Graduate 8 Escalated Lessons Learned into Engineering Guidelines and Compliance Checks."
tags: [task, harness_optimization]
---

# TASK-303: Graduate 8 Escalated Lessons Learned into Engineering Guidelines and Compliance Checks

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Source Lessons Learned: [lessons_learned.md](../../lessons_learned.md) (`LL-IMP-003`, `LL-IMP-009`, `LL-IMP-016`, `LL-IMP-017`, `LL-IMP-019`, `LL-IMP-025`, `LL-IMP-027`, `LL-IMP-028`)
  - Prerequisite Namespace Policy: [TASK-298](../archive/TASK-298-enforce-p-prefix-namespace-for-project-compliance-rules-and-split-built-in-vs-project-guidelines.md) (`P-` prefix for project compliance rules)
  - Active Guidelines: [code.md](../../guidelines/code.md), [tests.md](../../guidelines/tests.md), [designer.md](../../guidelines/designer.md), [game.md](../../guidelines/game.md), [architecture.md](../../guidelines/architecture.md)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `5d69c4ec-16eb-40e1-932e-28a32e1bb809`
  - **Implementation Conversation ID:** `011c7695-fe50-4c44-9de4-a7373e68e373`
  - **Retrospective Conversation ID:** `011c7695-fe50-4c44-9de4-a7373e68e373`
  - **Design & Thought Log:** [TASK-303-thoughts.md](../../../scratch/TASK-303-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-303-preparation-logs.zip](./TASK-303-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-303-logs.zip](./TASK-303-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-303-retro-logs.zip](./TASK-303-retro-logs.zip) (Optional)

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
Graduate all 8 currently escalated operational lessons learned (`LL-IMP-003`, `LL-IMP-009`, `LL-IMP-016`, `LL-IMP-017`, `LL-IMP-019`, `LL-IMP-025`, `LL-IMP-027`, `LL-IMP-028`) from `docs/engineering/lessons_learned.md` into formal engineering guidelines under `docs/engineering/guidelines/` backed by automated `P-`-prefixed `ase-compliance` rules (`rules/compliance/`) and isolated unit tests (`tests/tools/compliance_rules/`). This eliminates recurring friction across PySide6 designer tests, Arcade headless isolation, asset manifest resolution, and E2E UI-wiring verification while transitioning all 8 lessons to `[GRADUATED]`.

### 2. Functional & Technical Acceptance Criteria
- [x] **PySide6 & Designer Rules (`P-CDE-QT6-012`..`015`, `P-DES-ARC-005`):** Implement 5 `Severity.ERROR` `ase-compliance` rules in dedicated cohesive modules under `rules/compliance/designer/` enforcing:
  - `P-CDE-QT6-012` (`LL-IMP-003`): Prohibition of unmocked direct blocking `QFileDialog` / `QMessageBox` static modal calls in `tests/`.
  - `P-CDE-QT6-013` (`LL-IMP-009`): Two-tier Qt spinner dispatch (prohibiting undo command pushes inside `valueChanged` handlers and requiring `_is_previewing` reentrancy guard inside `refresh()` whenever `_is_previewing` is used).
  - `P-CDE-QT6-014` (`LL-IMP-019`): Mandatory `shiboken6.isValid(self)` lifecycle guard in `refresh()` on concrete `QWidget` inspector classes under `src/pacdesigner/inspector/`.
  - `P-CDE-QT6-015` (`LL-IMP-027`): Prohibition of `.isVisible()` assertions in headless `pacdesigner` tests (requiring `not widget.isHidden()` instead).
  - `P-DES-ARC-005` (`LL-IMP-028`): Verification that every concrete `BaseCommand` subclass in `src/pacdesigner/commands/` has at least one live UI caller in `src/pacdesigner/` outside `commands/`.
- [x] **Framework, Asset Loader & Anti-Scratch Rules (`P-DOC-AST-004`, `P-CDE-FW-001`, `P-CDE-PYT-017`):** Implement 3 `Severity.ERROR` `ase-compliance` rules in dedicated modules under `rules/compliance/{game,framework,code}/` enforcing:
  - `P-DOC-AST-004` (`LL-IMP-016`): Defensive binary-image guard in `load_data_file` (`InvalidAssetManifestError`) and companion `.yaml`/`.yml`/`.json` probing in manifest loaders.
  - `P-CDE-FW-001` (`LL-IMP-025`): Headless `arcade.Window` isolation in `tests/` (requiring `visible=False` and `try/finally` `.close()` / `arcade.close_window()` cleanup for direct test window creation).
  - `P-CDE-PYT-017` (`LL-IMP-017`): Prohibition of committed standalone scratch scripts (`scratch/*.py`, `repro_*.py`, `tmp_*.py`) across the repository, cross-referencing `scripts/loop_detector.py` runtime enforcement.
- [x] **Codebase & Test Remediation (Zero Existing Violations):** Remediate all pre-existing gaps in `src/` and `tests/` (harden ~13 inspector `refresh()` guards, update 2 `.isVisible()` assertions in `test_embedded_hotspot_section.py`, add `InvalidAssetManifestError` + binary guard in `loader.py`/`manifest.py`, remove unwired dead commands `TranslateTrajectoryCommand` & `MovePolygonCommand`, ensure `try/finally` `arcade.Window` cleanup in tests) so `poetry run python -m tools.ase_compliance check --stage qa` passes with zero errors.
- [x] **Isolated Compliance Unit Tests & Guideline Regeneration:** Add isolated synthetic-fixture unit tests under `tests/tools/compliance_rules/` for all 8 new rules (verifying namespace contract, positive violation detection, and negative compliant cases), regenerate `docs/engineering/guidelines/*.md` via `ase-compliance docs --split-categories`, and pass `DOC-GDL-001`.
- [x] **Lessons Learned Graduation:** Graduate all 8 lessons (`LL-IMP-003`, `LL-IMP-009`, `LL-IMP-016`, `LL-IMP-017`, `LL-IMP-019`, `LL-IMP-025`, `LL-IMP-027`, `LL-IMP-028`) to `[GRADUATED]` in `docs/engineering/lessons_learned.md` via `manage_lessons.py graduate` referencing their canonical `P-*` rule IDs.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Target Friction / Governance Scope
- **Source / Trigger:** 8 `[ESCALATE]` lessons in `docs/engineering/lessons_learned.md` (`LL-IMP-003` [13x], `LL-IMP-009` [10x], `LL-IMP-028` [6x], `LL-IMP-016` [4x], `LL-IMP-019` [4x], `LL-IMP-027` [4x], `LL-IMP-017` [3x], `LL-IMP-025` [3x]).
- **Affected Skills / Scripts / Rules:** `rules/compliance/{designer,game,framework,code}/`, `tests/tools/compliance_rules/`, `docs/engineering/guidelines/*.md`, `docs/engineering/lessons_learned.md`, `src/pacframework/exceptions.py`, `src/pacframework/core/json/loader.py`, `src/pacframework/rendering/animation/manifest.py`, `src/pacdesigner/inspector/`, `src/pacdesigner/commands/`.

#### Rule-to-Lesson Mapping (All Project-Specific `P-*`, `Severity.ERROR`)

| Lesson ID | Rule ID | Category | Rule Class (`BaseRule` Type) | Target Module | Enforcement Summary |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `LL-IMP-003` | `P-CDE-QT6-012` | `designer` | `QtHeadlessModalDialogRule` (`ASTFileRule`) | `rules/compliance/designer/pyside6_lifecycle_rules.py` | Forbids direct calls to blocking `QFileDialog.get*` / `QMessageBox.{question,warning,critical,information}` in `tests/`. |
| `LL-IMP-009` | `P-CDE-QT6-013` | `designer` | `QtSpinnerTwoTierDispatchRule` (`ASTFileRule`) | `rules/compliance/designer/pyside6_lifecycle_rules.py` | In `src/pacdesigner/inspector/`, forbids `push_command` inside `valueChanged` slots and requires `_is_previewing` guard in `refresh()` when `_is_previewing` is used. |
| `LL-IMP-019` | `P-CDE-QT6-014` | `designer` | `QtShibokenLifecycleGuardRule` (`ASTFileRule`) | `rules/compliance/designer/pyside6_lifecycle_rules.py` | Requires `shiboken6.isValid(self)` guard inside `refresh()` on concrete `QWidget` inspector classes under `src/pacdesigner/inspector/`. |
| `LL-IMP-027` | `P-CDE-QT6-015` | `designer` | `QtHeadlessVisibilityRule` (`ASTFileRule`) | `rules/compliance/designer/pyside6_lifecycle_rules.py` | Forbids `.isVisible()` calls in headless `pacdesigner` test suites under `tests/functional/`. |
| `LL-IMP-028` | `P-DES-ARC-005` | `designer` | `DesignerCommandWiringRule` (`ProjectRule`) | `rules/compliance/designer/ui_wiring_rule.py` | Verifies every concrete `BaseCommand` subclass in `src/pacdesigner/commands/` is referenced at least once in `src/pacdesigner/` outside `commands/`. |
| `LL-IMP-016` | `P-DOC-AST-004` | `game` | `CompanionManifestResolutionRule` (`ASTFileRule`) | `rules/compliance/game/manifest_loader_rule.py` | Verifies `load_data_file` rejects binary image extensions with `InvalidAssetManifestError` and `ManifestSpriteSheet` probes companion `.yaml`/`.yml`/`.json` manifests even when a `.png` path exists. |
| `LL-IMP-025` | `P-CDE-FW-001` | `tests` | `ArcadeWindowIsolationRule` (`ASTFileRule`) | `rules/compliance/framework/arcade_isolation_rule.py` | Verifies direct `arcade.Window(...)` instantiations in `tests/functional/` pass `visible=False` and close the window in `try/finally` (or fixture teardown / driver `close()`). |
| `LL-IMP-017` | `P-CDE-PYT-017` | `code` | `AntiScratchRepositoryHygieneRule` (`ProjectRule`) | `rules/compliance/code/anti_scratch_rule.py` | Forbids committed standalone scratch scripts (`scratch/*.py`, `repro_*.py`, `tmp_*.py`) outside `.venv`/`build`/`.git`, documenting runtime enforcement in `scripts/loop_detector.py`. |

- **Data Model / Exception Changes:**
  - Add `class InvalidAssetManifestError(EngineError):` to `src/pacframework/exceptions.py` (exported in `__all__` if present; adheres to `P-CDE-PYT-002` and `ARC-LAY-007`).
- **Interface & API Changes:**
  - `src/pacframework/core/json/loader.py`: Add `BINARY_IMAGE_EXTENSIONS: frozenset[str]` guard in `load_data_file(*, path: Path | str)` raising `InvalidAssetManifestError` before opening binary image files as UTF-8 text.
  - `src/pacframework/rendering/animation/manifest.py`: Update `ManifestSpriteSheet.__init__(*, manifest_path: Path | str)` to probe companion `.yaml`/`.yml`/`.json` manifests when `path.suffix.lower() in BINARY_IMAGE_EXTENSIONS` (not only when `not path.is_file()`).
  - `src/pacdesigner/commands/`: Remove unwired dead commands `TranslateTrajectoryCommand` (`movement_commands.py`) and `MovePolygonCommand` (`vertex_commands.py`), their re-exports in `commands/__init__.py`, and their orphaned unit tests (`test_movement_commands.py`, `test_vertex_commands.py`) per `CDE-PYT-009` and `P-DES-ARC-005`.
  - All 8 new `BaseRule` subclasses strictly enforce keyword-only hooks (`applies_to(self, *, file_path: Path)`, `check_ast(self, *, context: ASTContext)`, `check_project(self, *, context: ProjectContext)`) and `P-` prefix on both `RuleMetadata.id` and all `CheckItem.id`s.
- **Design Decisions & Patterns:**
  - **Proactive Module Decomposition (`CDE-PYT-018`):** `rules/compliance/designer/pyside6_rules.py` is already at 495 LOC and `rules/compliance/code/e2e_fidelity_rules.py` is at 414 LOC. All 8 new rules are placed in 5 dedicated cohesive modules (`pyside6_lifecycle_rules.py`, `ui_wiring_rule.py`, `manifest_loader_rule.py`, `arcade_isolation_rule.py`, `anti_scratch_rule.py`), keeping every module well under 300 LOC.
  - **Strict Project Namespace (`TASK-298`):** All 8 rules use the `P-` prefix under `rules/compliance/` and isolated unit tests under `tests/tools/compliance_rules/` (no changes to `tools/ase_compliance/builtin_rules/`).
  - **Zero-Violation `Severity.ERROR` Rollout:** Existing codebase gaps are remediated vertically alongside each corresponding rule in `WP1`–`WP4` so every commit immediately proves zero violations at `Severity.ERROR` without suppressions or warnings.
- **Declarative Overrides & Behavior Suppression:** None required.

- **Target Files & Work Packages:**
  - [x] **WP1: Asset Manifest Hardening & Rule (`LL-IMP-016` → `P-DOC-AST-004`)**
    - Source:
      - `src/pacframework/exceptions.py` (add `InvalidAssetManifestError`)
      - `src/pacframework/core/json/loader.py` (binary-extension guard raising `InvalidAssetManifestError`)
      - `src/pacframework/rendering/animation/manifest.py` (companion `.yaml`/`.yml`/`.json` probe for binary image inputs)
      - `rules/compliance/game/manifest_loader_rule.py` [NEW] (`CompanionManifestResolutionRule`)
    - Tests:
      - `tests/functional/unit/pacframework/core/json/test_loader.py` (test `InvalidAssetManifestError` on `.png` input)
      - `tests/functional/unit/pacframework/rendering/animation/test_manifest.py` (test companion `.yaml` resolution when `.png` path exists)
      - `tests/tools/compliance_rules/test_manifest_loader_rule.py` [NEW]
    - Gate: `poetry run pytest tests/functional/unit/pacframework/core/json/test_loader.py tests/functional/unit/pacframework/rendering/animation/test_manifest.py tests/tools/compliance_rules/test_manifest_loader_rule.py -v` + `poetry run python -m tools.ase_compliance check --stage qa --rule P-DOC-AST-004` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: Headless Arcade Window Isolation & Rule (`LL-IMP-025` → `P-CDE-FW-001`)**
    - Source:
      - `rules/compliance/framework/arcade_isolation_rule.py` [NEW] (`ArcadeWindowIsolationRule`)
    - Tests:
      - Audit and harden any `tests/functional/` test calling `arcade.Window(...)` directly without `visible=False` or `try/finally` `.close()` / `arcade.close_window()` cleanup
      - `tests/tools/compliance_rules/test_arcade_isolation_rule.py` [NEW]
    - Gate: `poetry run pytest tests/tools/compliance_rules/test_arcade_isolation_rule.py -v` + targeted modified `tests/functional/` suites + `poetry run python -m tools.ase_compliance check --stage qa --rule P-CDE-FW-001` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: PySide6 Inspector Lifecycle Hardening & Rules (`LL-IMP-003`, `LL-IMP-009`, `LL-IMP-019`, `LL-IMP-027` → `P-CDE-QT6-012`..`015`)**
    - Source:
      - `src/pacdesigner/inspector/` (add `if not shiboken6.isValid(self): return` guard to `refresh()` in 13 inspector widgets: `cutscene_step_inspector.py`, `drawing_inspector.py`, `drawing_visual_section.py`, `layer_inspector.py`, `environment/audio_inspector.py`, `environment/environment_inspector.py`, `hotspot/embedded_hotspot_section.py`, `movement/ellipse_section.py`, `movement/patrol_section.py`, `movement/stationary_section.py`, `player/entrances_inspector.py`, `player/entrance_detail_inspector.py`, `player/player_inspector.py`)
      - `rules/compliance/designer/pyside6_lifecycle_rules.py` [NEW] (`QtHeadlessModalDialogRule`, `QtSpinnerTwoTierDispatchRule`, `QtShibokenLifecycleGuardRule`, `QtHeadlessVisibilityRule`)
    - Tests:
      - `tests/functional/unit/pacdesigner/inspector/hotspot/test_embedded_hotspot_section.py` (replace 2 `.isVisible()` assertions with `not ...isHidden()`)
      - `tests/tools/compliance_rules/test_pyside6_lifecycle_rules.py` [NEW]
    - Gate: `poetry run pytest tests/functional/unit/pacdesigner/inspector/ tests/tools/compliance_rules/test_pyside6_lifecycle_rules.py -v` + `poetry run python -m tools.ase_compliance check --stage qa --rule P-CDE-QT6-012,P-CDE-QT6-013,P-CDE-QT6-014,P-CDE-QT6-015` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP4: Designer Command UI-Wiring Cleanup & Rule (`LL-IMP-028` → `P-DES-ARC-005`)**
    - Source:
      - `src/pacdesigner/commands/{movement_commands.py,vertex_commands.py,__init__.py}` (remove unwired dead commands `TranslateTrajectoryCommand` & `MovePolygonCommand`)
      - `rules/compliance/designer/ui_wiring_rule.py` [NEW] (`DesignerCommandWiringRule`)
    - Tests:
      - `tests/functional/unit/pacdesigner/commands/{test_movement_commands.py,test_vertex_commands.py}` (remove tests for deleted dead commands)
      - `tests/tools/compliance_rules/test_ui_wiring_rule.py` [NEW]
    - Gate: `poetry run pytest tests/functional/unit/pacdesigner/commands/ tests/tools/compliance_rules/test_ui_wiring_rule.py -v` + `poetry run python -m tools.ase_compliance check --stage qa --rule P-DES-ARC-005` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP5: Anti-Scratch Repository Hygiene Rule (`LL-IMP-017` → `P-CDE-PYT-017`)**
    - Source:
      - `rules/compliance/code/anti_scratch_rule.py` [NEW] (`AntiScratchRepositoryHygieneRule`)
    - Tests:
      - `tests/tools/compliance_rules/test_anti_scratch_rule.py` [NEW]
    - Gate: `poetry run pytest tests/tools/compliance_rules/test_anti_scratch_rule.py -v` + `poetry run python -m tools.ase_compliance check --stage qa --rule P-CDE-PYT-017` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP6: Guideline Regeneration, Lessons Graduation & Full Quality Gate**
    - Regeneration: `poetry run python -m tools.ase_compliance docs --output-dir docs/engineering/guidelines --split-categories`
    - Graduation: `poetry run python .agents/skills/manage-lessons-learned/scripts/manage_lessons.py graduate <LL-ID> <P-RULE-ID>` for all 8 lessons in `docs/engineering/lessons_learned.md`
    - Verification: `poetry run python -m tools.ase_compliance list-rules` + `poetry run python run_qa.py` (Full monolithic QA gate) -> final atomic commit

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacframework/exceptions.py` | Source | 103 | +6 | Keep (Green Zone) |
  | `src/pacframework/core/json/loader.py` | Source | 113 | +12 | Keep (Green Zone) |
  | `src/pacframework/rendering/animation/manifest.py` | Source | 185 | +10 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/cutscene_step_inspector.py` | Source | 542 | +3 | Keep (Cohesive Advisory Zone; minimal 3-line guard) |
  | `src/pacdesigner/inspector/drawing_inspector.py` | Source | 407 | +3 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/drawing_visual_section.py` | Source | 323 | +3 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/layer_inspector.py` | Source | 173 | +3 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/environment/audio_inspector.py` | Source | 248 | +3 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/environment/environment_inspector.py` | Source | 142 | +3 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/hotspot/embedded_hotspot_section.py` | Source | 110 | +3 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/movement/ellipse_section.py` | Source | 208 | +3 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/movement/patrol_section.py` | Source | 97 | +3 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/movement/stationary_section.py` | Source | 125 | +3 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/player/entrances_inspector.py` | Source | 162 | +3 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/player/entrance_detail_inspector.py` | Source | 106 | +3 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/player/player_inspector.py` | Source | 208 | +3 | Keep (Green Zone) |
  | `rules/compliance/designer/pyside6_lifecycle_rules.py` | Rule (New) | 0 | ~260 | New Cohesive Module (Green Zone) |
  | `rules/compliance/designer/ui_wiring_rule.py` | Rule (New) | 0 | ~110 | New Cohesive Module (Green Zone) |
  | `rules/compliance/game/manifest_loader_rule.py` | Rule (New) | 0 | ~120 | New Cohesive Module (Green Zone) |
  | `rules/compliance/framework/arcade_isolation_rule.py` | Rule (New) | 0 | ~130 | New Cohesive Module (Green Zone) |
  | `rules/compliance/code/anti_scratch_rule.py` | Rule (New) | 0 | ~90 | New Cohesive Module (Green Zone) |
  | `tests/functional/unit/pacframework/core/json/test_loader.py` | Test | 97 | +20 | Keep (Green Zone) |
  | `tests/functional/unit/pacframework/rendering/animation/test_manifest.py` | Test | 67 | +25 | Keep (Green Zone) |
  | `tests/functional/unit/pacdesigner/inspector/hotspot/test_embedded_hotspot_section.py` | Test | 99 | ~0 | Keep (Green Zone; in-place assertion fix) |
  | `tests/tools/compliance_rules/test_pyside6_lifecycle_rules.py` | Test (New) | 0 | ~180 | New Test Module (Green Zone) |
  | `tests/tools/compliance_rules/test_ui_wiring_rule.py` | Test (New) | 0 | ~90 | New Test Module (Green Zone) |
  | `tests/tools/compliance_rules/test_manifest_loader_rule.py` | Test (New) | 0 | ~90 | New Test Module (Green Zone) |
  | `tests/tools/compliance_rules/test_arcade_isolation_rule.py` | Test (New) | 0 | ~100 | New Test Module (Green Zone) |
  | `tests/tools/compliance_rules/test_anti_scratch_rule.py` | Test (New) | 0 | ~80 | New Test Module (Green Zone) |

- **ADR Reference:** None required (extends existing Guideline-as-Code `ase-compliance` `P-` namespace established in `TASK-298`).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/README.md).
*(If deviations were necessary, document them here explicitly with justification)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **WP1: Asset Manifest Hardening & `P-DOC-AST-004`**
  - [MODIFY] [exceptions.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/exceptions.py) (added `InvalidAssetManifestError`)
  - [MODIFY] [loader.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/json/loader.py) (added `BINARY_IMAGE_EXTENSIONS` guard)
  - [MODIFY] [manifest.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/animation/manifest.py) (companion manifest probe for binary image inputs)
  - [NEW] [manifest_loader_rule.py](file:///c:/ieu/projects/pointAndClick/rules/compliance/game/manifest_loader_rule.py) (`CompanionManifestResolutionRule`, `P-DOC-AST-004`)
  - [MODIFY] [game.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/game.md) (regenerated)
- [x] **WP2: Headless Arcade Window Isolation & `P-CDE-FW-001`**
  - [NEW] [arcade_isolation_rule.py](file:///c:/ieu/projects/pointAndClick/rules/compliance/framework/arcade_isolation_rule.py) (`ArcadeWindowIsolationRule`, `P-CDE-FW-001`)
  - [MODIFY] [tests.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/tests.md) (regenerated)
- [x] **WP3: PySide6 Lifecycle Hardening & `P-CDE-QT6-012`..`015`**
  - [MODIFY] 15 inspector widgets under `src/pacdesigner/inspector/` (added `shiboken6.isValid(self)` guard in `refresh()`)
  - [NEW] [pyside6_lifecycle_rules.py](file:///c:/ieu/projects/pointAndClick/rules/compliance/designer/pyside6_lifecycle_rules.py) (`P-CDE-QT6-012`..`015`)
  - [MODIFY] [designer.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/designer.md) (regenerated)
- [x] **WP4: Designer Command UI-Wiring Cleanup & `P-DES-ARC-005`**
  - [MODIFY] [movement_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/movement_commands.py), [vertex_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/vertex_commands.py), [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/__init__.py) (removed unwired dead commands `TranslateTrajectoryCommand`, `MovePolygonCommand`)
  - [NEW] [ui_wiring_rule.py](file:///c:/ieu/projects/pointAndClick/rules/compliance/designer/ui_wiring_rule.py) (`DesignerCommandWiringRule`, `P-DES-ARC-005`)
- [x] **WP5: Anti-Scratch Repository Hygiene & `P-CDE-PYT-017`**
  - [NEW] [anti_scratch_rule.py](file:///c:/ieu/projects/pointAndClick/rules/compliance/code/anti_scratch_rule.py) (`AntiScratchRepositoryHygieneRule`, `P-CDE-PYT-017`)
  - [MODIFY] [code.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code.md) (regenerated)
  - [DELETE] Legacy committed scratch script removed from workspace

#### Test Code Changes (New & Modified Tests)
- [x] **WP1 Tests**
  - [MODIFY] [test_loader.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/json/test_loader.py)
  - [MODIFY] [test_manifest.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/rendering/animation/test_manifest.py)
  - [NEW] [test_manifest_loader_rule.py](file:///c:/ieu/projects/pointAndClick/tests/tools/compliance_rules/test_manifest_loader_rule.py)
- [x] **WP2 Tests**
  - [NEW] [test_arcade_isolation_rule.py](file:///c:/ieu/projects/pointAndClick/tests/tools/compliance_rules/test_arcade_isolation_rule.py)
  - [MODIFY] 7 unit test files under `tests/functional/unit/pacframework/` (wrapped 17 `arcade.Window` sites in `try/finally: win.close()`)
- [x] **WP3 Tests**
  - [MODIFY] [test_embedded_hotspot_section.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/hotspot/test_embedded_hotspot_section.py) (replaced 2 `.isVisible()` assertions with `isHidden()`)
  - [NEW] [test_pyside6_lifecycle_rules.py](file:///c:/ieu/projects/pointAndClick/tests/tools/compliance_rules/test_pyside6_lifecycle_rules.py)
- [x] **WP4 Tests**
  - [MODIFY] [test_movement_commands.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/commands/test_movement_commands.py), [test_vertex_commands.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/commands/test_vertex_commands.py)
  - [NEW] [test_ui_wiring_rule.py](file:///c:/ieu/projects/pointAndClick/tests/tools/compliance_rules/test_ui_wiring_rule.py)
- [x] **WP5 Tests**
  - [NEW] [test_anti_scratch_rule.py](file:///c:/ieu/projects/pointAndClick/tests/tools/compliance_rules/test_anti_scratch_rule.py)

### 3. Execution Log / Notes
- **WP1:** Implemented `InvalidAssetManifestError`, binary-extension guard in `load_data_file`, companion manifest probe in `ManifestSpriteSheet.__init__`, and `P-DOC-AST-004` (`CompanionManifestResolutionRule`). Targeted tests (13/13), `P-DOC-AST-004` (0 violations), and `--preflight` passed.
- **WP2:** Implemented `P-CDE-FW-001` (`ArcadeWindowIsolationRule`) and wrapped 17 unclosed `arcade.Window` test sites in `try/finally: win.close()`. Targeted tests (51/51), `P-CDE-FW-001` (0 violations), and `--preflight` passed.
- **WP3:** Hardened 15 inspector `refresh()` methods with `shiboken6.isValid(self)`, replaced 2 `.isVisible()` assertions in `test_embedded_hotspot_section.py`, and implemented `P-CDE-QT6-012`..`015` (`pyside6_lifecycle_rules.py`). Targeted tests (59/59) and `--preflight` passed.
- **WP4:** Removed dead unwired commands `TranslateTrajectoryCommand` and `MovePolygonCommand` (+ orphaned tests) and implemented `P-DES-ARC-005` (`DesignerCommandWiringRule`). Targeted tests (29/29), `P-DES-ARC-005` (0 violations), and `--preflight` passed.
- **WP5:** Implemented `P-CDE-PYT-017` (`AntiScratchRepositoryHygieneRule`) and removed legacy committed scratch script. Targeted test (1/1), `P-CDE-PYT-017` (0 violations), and `--preflight` passed.
- **WP6 & Independent Audit (`HRN-TSK-001`):** Regenerated all guideline docs under `docs/engineering/guidelines/`, graduated all 8 escalated lessons in `docs/engineering/lessons_learned.md` (0 `[ESCALATE]` remaining), and completed independent read-only `research` subagent audit (`1262ff5e-4669-4aaf-9a4d-296bcdb31b84`) with verdict **PASS** (zero collisions, deterministic static rules, full isolated unit test coverage, zero regressions).

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** Targeted WP1–WP5 suites + full `tests/` suite -> `poetry run python run_qa.py`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py` (15/15 checks PASS)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Modified skill, rule, or governance script verified via test or dry-run
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (79.54s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.44s)
  [PASS]  Ruff Lint Check (Framework) (0.44s)
  [PASS]  Pyright Type Check (Framework) (40.85s)
  [PASS]  ASE Static Compliance Check (40.74s)
  [PASS]  Pytest Functional (Framework) (49.81s)
  [PASS]  Pytest E2E (Scene Designer) (14.42s)
  [PASS]  Pytest E2E (Framework) (12.98s)
  [PASS]  Pytest Tools (42.38s)
  [PASS]  Pytest Repository Scripts (13.82s)
  [PASS]  Pytest Agent Skills (45.34s)
  [PASS]  Ruff Format Check (Demo Game) (0.26s)
  [PASS]  Ruff Lint Check (Demo Game) (0.23s)
  [PASS]  Pyright Type Check (Demo Game) (6.99s)
  [PASS]  Pytest Functional (Demo Game) (14.55s)
  [PASS]  Pytest Compliance (Demo Game) (11.12s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis
<!--
Automatically populated by finalize-task or filled out during task closing.
Captures quantitative efficiency metrics, detected hotspots/loops, and actionable learnings.
-->

### 1. Quantitative Metrics
<!-- Rendered from TaskEfficiencyReport (Steps, Turns, Tool Breakdown, Ratios) -->
- **Turns & Steps:** [Turns / Tool Calls]
- **Tool Distribution:** [Tool Percentages]
- **Code Churn:** [Lines added/deleted/net]

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:** [Files inspected >= 4 times]
- **Inspection Loops:** [Repeated identical view ranges or redundant AST queries]

### 3. Detected Recurrences & Lessons Evaluated
- [Known operational friction patterns cross-referenced against docs/engineering/lessons_learned.md]

### 4. Actionable Lessons Learned for Repository
<!-- Candidate learnings to be synchronized with docs/engineering/lessons_learned.md -->
- `manage_lessons.py graduate` regex (`\n-\s+\*\*Status:\*\*`) fails when a blank line separates `### LL-IMP-NNN:` from `- **Status:**`; update regex to `\n+-\s+\*\*Status:\*\*` and automatically prune graduated blocks into Section 5 in a future tooling polish.
- Pre-verify `ASTContext.from_file(path=...)` and `ProjectContext(workspace_root=..., all_files=...)` signatures via `ast_get_signature` before authoring compliance rule unit tests to avoid first-run signature `TypeError`s.
- All 8 previously escalated operational lessons (`LL-IMP-003`, `009`, `016`, `017`, `019`, `025`, `027`, `028`) are now enforced automatically at `Severity.ERROR` via `P-*` rules and pruned from the active buffer.

---

## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-303-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

