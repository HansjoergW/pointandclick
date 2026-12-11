---
id: DOC-E2E-FIDELITY-AUDIT-2026
title: E2E Test Fidelity Audit Report (All DSN and FW Specs)
type: general
status: approved
description: Read-only fidelity audit of E2E test coverage across all 19 active Designer (DSN-*) and Framework (FW-*) Spec documents, documenting claimed vs. genuinely verified constraints, systemic driver bypasses, and remediation tasks TASK-299 to TASK-302.
tags: [documentation, engineering, report, e2e, testing, audit, quality]
---

# E2E Test Fidelity Audit Report (All `DSN-*` & `FW-*` Specs)

> **Scope:** Read-only audit of all **19** Spec documents with claimed E2E coverage in [dsn/e2e_coverage.yaml](../../product/usecases/dsn/e2e_coverage.yaml) and [fw/e2e_coverage.yaml](../../product/usecases/fw/e2e_coverage.yaml).
> *Excluded:* `DSN-CUTSCENE-EDITOR` (remediated in `TASK-297`) and `FW-LPC-CLI` (0 claimed covered).
> **Remediation Tasks:** [TASK-299](../tasks/planned/TASK-299-enforce-e2e-fidelity-compliance-harden-shared-drivers-and-remediate-dsn-command-undo-and-dsn-shell.md), [TASK-300](../tasks/planned/TASK-300-remediate-designer-core-authoring-e2e-coverage-dsn-hierarchy-dsn-inspector-dsn-canvas.md), [TASK-301](../tasks/planned/TASK-301-remediate-designer-workspace-and-tooling-e2e-coverage-dsn-project-io-dsn-preview-runner-dsn-lpc-sprite-creator.md), [TASK-302](../tasks/planned/TASK-302-remediate-framework-runtime-and-platform-e2e-coverage-all-11-fw-specs-and-lock-strict-compliance.md).

---

## 1. Executive Summary

The fidelity gap discovered in `DSN-CUTSCENE-EDITOR` (`TASK-297`) is a systemic pattern affecting every audited Spec document, most severely in `pacdesigner` (`DSN-*`).

| Context | Specs Audited | Claimed `covered` Constraints | Genuinely E2E-Verified | True Fidelity |
| :--- | :---: | :---: | :---: | :---: |
| **Designer (`DSN-*`)** | 8 | 238 | ~54 | **~23%** |
| **Framework (`FW-*`)** | 11 | 99 | ~41 | **~41%** |
| **Total** | **19** | **337** | **~95** | **~28%** |

### Per-Spec Scorecard

