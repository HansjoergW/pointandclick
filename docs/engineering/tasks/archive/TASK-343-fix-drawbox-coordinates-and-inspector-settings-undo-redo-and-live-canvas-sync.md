---
id: TASK-343
title: Fix Drawbox Coordinates and Inspector Settings Undo Redo and Live Canvas Sync
type: task
status: validating
task_type: BUG_FIX
description: "Task TASK-343: Fix Drawbox Coordinates and Inspector Settings Undo Redo and Live Canvas Sync."
tags: [task, bug_fix]
---

# TASK-343: Fix Drawbox Coordinates and Inspector Settings Undo Redo and Live Canvas Sync

## metadata
- **Status:** COMPLETED
- **Task Type:** BUG_FIX
- **References:** 
  - Specifications:
    - [DSN-INSPECTOR.md](../../../product/specs/dsn/DSN-INSPECTOR.md) (`F-DSN-INSPECTOR-003`, `F-DSN-INSPECTOR-004`, `F-DSN-INSPECTOR-005` — two-tier live preview and atomic commit semantics)
    - [DSN-COMMAND-UNDO.md](../../../product/specs/dsn/DSN-COMMAND-UNDO.md) (`F-DSN-COMMAND-UNDO-001`, `F-DSN-COMMAND-UNDO-002` — `QUndoStack` command routing for all inspector mutations)
    - [DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md) (Live canvas re-projection / geometry sync on inspector edits)
  - User Documentation:
    - [property-inspectors.md](../../../user/designer/property-inspectors.md)
  - Related Task: [TASK-339](../archive/TASK-339-fix-live-obstacle-footprint-preview-and-static-image-elevation-anchor-behavior.md) (Previous live preview & inspector sync fix)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (`P-CDE-QT6-013`, `P-CDE-QT6-014`, `P-DES-ARC-005`, `P-DES-ARC-006` [NEW], `DOC-GDL-001`, `DOC-TSK-005`, `CDE-PYT-018`, `CDE-TST-001`, `CDE-TST-011`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `f3c0bb59-20e8-463e-82b1-bccab9f3fb1d`
  - **Implementation Conversation ID:** `b234d945-3bf6-4700-b0f9-bde297480be2`
  - **Retrospective Conversation ID:** `b234d945-3bf6-4700-b0f9-bde297480be2`
  - **Design & Thought Log:** [TASK-343-thoughts.md](../../../scratch/TASK-343-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-343-preparation-logs.zip](./TASK-343-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-343-logs.zip](./TASK-343-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-343-retro-logs.zip](./TASK-343-retro-logs.zip) (Optional)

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
Fix the bug in `pacdesigner` where editing a Drawable's **Drawbox Coordinates** (and sibling inspector controls across `src/pacdesigner/inspector/`) bypasses `QUndoStack` and/or fails to update the canvas live while editing. Enforce undo-managed inspector edits architecturally by removing leaky raw mutators from `DocumentContext` (`update_drawing_properties`, `update_drawing_hotspot`) and adding static AST compliance rule **`P-DES-ARC-006`** so no inspector module can ever bypass `context.push_command(...)` again.

### 2. Functional & Technical Acceptance Criteria
- [x] **AC-1 (Drawbox Coordinates Undo/Redo & Live Canvas Sync):** Stepping or editing any Drawbox coordinate spinbox (`X1`, `Y1`, `X2`, `Y2`, with or without aspect-ratio lock enabled) in `DrawingVisualSection` immediately updates the Drawable's bounds live on the canvas on `valueChanged`, and commits a single atomic `UpdateDrawingDrawboxCommand` on `editingFinished` so `Ctrl+Z` / `Ctrl+Y` cleanly restores previous and new drawbox coordinates and canvas visuals.
- [x] **AC-2 (All Bypassing Drawing & Embedded Hotspot Controls Routed via `QUndoStack`):** Editing `Scale`, `Speed`, standalone/sprite `Browse Asset`, `Create Sprite` export, `Flip X/Y` in `DrawingVisualSection`, and `Name` / `Walk-To` in `EmbeddedHotspotSection` all dispatch atomic `BaseCommand` instances via `context.push_command(...)` with full Undo/Redo support.
- [x] **AC-3 (Consistent Two-Tier Live Canvas Preview Across All Numeric Inspectors):** All coordinate/numeric spinboxes in `DrawingVisualSection` (Drawbox, Scale, Speed), `EmbeddedHotspotSection` (`walk_to`), `HotspotInspector` (`walk_to`), `EllipseMovementSection` (Center, Radius, Drift), `StationaryMovementSection` (Position, FPS), `PlayerInspector` (Start X/Y), `EntrancesInspector` / `EntranceDetailInspector` (Entrance X/Y), and `CutsceneStepInspector` (Position, Zoom) emit live canvas preview updates on `valueChanged` and commit a single atomic command (preserving pre-preview origin state) on `editingFinished` per `P-CDE-QT6-013`.
- [x] **AC-4 (Architectural Boundary — Leaky Raw Mutators Removed):** `DocumentContext.update_drawing_properties` and `DocumentContext.update_drawing_hotspot` are removed so inspectors cannot bypass `QUndoStack` for drawing or embedded hotspot mutations.
- [x] **AC-5 (Automated Architectural Guardrail `P-DES-ARC-006`):** Project compliance rule `P-DES-ARC-006` (`rules/compliance/designer/inspector_undo_command_rule.py`) statically forbids any module under `src/pacdesigner/inspector/` from calling raw `DocumentContext` mutation methods (`update_*`, `add_*`, `delete_*`, `remove_*`, `move_*`) or calling `undo_stack.push(...)` directly (requiring `context.push_command(...)`), is backed by isolated unit tests under `tests/tools/compliance_rules/test_inspector_undo_command_rule.py`, and is reflected in regenerated `docs/engineering/guidelines/designer.md` (`DOC-GDL-001`).

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Bug Reproduction & Root Cause
- **Observed Behavior:**
  1. Changing Drawbox Coordinates (`X1`, `Y1`, `X2`, `Y2`), `Scale`, `Speed`, standalone/sprite `Browse Asset`, `Create Sprite` export in `DrawingVisualSection`, or `Name` / `Walk-To` in `EmbeddedHotspotSection` creates **no** entry on `QUndoStack` (`undo_stack.count() == 0`; `Ctrl+Z` cannot revert).
  2. Stepping numeric spinboxes in `DrawingVisualSection` (Drawbox, Scale, Speed), `EmbeddedHotspotSection`, `HotspotInspector`, `EllipseMovementSection`, `StationaryMovementSection`, `PlayerInspector` (Start X/Y), `EntrancesInspector`, `EntranceDetailInspector`, and `CutsceneStepInspector` does **not** update the canvas live until focus leaves the spinbox (`editingFinished`).
- **Confirmed Root Cause:**
  1. `DocumentContext` exposes raw, non-undoable mutator methods (`update_drawing_properties`, `update_drawing_hotspot`, etc.) alongside `push_command(...)`. `DrawingVisualSection` (5 call sites: L333, L353, L467, L551, L555) and `EmbeddedHotspotSection` (L102, L113) call those raw mutators directly, mutating `self._scene` and setting `is_dirty=True` without pushing a `BaseCommand`.
  2. `DrawingVisualSection._on_flip_toggled` and `StationaryMovementSection._on_values_committed` call `self._context.undo_stack.push(cmd)` directly instead of the canonical `self._context.push_command(command=cmd)` chokepoint.
  3. The affected numeric spinboxes only connect `editingFinished` (not `valueChanged`) because `InspectorSpinBox` disables `keyboardTracking`, leaving no two-tier live preview handler (`P-CDE-QT6-013`).
- **Architectural Prevention (Option C):**
  - Remove `update_drawing_properties` and `update_drawing_hotspot` from `DocumentContext` (zero `BaseCommand` callers exist).
  - Introduce static AST compliance rule **`P-DES-ARC-006`** (`InspectorUndoCommandRule`) enforcing that `src/pacdesigner/inspector/**` never calls raw `DocumentContext` mutators or `undo_stack.push(...)`.

#### Data Model Changes
- None. All scene Pydantic models (`StaticImageDrawingModel`, `MovingImageDrawingModel`, `AnimatedSpriteDrawingModel`, `EmbeddedHotspotModel`, `PixelBoundingBox`) already support the required fields.

#### Interface & API Changes
- **New Command Module:** `src/pacdesigner/commands/drawing_visual_commands.py` (extracted from `drawing_commands.py`, which is already at 734 LOC, to respect `CDE-PYT-018` hard ceiling):
  - `UpdateDrawingDrawboxCommand(BaseCommand)`: `(*, context: DocumentContext, drawing_id: str, new_drawbox: PixelBoundingBox, old_drawbox: PixelBoundingBox | None = None)` — applies `drawbox` on `StaticImageDrawingModel` and emits `drawing_changed`.
  - `UpdateDrawingScaleCommand(BaseCommand)`: `(*, context: DocumentContext, drawing_id: str, new_scale: float, old_scale: float | None = None)` — applies `scale` on `MovingImageDrawingModel` / `AnimatedSpriteDrawingModel` and emits `drawing_changed`.
  - `UpdateDrawingSpeedCommand(BaseCommand)`: `(*, context: DocumentContext, drawing_id: str, new_speed: float, old_speed: float | None = None)` — applies `speed` on `MovingImageDrawingModel` / `AnimatedSpriteDrawingModel` and emits `drawing_changed`.
  - `UpdateDrawingAssetCommand(BaseCommand)`: `(*, context: DocumentContext, drawing_id: str, new_image: str, old_image: str | None = None)` — applies `image` on `DrawingBaseModel` and emits `drawing_changed`.
- **Extended Command Module:** `src/pacdesigner/commands/hotspot_commands.py` (237 LOC):
  - `UpdateDrawingEmbeddedHotspotCommand(BaseCommand)`: `(*, context: DocumentContext, drawing_id: str, new_name: str | None = None, old_name: str | None = None, new_walk_to: PixelPoint | None = None, old_walk_to: PixelPoint | None = None, update_name: bool = False, update_walk_to: bool = False)` — atomically updates `drawing.hotspot` fields and emits `drawing_changed`.
- **Removed Leaky Mutators on `DocumentContext`** (`src/pacdesigner/state/document_context.py`):
  - Delete `DocumentContext.update_drawing_properties(...)` and `DocumentContext.update_drawing_hotspot(...)`.
- **New Compliance Rule (`P-DES-ARC-006`):** `rules/compliance/designer/inspector_undo_command_rule.py`:
  - `InspectorUndoCommandRule(ASTFileRule)` targeting `src/pacdesigner/inspector/**/*.py`:
    - `P-DES-ARC-006-C-01`: Forbids calls to raw `DocumentContext` mutators (`update_*`, `add_*`, `delete_*`, `remove_*`, `move_*`) on `self._context` / `context`.
    - `P-DES-ARC-006-C-02`: Forbids direct `.undo_stack.push(...)` calls in inspector modules (must use `push_command(command=...)`).
- **Two-Tier Live Preview Pattern (`P-CDE-QT6-013`):**
  - Each affected inspector captures the pre-edit origin value on first `valueChanged` (only when `_preview_*_origin is None` and not refreshing), mutates the target field transiently, and emits the corresponding `DocumentContext` change signal (`drawing_changed`, `hotspot_changed`, `scene_environment_changed`, `cutscene_changed`).
  - On `editingFinished`, restores or passes the captured origin into the `BaseCommand` constructor (`UpdateDrawingDrawboxCommand`, `UpdateDrawingScaleCommand`, `UpdateDrawingSpeedCommand`, `UpdateDrawingEmbeddedHotspotCommand`, `UpdateHotspotPropertyCommand`, `ModifyEllipseGeometryCommand`, `ModifyStationaryMovementCommand`, `UpdatePlayerPropertyCommand`, `SetEntranceCommand`, `UpdateCutsceneStepsCommand`), resets `_preview_*_origin = None`, and dispatches via `self._context.push_command(command=cmd)` (skipping push if `new == origin`).
  - Note: For commands that capture `old_*` from the live model in `__init__` (e.g., `UpdateHotspotPropertyCommand`), restore the captured origin field on the model immediately before constructing the command so `undo()` restores the true pre-preview value.
  - Uses `blockSignals(True)` for aspect-ratio coupled spinbox updates (`P-CDE-QT6-001`) and guard flags to avoid reentrancy (`LL-IMP-010`).

#### Design Decisions & Patterns
- **Command Pattern Enforcement:** All inspector commits flow strictly through `context.push_command(command=...)`, eliminating split mutation paths.
- **Cohesive Command Module Decomposition:** New visual property commands live in `src/pacdesigner/commands/drawing_visual_commands.py` rather than appending to `drawing_commands.py` (734 LOC).
- **Guideline-as-Code Enforcement:** `P-DES-ARC-006` lives in `rules/compliance/designer/` (project-specific `P-` namespace) and regenerates `docs/engineering/guidelines/designer.md` via `ase_compliance docs --split-categories`.

#### Declarative Overrides & Behavior Suppression
- None required.

#### Target Files & Work Packages
- [x] **WP1: Bug Reproduction Tests & Compliance Rule `P-DES-ARC-006` (DOC-TSK-005)**
  - Source: `rules/compliance/designer/inspector_undo_command_rule.py` [NEW], `docs/engineering/guidelines/designer.md` [REGENERATED]
  - Tests:
    - `tests/tools/compliance_rules/test_inspector_undo_command_rule.py` [NEW]
    - `tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py` (add failing reproduction tests for Drawbox/Scale/Speed/Asset undo + live preview)
    - `tests/functional/unit/pacdesigner/inspector/hotspot/test_embedded_hotspot_section.py` (add failing reproduction tests for embedded hotspot undo + live preview)
  - Gate: Confirm reproduction tests and `P-DES-ARC-006` fail against unfixed code; verify `test_inspector_undo_command_rule.py` and `DOC-GDL-001` pass -> `git commit`
- [x] **WP2: Reversible Visual & Embedded Hotspot Commands + `DocumentContext` Boundary Cleanup**
  - Source:
    - `src/pacdesigner/commands/drawing_visual_commands.py` [NEW]
    - `src/pacdesigner/commands/hotspot_commands.py`
    - `src/pacdesigner/commands/__init__.py`
    - `src/pacdesigner/state/document_context.py` (remove `update_drawing_properties` and `update_drawing_hotspot`)
  - Tests:
    - `tests/functional/unit/pacdesigner/commands/test_drawing_visual_commands.py` [NEW]
    - `tests/functional/unit/pacdesigner/commands/test_hotspot_commands.py`
    - `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py` (update L43 caller of deleted `ctx.update_drawing_properties` to `push_command`)
    - `tests/functional/unit/pacdesigner/state/test_document_context.py` (remove tests for deleted raw mutators if any)
  - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
- [x] **WP3: `DrawingVisualSection` & `EmbeddedHotspotSection` Undo/Redo + Live Canvas Sync**
  - Source:
    - `src/pacdesigner/inspector/drawing_visual_section.py`
    - `src/pacdesigner/inspector/hotspot/embedded_hotspot_section.py`
  - Tests:
    - `tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py`
    - `tests/functional/unit/pacdesigner/inspector/hotspot/test_embedded_hotspot_section.py`
  - Gate: Targeted pytest (WP1 reproduction tests now green!) + `P-DES-ARC-006` check + `poetry run python run_qa.py --preflight` -> `git commit`
- [x] **WP4: Two-Tier Live Canvas Preview Across Remaining Inspectors**
  - Source:
    - `src/pacdesigner/inspector/hotspot_inspector.py`
    - `src/pacdesigner/inspector/movement/ellipse_section.py`
    - `src/pacdesigner/inspector/movement/stationary_section.py`
    - `src/pacdesigner/inspector/player/player_inspector.py`
    - `src/pacdesigner/inspector/player/entrances_inspector.py`
    - `src/pacdesigner/inspector/player/entrance_detail_inspector.py`
    - `src/pacdesigner/inspector/cutscene_step_inspector.py`
  - Tests:
    - `tests/functional/unit/pacdesigner/inspector/test_hotspot_inspector.py`
    - `tests/functional/unit/pacdesigner/inspector/movement/test_ellipse_section.py`
    - `tests/functional/unit/pacdesigner/inspector/movement/test_stationary_section.py` [NEW or update]
    - `tests/functional/unit/pacdesigner/inspector/player/test_player_inspector.py`
    - `tests/functional/unit/pacdesigner/inspector/player/test_entrances_inspector.py`
    - `tests/functional/unit/pacdesigner/inspector/player/test_entrance_detail_inspector.py`
    - `tests/functional/unit/pacdesigner/inspector/test_cutscene_step_inspector.py`
  - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
- [x] **WP5: Compliance, Independent Audit & Full Quality Gate**
  - Verification: `poetry run python run_qa.py` (Full monolithic QA gate, including `P-DES-ARC-006` & `DOC-GDL-001`) + independent read-only audit subagent -> final atomic commit

#### Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011)
| Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
| :--- | :--- | :--- | :--- | :--- |
| `rules/compliance/designer/inspector_undo_command_rule.py` | Source (NEW) | 0 | +130 | Green zone |
| `src/pacdesigner/commands/drawing_visual_commands.py` | Source (NEW) | 0 | +200 | Split from `drawing_commands.py` (734 LOC) to avoid >800 LOC ceiling |
| `src/pacdesigner/commands/hotspot_commands.py` | Source | 237 | +65 | Green zone (~302 LOC) |
| `src/pacdesigner/commands/__init__.py` | Source | 63 | +10 | Green zone (~73 LOC) |
| `src/pacdesigner/state/document_context.py` | Source | 655 | -60 | Advisory zone (~595 LOC, net reduction) |
| `src/pacdesigner/inspector/drawing_visual_section.py` | Source | 592 | +65 | Advisory zone (~657 LOC); cohesive visual card, keep helpers decomposed |
| `src/pacdesigner/inspector/hotspot/embedded_hotspot_section.py` | Source | 113 | +45 | Green zone (~158 LOC) |
| `src/pacdesigner/inspector/hotspot_inspector.py` | Source | 215 | +30 | Green zone (~245 LOC) |
| `src/pacdesigner/inspector/movement/ellipse_section.py` | Source | 196 | +45 | Green zone (~241 LOC) |
| `src/pacdesigner/inspector/movement/stationary_section.py` | Source | 127 | +40 | Green zone (~167 LOC) |
| `src/pacdesigner/inspector/player/player_inspector.py` | Source | 505 | +30 | Advisory zone (~535 LOC); cohesive player inspector |
| `src/pacdesigner/inspector/player/entrances_inspector.py` | Source | 166 | +25 | Green zone (~191 LOC) |
| `src/pacdesigner/inspector/player/entrance_detail_inspector.py` | Source | 109 | +25 | Green zone (~134 LOC) |
| `src/pacdesigner/inspector/cutscene_step_inspector.py` | Source | 546 | +35 | Advisory zone (~581 LOC); cohesive step inspector |
| `tests/tools/compliance_rules/test_inspector_undo_command_rule.py` | Test (NEW) | 0 | +130 | Green zone |
| `tests/functional/unit/pacdesigner/commands/test_drawing_visual_commands.py` | Test (NEW) | 0 | +180 | Green zone (1:1 mirrored) |
| `tests/functional/unit/pacdesigner/commands/test_hotspot_commands.py` | Test | 171 | +60 | Green zone (~231 LOC) |
| `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py` | Test | 376 | +5 | Green zone (~381 LOC) |
| `tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py` | Test | 316 | +110 | Green zone (~426 LOC) |
| `tests/functional/unit/pacdesigner/inspector/hotspot/test_embedded_hotspot_section.py` | Test | 105 | +60 | Green zone (~165 LOC) |
| `tests/functional/unit/pacdesigner/inspector/test_hotspot_inspector.py` | Test | 61 | +35 | Green zone (~96 LOC) |
| `tests/functional/unit/pacdesigner/inspector/movement/test_ellipse_section.py` | Test | 85 | +45 | Green zone (~130 LOC) |
| `tests/functional/unit/pacdesigner/inspector/movement/test_stationary_section.py` | Test (NEW) | 0 | +80 | Green zone (1:1 mirrored) |
| `tests/functional/unit/pacdesigner/inspector/player/test_player_inspector.py` | Test | 244 | +35 | Green zone (~279 LOC) |
| `tests/functional/unit/pacdesigner/inspector/player/test_entrances_inspector.py` | Test | 52 | +30 | Green zone (~82 LOC) |
| `tests/functional/unit/pacdesigner/inspector/player/test_entrance_detail_inspector.py` | Test | 98 | +30 | Green zone (~128 LOC) |
| `tests/functional/unit/pacdesigner/inspector/test_cutscene_step_inspector.py` | Test | 140 | +40 | Green zone (~180 LOC) |

- **ADR Reference:** None (extends established `P-DES-ARC-*` and `P-CDE-QT6-013` Scene Designer architecture).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).
*(Minor beneficial extension: `P-DES-ARC-006` also caught direct `.undo_stack.push(...)` calls in `drawing_inspector.py` and `patrol_section.py`, which were routed through `context.push_command(command=...)`; `UpdateDrawingAssetCommand` in `drawing_commands.py` was extended for `AnimatedSpriteDrawingModel` to keep a single canonical asset command class.)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Compliance Guardrail (`P-DES-ARC-006`)**
  - [NEW] [inspector_undo_command_rule.py](file:///c:/ieu/projects/pointAndClick/rules/compliance/designer/inspector_undo_command_rule.py)
  - [MODIFY] [designer.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/designer.md) (regenerated via `ase_compliance docs --split-categories`)
- [x] **Component: Scene Designer Commands & State Boundary**
  - [NEW] [drawing_visual_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/drawing_visual_commands.py)
  - [MODIFY] [drawing_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/drawing_commands.py)
  - [MODIFY] [hotspot_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/hotspot_commands.py)
  - [MODIFY] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/__init__.py)
  - [MODIFY] [document_context.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/state/document_context.py) (removed `update_drawing_properties` and `update_drawing_hotspot`)