| Spec Document | Verdict | Claimed `covered` | Genuinely Verified | Primary Failure Mode |
| :--- | :--- | :---: | :---: | :--- |
| [DSN-COMMAND-UNDO.md](../../product/specs/dsn/DSN-COMMAND-UNDO.md) | `SIGNIFICANT GAPS` | 8 | 0 (0%) | `ctx.push_command()`, `undo_stack.undo()`, `_manipulator.nudge()`, direct `eventFilter()` |
| [DSN-CANVAS.md](../../product/specs/dsn/DSN-CANVAS.md) | `SIGNIFICANT GAPS` | 100 | 18 (18%) | 52 constraints rubber-stamped via `assert not img.isNull()`; private manipulator/selection bypasses |
| [DSN-HIERARCHY.md](../../product/specs/dsn/DSN-HIERARCHY.md) | `SIGNIFICANT GAPS` | 28 | 5 (18%) | Private `_create_*`/`_delete_*`/`_add_*` handler calls bypassing `QMenu`; forced `_context.set_selection()` |
| [DSN-PREVIEW-RUNNER.md](../../product/specs/dsn/DSN-PREVIEW-RUNNER.md) | `SIGNIFICANT GAPS` | 11 | ~2 (18%) | `QProcess.start` fully mocked (4 runtime constraints never run); dialog bypassed via `coord._preview_config` |
| [DSN-INSPECTOR.md](../../product/specs/dsn/DSN-INSPECTOR.md) | `SIGNIFICANT GAPS` | 43 | 11 (26%) | Direct `_on_add_component`/`_on_remove_component` & signal emits; standalone picker instantiation; rubber-stamped forms |
| [DSN-PROJECT-IO.md](../../product/specs/dsn/DSN-PROJECT-IO.md) | `SIGNIFICANT GAPS` | 22 | ~6 (27%) | Manual `clean_staged_scene()` without saving; bare `DocumentContext()`; direct `_on_external_file_modified()` |
| [DSN-LPC-SPRITE-CREATOR.md](../../product/specs/dsn/DSN-LPC-SPRITE-CREATOR.md) | `SIGNIFICANT GAPS` | 14 | ~5 (36%) | Detached widgets + manually wired signals; `skeleton` & Extended mode filters never actually tested |
| [DSN-SHELL.md](../../product/specs/dsn/DSN-SHELL.md) | `MODERATE GAPS` | 12 | ~7 (58%) | `undo()`/`redo()` bypass toolbar actions; partial menu/pane/toolbar zone assertions |
| [FW-NARRATIVE-CUTSCENES.md](../../product/specs/fw/FW-NARRATIVE-CUTSCENES.md) | `SIGNIFICANT GAPS` | 5 | 1 (20%) | `UiAppDriver.choose_dialog_option()` reimplements the engine's Ink loop inside the test driver |
| [FW-INTERACTION-INVENTORY.md](../../product/specs/fw/FW-INTERACTION-INVENTORY.md) | `SIGNIFICANT GAPS` | 12 | 3 (25%) | Direct `inventory_ui.select_item()` & `hotspot_action_registry.dispatch()`; zero matching item-on-hotspot tests |
| [FW-SCENE-RENDERING.md](../../product/specs/fw/FW-SCENE-RENDERING.md) | `SIGNIFICANT GAPS` | 12 | 4 (33%) | `PACGameplayView.on_draw()` is a no-op headless (`_render_if_headed()`); `visible_if` & parallax untested |
| [FW-UI-HUD.md](../../product/specs/fw/FW-UI-HUD.md) | `SIGNIFICANT GAPS` | 9 | 3 (33%) | `SaveLoadModalUI` never opened; `PauseModalUI` buttons never clicked; click-consumption & sim-freeze unasserted |
| [FW-I18N.md](../../product/specs/fw/FW-I18N.md) | `MODERATE GAPS` | 5 | 2 (40%) | Calls `context.loc` directly without touching any UI/narrative; flat YAML invalidates `001-C-003` implicit claim |
| [FW-SAVEGAME.md](../../product/specs/fw/FW-SAVEGAME.md) | `MODERATE GAPS` | 7 | 3 (43%) | `SaveMetadataModel` never read; inventory never mutated before reload; driver short-circuits empty slot load |
| [FW-NAVIGATION-MOVEMENT.md](../../product/specs/fw/FW-NAVIGATION-MOVEMENT.md) | `MODERATE GAPS` | 9 | 4 (44%) | Obstacle never intersected or clicked inside; `Direction` never asserted; mid-walk interruption never triggered |
| [FW-VIEWPORT-CAMERA.md](../../product/specs/fw/FW-VIEWPORT-CAMERA.md) | `MODERATE GAPS` | 9 | 4 (44%) | Never clicks while zoomed (`004-C-003`); zoom clamping allows void (`[0,640]`); `duration=0.0` skips interpolation |
| [FW-AUDIO.md](../../product/specs/fw/FW-AUDIO.md) | `MODERATE GAPS` | 10 | 5 (50%) | Manually calls `set_ducking(ducked=False)` instead of auto-restore; `-1 <= pan <= 1` tautology |
| [FW-ENGINE-BOOTSTRAP.md](../../product/specs/fw/FW-ENGINE-BOOTSTRAP.md) | `MODERATE GAPS` | 12 | 6 (50%) | Config override uses identical default path; 1/6 registries via direct dispatch; priority ordering untested |
| [FW-CLI.md](../../product/specs/fw/FW-CLI.md) | `MODERATE GAPS` | 9 | 6 (67%) | `pac preview` only checks `--help` text; scene-ID precedence & valid `sprite build` untested |

---

## 2. Systemic Root Causes (Shared Driver & Test Anti-Patterns)

1. **Designer Driver UI Bypasses (`tests/functional/e2e/pacdesigner/support/`):**
   - `ShellDriverMixin`: `undo()`/`redo()` call `undo_stack.undo()/redo()` directly (not toolbar/menu `QAction`s); `add_hotspot_via_command()` & `delete_walkbox_vertex()` call `ctx.push_command()`; `trigger_undo_shortcut_in_inspector()` calls `_undo_filter.eventFilter()` directly instead of `QApplication.sendEvent` / `qtbot.keyClick`.
   - `HierarchyDriverMixin`: `select_tree_item()` forces `_context.set_selection()` directly; context-menu helpers invoke private `_create_scenery_hotspot()`, `_prompt_add_drawing()`, `_delete_drawing()`, `_add_layer()` instead of opening/triggering `QMenu` actions.
   - `CanvasDriverMixin`: `select_vertices()` mutates private `_manipulator._selected_indices`, and `drag_selection()` calls `_manipulator.nudge()` with zero mouse events.
   - `PreviewDriverMixin`: mocks `QProcess.start` (preventing runtime preview verification) and bypasses `RunConfigurationDialog` wiring by manually assigning `coord._preview_config`.
   - `InspectorDriverMixin`: calls `_on_add_component()`, `_on_remove_component()`, `_on_add_entrance()` directly and instantiates scoped pickers standalone instead of clicking Inspector buttons.
2. **Framework Driver Runtime Bypasses (`tests/functional/e2e/pacframework/support/`):**
   - `UiAppDriver.choose_dialog_option()` reimplements the engine's Ink choice/event loop inside the test driver (`story.choose_choice_index()` -> `parse_ink_events()` -> `ink_event_registry.dispatch()`).
   - `GameplayAppDriver._render_if_headed()` skips `PACGameplayView.on_draw()` entirely in headless mode (`headed=False`), leaving rendering, depth sorting, and parallax unexecuted.
   - `UiAppDriver.select_inventory_item()` calls `DefaultInventoryUI.select_item()` directly instead of clicking an inventory slot.
   - `PlatformAppDriver.load_from_slot()` short-circuits `if not self.slot_exists(...)` before publishing `LoadGameRequestedEvent`.
3. **Tautological / Vacuous Assertions:**
   - `assert not img.isNull()` used to claim 52 visual/rendering constraints in `DSN-CANVAS` (`UC-DSN-013`).
   - `assert barrel.movement.radius_x >= 1` when initial `radius_x == 30` (`DSN-CANVAS`).
   - `assert isinstance(player_children, list)` (`DSN-HIERARCHY`).
   - `custom_scenes_dir` set to the exact same path as the convention default (`FW-ENGINE-BOOTSTRAP`).
   - `assert -1.0 <= far_pan <= 1.0` (`FW-AUDIO`) and `0.0 <= cam_pos.x <= 640.0` at `zoom=1.5` (`FW-VIEWPORT-CAMERA`).
   - `assert "key_secondary" in driver.inventory_items` without removing it before loading a save (`FW-SAVEGAME`).