- [x] **Component: Scene Designer Inspectors (Undo/Redo & Two-Tier Live Preview)**
  - [MODIFY] [drawing_visual_section.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/drawing_visual_section.py)
  - [MODIFY] [drawing_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/drawing_inspector.py)
  - [MODIFY] [embedded_hotspot_section.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/hotspot/embedded_hotspot_section.py)
  - [MODIFY] [hotspot_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/hotspot_inspector.py)
  - [MODIFY] [ellipse_section.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/movement/ellipse_section.py)
  - [MODIFY] [stationary_section.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/movement/stationary_section.py)
  - [MODIFY] [patrol_section.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/movement/patrol_section.py)
  - [MODIFY] [player_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/player/player_inspector.py)
  - [MODIFY] [entrances_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/player/entrances_inspector.py)
  - [MODIFY] [entrance_detail_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/player/entrance_detail_inspector.py)
  - [MODIFY] [cutscene_step_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/cutscene_step_inspector.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Compliance Rule Tests**
  - [NEW] [test_inspector_undo_command_rule.py](file:///c:/ieu/projects/pointAndClick/tests/tools/compliance_rules/test_inspector_undo_command_rule.py)
- [x] **Unit Tests**
  - [NEW] [test_drawing_visual_commands.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/commands/test_drawing_visual_commands.py)
  - [NEW] [test_stationary_section.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/movement/test_stationary_section.py)
  - [MODIFY] [test_hotspot_commands.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/commands/test_hotspot_commands.py)
  - [MODIFY] [test_scene_tree_model.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py)
  - [MODIFY] [test_drawing_visual_section.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py)
  - [MODIFY] [test_embedded_hotspot_section.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/hotspot/test_embedded_hotspot_section.py)
  - [MODIFY] [test_hotspot_inspector.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/test_hotspot_inspector.py)
  - [MODIFY] [test_ellipse_section.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/movement/test_ellipse_section.py)
  - [MODIFY] [test_player_inspector.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/player/test_player_inspector.py)
  - [MODIFY] [test_entrances_inspector.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/player/test_entrances_inspector.py)
  - [MODIFY] [test_entrance_detail_inspector.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/player/test_entrance_detail_inspector.py)
  - [MODIFY] [test_cutscene_step_inspector.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/test_cutscene_step_inspector.py)

### 3. Execution Log / Notes
- **WP1 Completed:** Added project compliance rule `P-DES-ARC-006` (`rules/compliance/designer/inspector_undo_command_rule.py`), unit tests (`tests/tools/compliance_rules/test_inspector_undo_command_rule.py`, 4/4 passed), regenerated `docs/engineering/guidelines/designer.md` (`DOC-GDL-001` passed), and confirmed `P-DES-ARC-006` detects 13 existing violations across `src/pacdesigner/inspector/` (including 3 in `drawing_inspector.py` and 1 in `patrol_section.py` calling `.undo_stack.push(...)` directly). Added failing TDD reproduction tests in `test_drawing_visual_section.py` and `test_embedded_hotspot_section.py` and verified all 3 fail against unfixed code.
- **WP2 Completed:** Created `src/pacdesigner/commands/drawing_visual_commands.py` (`UpdateDrawingDrawboxCommand`, `UpdateDrawingScaleCommand`, `UpdateDrawingSpeedCommand`), extended `UpdateDrawingAssetCommand` in `drawing_commands.py` for `AnimatedSpriteDrawingModel`, added `UpdateDrawingEmbeddedHotspotCommand` to `hotspot_commands.py`, exported all in `commands/__init__.py`, and deleted leaky raw mutators `update_drawing_properties` and `update_drawing_hotspot` from `DocumentContext`. Verified 29/29 targeted tests pass with 0 Ruff/Pyright errors.
- **WP3 Completed:** Routed Drawbox (`X1`/`Y1`/`X2`/`Y2` with aspect lock), Scale, Speed, Sprite Browse/Create Sprite, and Flip X/Y in `DrawingVisualSection`, obstacle commands in `DrawingInspector`, and Name/Walk-To in `EmbeddedHotspotSection` through `context.push_command(command=...)` with two-tier live preview (`valueChanged` -> transient model update + signal, `editingFinished` -> single atomic command preserving pre-preview origin). All 15 targeted unit tests (including WP1 reproduction tests) pass; Ruff and Pyright pass; `P-DES-ARC-006` reduced from 13 to 2 violations (remaining 2 in WP4: `patrol_section.py`, `stationary_section.py`).
- **WP4 Completed:** Added two-tier live canvas preview (`valueChanged` transient update + `editingFinished` origin-preserving atomic commit) across `HotspotInspector`, `EllipseMovementSection`, `StationaryMovementSection`, `PlayerInspector`, `EntrancesInspector`, `EntranceDetailInspector`, and `CutsceneStepInspector`, and routed `PatrolMovementSection` and `StationaryMovementSection` through `context.push_command(command=...)`. All 25 targeted unit tests pass.
- **WP5 Independent Read-Only Audit:** `research` subagent (`8af923ef-8f3d-4c21-b58e-42932f95beff`) verified AC-4, AC-5 (`P-DES-ARC-006` = 0 violations), `P-CDE-QT6-013`/`014`, and code hygiene, and caught 3 `None`-origin undo-symmetry edge cases (`StaticImageDrawingModel.drawbox=None`, `EmbeddedHotspotModel.walk_to=None`, `PlayerSceneModel.start_point=None`) plus missing widget-level tests for aspect-locked drawbox and sprite browse/create-sprite undo. All 4 audit findings were resolved (`has_old_drawbox`, `has_old_walk_to`, `_update_start` + explicit `_has_*_preview_origin` flags, and dedicated regression tests).

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** All Framework, Scene Designer, E2E, Tools, Scripts, Agent Skills, and Demo Game suites -> `poetry run python run_qa.py`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py` (Ruff Format, Ruff Lint, Pyright, ASE Static Compliance including `P-DES-ARC-006`, `P-CDE-QT6-013`, `DOC-GDL-001`)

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
  SUMMARY (115.49s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.29s)
  [PASS]  Ruff Lint Check (Framework) (0.34s)
  [PASS]  Pyright Type Check (Framework) (53.71s)
  [PASS]  ASE Static Compliance Check (56.69s)
  [PASS]  Pytest Functional (Framework) (70.50s)
  [PASS]  Pytest E2E (Scene Designer) (24.52s)
  [PASS]  Pytest E2E (Framework) (17.66s)
  [PASS]  Pytest Tools (66.28s)
  [PASS]  Pytest Repository Scripts (16.34s)
  [PASS]  Pytest Agent Skills (81.65s)
  [PASS]  Ruff Format Check (Demo Game) (0.22s)
  [PASS]  Ruff Lint Check (Demo Game) (0.23s)
  [PASS]  Pyright Type Check (Demo Game) (8.70s)
  [PASS]  Pytest Functional (Demo Game) (18.37s)
  [PASS]  Pytest Compliance (Demo Game) (15.32s)
========================================================================
  Full log saved to: C:\ieu\projects\pointAndClick\build\qa_last_run.log
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 4 user turns / 74 agent steps
- **Phases (Tools & Turns):** Prep: 17 tools (2 user turns) | Impl: 192 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 20 calls (before first code edit) | Prep Orient: 17 calls
- **Total Tool Invocations:** 209
- **Top Tools:** `read_file`: 61 (29.2%), `edit_file`: 50 (23.9%), `run_command`: 29 (13.9%), `update_focus`: 24 (11.5%), `call_mcp_tool`: 22 (10.5%)
- **Code Churn:** +2432 / -959 lines (Net: +1473, Total: 3391 across 32 files)
- **Read-to-Write Ratio:** 1.10 | **AST-to-View Ratio:** 0.36 | **Targeted Inspection Ratio:** 0.38

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `drawing_visual_section.py` (6 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/drawing_visual_section.py`
  - `cutscene_step_inspector.py` (6 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/cutscene_step_inspector.py`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (6x on 'drawing_visual_section.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (6x on 'cutscene_step_inspector.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (20 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 Multiple failed commands detected (3 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (9 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- **Explicit Sentinel Flags for Nullable Preview Baselines (`P-CDE-QT6-013`):** When implementing two-tier live preview (`valueChanged` -> `editingFinished`) on optional model fields (`T | None`), never use `self._preview_origin is None` as the "uninitialized" sentinel; track an explicit boolean `_has_*_preview_origin: bool` and pass `has_old_*=True` (or restore `None` before command instantiation) so `undo()` cleanly restores `None`.
- **Single-Pass Rule Verification on Existing Codebase:** Running new static AST rules (`P-DES-ARC-006`) against the live codebase immediately after WP1 surfaced 4 additional legacy `.undo_stack.push(...)` violations (`drawing_inspector.py`, `patrol_section.py`) beyond the original bug report, enabling complete cleanup within the same task.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-343-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