4. **False `implicit` Claims in `e2e_coverage.yaml`:**
   - `FW-NARRATIVE-CUTSCENES-004-C-003` (`CHANGE_SCENE` deferral) claimed implicit in `UC-FW-008`, which contains no `CHANGE_SCENE` event.
   - `FW-NAVIGATION-MOVEMENT-003-C-003` (mid-walk path replacement) claimed implicit in `UC-FW-006`, which waits until the player stops before the second click.
   - `FW-I18N-001-C-003` (recursive dot-flattening) claimed implicit, but the sandbox YAML writes pre-flattened keys.
   - `FW-SCENE-RENDERING-003-C-001` & `004-C-003` claimed implicit, but `on_draw()` never runs headless.

---

## 3. Detailed Findings by Spec Document

### A. Designer Specs (`DSN-*`)

#### `DSN-COMMAND-UNDO` (0 / 8 genuinely verified)
- **`002-C-001`, `002-C-002`, `003-C-001`, `003-C-002`** (`test_e2e_command_undo_and_forwarding.py`): `add_hotspot_via_command()` and `delete_walkbox_vertex()` push commands directly via `_context.push_command(...)`; `undo()`/`redo()` call `undo_stack.undo()/redo()` directly.
- **`001-C-001`, `001-C-002`** (`test_e2e_walkbox_manipulation.py`): `select_vertices()` mutates `_manipulator._selected_indices`; `drag_selection()` calls `_manipulator.nudge()` without mouse events.
- **`004-C-001`, `004-C-002`** (`test_e2e_command_undo_and_forwarding.py`): Calls `_undo_filter.eventFilter(target, event)` directly instead of dispatching via Qt event delivery.

#### `DSN-CANVAS` (18 / 100 genuinely verified)
- *Already genuinely verified (18):* `001-C-001`, `001-C-003`, `003-C-001` (via `UC-DSN-014`), `007-C-001`, `009-C-001`, `010-C-002..004`, `010-C-006..007`, `010-C-011..012`, `011-C-003`, `013-C-002`, `014-C-004`, `015-C-003`, `016-C-002`, `016-C-004`.
- **`005-C-002`, `006-C-001..003`, `008-C-003..013`, `009-C-003..015`, `015-C-002`, `016-C-003`** (`test_e2e_canvas_viewport_and_guides.py`, `UC-DSN-013`): 52 constraints claimed across ~170 LOC, mostly asserted via `assert not img.isNull()`; patrol/ellipse/fallback gizmos (`006-C-001..003`) are never instantiated.
- **`004-C-001`, `004-C-002`, `008-C-001`, `008-C-002`** (`test_e2e_walkbox_manipulation.py`, `test_e2e_editor_pane_manipulation.py`, `test_e2e_movement_editing.py`): Hotspot resize handles (`004-C-002`) claimed by walkbox-only test; hotspot body drag (`004-C-001`) never asserts coordinate changes; `GamePane` depth sort (`008-C-001`) and foreground toggle (`008-C-002`) never touched.
- **`010-C-009/010/013`, `011-C-006..010`, `012-C-001..009`, `013-C-001/003..007`, `014-C-002`** (`test_e2e_canvas_pins_and_gizmos.py`, `UC-DSN-014`): Ellipse drag asserts tautological `radius_x >= 1` (initial 30); altitude/`radius_y`/anchor/Inspector sync untested; walk-to pin only single-clicked + nudged 1px (no Shift multi-select, drag, Shift+5px nudge, or Inspector edit); `player_elem_after._selected = True` mutated directly (`014-C-002`).
- **`001-C-004`, `002-C-001`, `007-C-004`, `015-C-001`, `016-C-005`**: Missing assertions on Y-axis parity, blocked canvas selection on entity click, zoom-invariant handle hit tolerance, and pinned vs. unpinned zoom/pan parity.

#### `DSN-HIERARCHY` (5 / 28 genuinely verified)
- *Already genuinely verified (5):* `001-C-010`, `003-C-001`, `003-C-004`, `003-C-007`, `003-C-009` (via `UC-DSN-002`).
- **`001-C-003`, `001-C-005`**: Only hovers canvas `(0, 0)`, never clicks passive item or empty canvas.
- **`001-C-007`**: Vacuous `assert isinstance(player_children, list)`.
- **`002-C-001`, `002-C-002`**: Direct `context.update_hotspot_properties(...)` bypass; `undo(); redo()` has zero assertions on tree titles/counts.
- **`001-C-011/012`, `005-C-001/002`, `006-C-001/002`**: All creation/deletion/layer steps call private `SceneTreeView` handlers (`_create_scenery_hotspot`, `_prompt_add_drawing`, `_delete_drawing`, `_add_layer`) and mock `AddDrawingDialog` or mutate `scenery.layers` directly.

#### `DSN-INSPECTOR` (11 / 43 genuinely verified)
- *Already genuinely verified (11):* `001-C-001`, `001-C-002`, `003-C-001`, `003-C-002`, `004-C-002`, `004-C-003`, `006-C-001`, `006-C-002`, `009-C-003`, `011-C-001`, `012-C-001`.
- **`004-C-006`, `003-C-003`, `008-C-001`, `009-C-001`, `010-C-001`**: Drawbox spinners/aspect ratio, hotspot polygon detail, environment foreground/picker, player start/perspective editing, and component registry priority are never exercised.
- **`005-C-002`, `005-C-003`**: Only asserts `not w._movement_box.isHidden()`, mutates `drawing.movement` directly, never edits Patrol or Ellipse forms.
- **`007-C-001..007`**: Pickers instantiated standalone; audio Play button never clicked; `AnimationPreviewWidget` only checked `is not None`; LPC dialog mocked to return `Rejected (0)`.
- **`004-C-007`, `013-C-001`, `009-C-002`, `006-C-004`, `011-C-002`**: Direct `_on_add_component`/`_on_remove_component`/`_on_add_entrance` calls and direct `context.vertex_selected.emit(2)`.
- **`004-C-005`, `013-C-003`**: Focus/scroll to `:obstacle`/`:audio` sub-sections never asserted.

#### `DSN-PROJECT-IO` (~6 / 22 genuinely verified)
- *Already genuinely verified (~6):* `002-C-002`, `003-C-001`, `004-C-001`, `004-C-004`, `005-C-001`, `006-C-001`.
- **`006-C-004`** (`test_workspace_lifecycle_e2e.py`): Never saves; manually calls `staging_manager.clean_staged_scene(...)`.
- **`006-C-007`** (`test_e2e_project_io_persistence.py`): Instantiates bare `DocumentContext()` without `MainWindow`.
- **`006-C-005`, `006-C-006`**: Calls private `_on_external_file_modified()` (never edits file on disk / `QFileSystemWatcher`) and `prepare_scene_switch()` directly.
- **`005-C-002`, `005-C-004`**: Mutates `canvas_pane._zoom = 1.75` directly; never asserts restored zoom/pan/guides on reopened window or non-blocking warning for nonexistent entity.
- **`001-C-001`, `002-C-001`, `002-C-003`**: Fixture injects `project_root`; `"[" in saved_text` instead of `[x, y]` flow validation; never validates saved YAML against `scene.schema.json`.

#### `DSN-PREVIEW-RUNNER` (~2 / 11 genuinely verified)
- **`002-C-001`, `003-C-001`, `003-C-002`, `004-C-002`**: `QProcess.start` is mocked, so exit suppression, ESC suppression, HUD suppression, and engine state restoration never execute.
- **`001-C-001..003`**: Calls `action_run_preview()` / `_runner._on_finished(1)` directly; mocks `action_stop_preview` on window close.
- **`005-C-001`, `005-C-003`**: Instantiates `RunConfigurationDialog` directly, mocks `exec()`, manually assigns `coord._preview_config`, never tests custom coordinates or dialog UI restore.

#### `DSN-LPC-SPRITE-CREATOR` (~5 / 14 genuinely verified)
- *Already genuinely verified (~5):* `002-C-001` (mostly), `002-C-003`, `003-C-001`, `004-C-002`, `005-C-003`.
- **`001-C-001`**: Never triggers menu, toolbar, or Inspector button; manually wires detached `DrawingVisualSection` + `LpcSpriteCreatorDialog` signals and calls `_on_export_clicked()`.
- **`003-C-002`, `003-C-003`**: Creates `skeleton` asset and logs selecting it, but never selects/asserts it; Extended mode never tests filtering out non-extended assets.
- **`005-C-001`, `005-C-002`**: Mocks `_run_lpcg_build`; never verifies canonical LPC frame coordinates in `<id>.yaml`.

#### `DSN-SHELL` (~7 / 12 genuinely verified)
- **`003-C-008`**: `driver.undo()`/`redo()` bypass toolbar `QAction`s.
- **`002-C-001..003`, `003-C-003`, `003-C-007`**: Partial checks (only `File` menu internals inspected, only 4 actions checked disabled on empty state, only `guide` pane toggled, zones 5–6 uninspected, shortcuts never dispatched).

---

### B. Framework Specs (`FW-*`)

#### `FW-NARRATIVE-CUTSCENES` (1 / 5 genuinely verified)
- *Already genuinely verified (1):* `005-C-001`.
- **`001-C-002`, `003-C-001`**: `UiAppDriver.choose_dialog_option()` bypasses engine choice handling by driving `ink_runner.story`, `parse_ink_events()`, `ink_event_registry.dispatch()`, and `dialog_ui.show_dialog()` directly; `IndexError` test asserts the driver's own bounds check. Only `ADD_ITEM` of 13 built-in Ink events is hit.
- **`004-C-001`, `004-C-003` (implicit)**: Direct `trigger_dialog_or_knot()` call; no `CHANGE_SCENE` event exists in `UC-FW-008`.
- **`005-C-002`**: `camera_zoom`, `camera_reset`, `return_to_origin`, `pause_entity`, `resume_entity` unverified. (`005-C-005` & `005-C-006` unlisted in `e2e_coverage.yaml`.)

#### `FW-INTERACTION-INVENTORY` (3 / 12 genuinely verified)
- *Already genuinely verified (3):* `002-C-001`, `002-C-003`, `006-C-001`.
- **`005-C-001`**: Calls `inventory_ui.select_item()` directly; only tests an *unmatched* item, never exercising any of the 4 matching `use_*` resolution patterns.
- **`003-C-003`**: Calls `hotspot_action_registry.dispatch()` directly, bypassing `InteractionCoordinator` and `HotspotInteractedEvent`.
- **`001-C-002`, `001-C-003`, `003-C-002`, `006-C-002`**: Overlapping hotspot priority, `target_entity_id`/embedded hotspots, `audio:`/prefix precedence, and 8 of 9 `GameCommand`s untested.

#### `FW-SCENE-RENDERING` (4 / 12 genuinely verified)
- *Already genuinely verified (4):* `001-C-002`, `001-C-003`, `003-C-002`, `005-C-001`.
- **Systemic:** `GameplayAppDriver._render_if_headed()` skips `PACGameplayView.on_draw()` when headless (`headed=False`), leaving `002-C-001/002`, `003-C-001` (implicit), and `004-C-003` (implicit) unexecuted.
- **`002-C-003`**: `visible_if` conditional visibility never tested.
- **`005-C-002`, `005-C-003`**: `get_player_action()` synthesizes `"walk"`/`"wait"` when `current_action is None`; directional keys and 3-tier fallback chain never verified.

#### `FW-UI-HUD` (3 / 9 genuinely verified)
- *Already genuinely verified (3):* `001-C-001`, `002-C-001`, `004-C-003`.
- **`002-C-003`**: `SaveLoadModalUI` never opened; no `PauseModalUI` button clicked.
- **`004-C-001`**: `inventory_ui.select_item()` bypasses `InventoryLayout` hit-testing and tooltips.
- **`001-C-003`, `002-C-002`**: Click consumption (no leak to `SceneSection`) and background simulation freeze during modal updates are never asserted.

#### `FW-AUDIO` (5 / 10 genuinely verified)
- *Already genuinely verified (5):* `001-C-001`, `001-C-002`, `002-C-002`, `003-C-002`, `004-C-002`.
- **`004-C-001`**: Manually calls `play_voice(...)` and `set_ducking(ducked=False)` — automatic ducking restoration is never tested.
- **`003-C-003`**: Tautological `assert -1.0 <= far_pan <= 1.0`.
- **`003-C-001`, `003-C-004`, `002-C-001`**: No dynamic emitter (`target_entity_id`), no `smoothstep`/`exponential`, no `# START_EMITTER`/`# STOP_EMITTER`, no shorthand/legacy `bgm`.

#### `FW-SAVEGAME` (3 / 7 genuinely verified)
- *Already genuinely verified (3):* `002-C-001` (core), `003-C-001` (core), `003-C-003` (core).
- **`001-C-001`**: Never reads or asserts `SaveMetadataModel` fields.
- **`001-C-002`**: `key_secondary` never removed before load (false-positive inventory check); `player_facing` & `custom_data` unasserted.
- **`003-C-003`**: `PlatformAppDriver.load_from_slot()` short-circuits missing-slot check before publishing `LoadGameRequestedEvent`.

#### `FW-I18N` (2 / 5 genuinely verified)
- *Already genuinely verified (2):* `001-C-001`, `002-C-001` (core).
- **`003-C-001`**: Calls `context.loc` directly without testing any HUD, dialog, item, or scene localization update.
- **`001-C-003` (implicit)**: Sandbox uses pre-flattened YAML keys rather than nested dicts / `{"text": ...}` leaves.

#### `FW-ENGINE-BOOTSTRAP` (6 / 12 genuinely verified)
- *Already genuinely verified (6):* `001-C-001`, `002-C-001`, `003-C-001`, `003-C-002`, `004-C-002`, `006-C-001`.
- **`002-C-002`**: Override path equals default convention path; `boot_runtime()` not called with overridden config.
- **`005-C-002`**: Direct `hotspot_action_registry.dispatch()` (1 of 6 registries).
- **`006-C-002`, `001-C-003`**: Priority ordering & Pydantic `ValidationError` untested.

#### `FW-VIEWPORT-CAMERA` (4 / 9 genuinely verified)
- *Already genuinely verified (4):* `001-C-001`, `002-C-001`, `002-C-002`, `004-C-002`.
- **`004-C-003`**: Never clicks while zoomed (resets zoom immediately after zooming).
- **`003-C-002`**: Asserts `[0, 640] x [0, 360]` instead of void-free clamping `[213.33, 426.67] x [120, 240]`.
- **`004-C-001`**: Uses `duration=0.0`, skipping smooth zoom interpolation.

#### `FW-NAVIGATION-MOVEMENT` (4 / 9 genuinely verified)
- *Already genuinely verified (4):* `001-C-002`, `002-C-001`, `003-C-001`, `003-C-002`.
- **`001-C-003`**: 4-way `Direction` facing never asserted.
- **`002-C-002`, `002-C-001`**: Obstacle never clicked inside or intersected by the player's straight vertical path (80px left of obstacle).
- **`003-C-003` (implicit)**: Waits for player to stop before second click (no mid-walk interruption).

#### `FW-CLI` (6 / 9 genuinely verified)
- *Already genuinely verified (6):* `001-C-001..003`, `002-C-001..003` (`pac --help`, `--version`, `info`, `schema export`).
- **`003-C-001`, `003-C-002`**: Only checks `pac preview --help` and missing-scene error; never tests `--state-file`, `--scene-file`, or scene-ID precedence.
- **`004-C-001`**: Only tests missing `output_path` error; never tests valid `pac sprite build` or JSON input.
