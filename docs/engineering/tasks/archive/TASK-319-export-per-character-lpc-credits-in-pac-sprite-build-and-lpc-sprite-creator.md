---
id: TASK-319
title: Export Per-Character LPC Credits in pac sprite build and LPC Sprite Creator
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-319: Export Per-Character LPC Credits in pac sprite build and LPC Sprite Creator."
tags: [task, feature_implementation]
---

# TASK-319: Export Per-Character LPC Credits in pac sprite build and LPC Sprite Creator

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Parent / Deferred From: [TASK-249](../archive/TASK-249-implement-pac-lpc-setup-cli-command.md)
  - Specifications: [FW-LPC-CLI.md](../../../product/specs/fw/FW-LPC-CLI.md), [FW-CLI.md](../../../product/specs/fw/FW-CLI.md), [DSN-LPC-SPRITE-CREATOR.md](../../../product/specs/dsn/DSN-LPC-SPRITE-CREATOR.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `a1fdfd79-e15e-432b-9824-b943b65ce60b`
  - **Implementation Conversation ID:** `a1fdfd79-e15e-432b-9824-b943b65ce60b`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-319-thoughts.md](../../../scratch/TASK-319-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-319-preparation-logs.zip](./TASK-319-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-319-logs.zip](./TASK-319-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-319-retro-logs.zip](./TASK-319-retro-logs.zip) (Optional)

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
Resolve and export per-character LPC attribution credits (`<character_id>_credits.csv` and `<character_id>_credits.txt`) whenever a character spritesheet is generated via `pac sprite build`, `pac lpc-creator` / Scene Designer `LPC Sprite Creator`, or `pac lpc setup` example generation. By matching each selected `::` layer path (normalized to POSIX `/` with parent-folder prefix fallback) against `<assets-dir>/CREDITS.csv`, exported characters automatically carry the required CC-BY-SA 3.0 / GPL 3.0 author, license, and source URL attributions for compliant redistribution.

### 2. Functional & Technical Acceptance Criteria
- [x] A shared pure-Python resolver (`src/pacframework/core/assets/lpc_credits.py`) normalizes `::` layer paths (and backslash/POSIX variants) to POSIX `/` relative paths and resolves matching rows in `<assets_dir>/CREDITS.csv` using exact path match first, then stem without `.png`, then parent-folder prefix fallback (`a/b/c` → `a/b` → `a`), deduplicating matched entries while preserving layer order.
- [x] Exporting character credits writes both `<character_id>_credits.csv` (canonical columns `filename,notes,authors,licenses,urls` with LF line endings) and `<character_id>_credits.txt` (human-readable attribution summary with character ID, matched attributions, and an explicit `Unmatched Layers` section when any layers had no match).
- [x] When `<assets_dir>/CREDITS.csv` is missing, empty, or lacks required headers (`filename`, `authors`), export emits a clear warning, skips writing credit files, and allows spritesheet/manifest export to succeed.
- [x] When one or more selected layers cannot be matched in `CREDITS.csv`, export emits a warning listing the unmatched layers, writes `<character_id>_credits.csv` (with all matched entries) and `<character_id>_credits.txt` (including the `Unmatched Layers` section), and succeeds.
- [x] `pac sprite build -c <config>` exports `<character_id>_credits.csv` and `<character_id>_credits.txt` alongside `<character_id>.yaml` in `output_png.parent`, printing exported paths to stdout and any missing-CSV or unmatched-layer warnings to stderr.
- [x] `pac lpc setup` example generation (`example_detective`, `example_elder`) exports `<character_id>_credits.csv` and `<character_id>_credits.txt` alongside each example's spritesheet and manifest under `<assets_dir>/examples/<character_id>/`.
- [x] Scene Designer `LPC Sprite Creator` (`export_sprite` and `LpcSpriteCreatorDialog`) exports `<character_id>_credits.csv` and `<character_id>_credits.txt` into `output_dir`, exposes `credits_csv_path`, `credits_txt_path`, `unmatched_credit_layers`, and `credits_skipped_reason` on `ExportResult`, and reports exported credit files (or skip/unmatched warnings) in the completion dialog.
- [x] Layer isolation (`P-DES-ARC-001-C-02`, `P-ARC-LAY-005`, `P-ARC-LAY-008`) is strictly preserved: `pacdesigner` imports `pacframework.core.assets.lpc_credits` and never imports `paccli`.
- [x] E2E test `tests/functional/e2e/pacdesigner/test_lpc_sprite_creator_e2e.py`, Use Case `UC-DSN-007-lpc-sprite-creator-export-and-assignment.md`, `docs/product/usecases/dsn/e2e_coverage.yaml`, `docs/product/usecases/fw/e2e_coverage.yaml`, and user docs (`cli-reference.md`, `lpc-sprite-creator.md`) are updated and synchronized.
- [x] All unit and E2E tests pass offline/headless and `poetry run python run_qa.py` passes with ≥90% coverage and zero compliance violations.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `F-FW-CLI-004-C-004` | Constraint | `pac sprite build` resolves `::` layers against `CREDITS.csv` and writes `<id>_credits.csv` & `<id>_credits.txt` (warn+skip if missing CSV, warn+list unmatched) | [x] | [x] | [x] |
| `F-FW-LPC-CLI-001-C-006` | Constraint | `pac lpc setup` example generation writes `<id>_credits.csv` & `<id>_credits.txt` for `example_detective` & `example_elder` | [x] | [x] | [x] |
| `F-DSN-LPC-SPRITE-CREATOR-005-C-004` | Constraint | `LPC Sprite Creator` export writes `<id>_credits.csv` & `<id>_credits.txt` and reports them in completion dialog | [x] | [x] | [x] |

#### Layer Allocation & Boundaries (`P-ARC-LAY-005`, `P-ARC-LAY-008`, `P-DES-ARC-001`)
- **Core Assets Layer (`src/pacframework/core/assets/lpc_credits.py`):** Pure-Python stdlib module (`csv`, `dataclasses`, `logging`, `pathlib`, `collections.abc`). Zero Arcade, PySide6, or Click dependencies. Serves as the Single Source of Truth (`P-DES-ARC-004`) shared by both `paccli` and `pacdesigner`.
- **CLI Layer (`src/paccli/commands/sprite.py`, `src/paccli/commands/lpc_setup.py`):** Calls `pacframework.core.assets.lpc_credits.export_lpc_character_credits(...)`.
- **Designer Layer (`src/pacdesigner/sprite_creator/exporter.py`, `src/pacdesigner/sprite_creator/dialog.py`):** Calls `pacframework.core.assets.lpc_credits.export_lpc_character_credits(...)` — zero imports from `paccli` (`P-DES-ARC-001-C-02`).
- **Surface Ownership:** Update `docs/product/specs/fw/surface_ownership.yaml` so `src/pacframework/core/assets` maps to `[FW-ENGINE-BOOTSTRAP, FW-LPC-CLI]`.

#### Data Model & Interface Specification
1. **`src/pacframework/core/assets/lpc_credits.py`** (exported via `src/pacframework/core/assets/__init__.py`):
   - Constants:
     - `LPC_CREDITS_CSV_FIELDNAMES: tuple[str, ...] = ("filename", "notes", "authors", "licenses", "urls")`
   - Frozen Keyword-Only Dataclasses (`@dataclass(frozen=True, kw_only=True)`):
     - `LpcCreditEntry(filename: str, notes: str, authors: str, licenses: str, urls: str)`
     - `LpcCreditsResolution(matched_entries: tuple[LpcCreditEntry, ...], unmatched_layers: tuple[str, ...])`
     - `LpcCreditsExportResult(csv_path: Path | None, txt_path: Path | None, matched_count: int, unmatched_layers: tuple[str, ...], skipped_reason: str | None = None)`
   - Public Functions (strictly keyword-only `*`):
     - `normalize_lpc_layer_path(*, layer_path: str) -> str` — converts `::` separators and Windows `\` to POSIX `/`, strips leading/trailing `/`, appends `.png` if no `.png` suffix.
     - `load_lpc_credits_index(*, credits_csv_path: Path) -> dict[str, LpcCreditEntry]` — reads `CREDITS.csv` via `csv.DictReader(f=handle)`, validates non-empty file and required headers (`filename`, `authors`), normalizes `filename` keys to POSIX `/` (stripped of leading/trailing `/`). Raises `ValueError` if missing, empty, or malformed.
     - `resolve_lpc_credits(*, layers: Sequence[str], credits_index: Mapping[str, LpcCreditEntry]) -> LpcCreditsResolution` — resolves each layer by checking in order: (1) normalized full path `a/b/c.png`, (2) path without `.png` (`a/b/c`), (3) parent folder prefixes (`a/b`, `a`). Deduplicates matched `LpcCreditEntry` by `entry.filename` preserving first-seen order; collects unmatched normalized layer paths.
     - `format_lpc_credits_txt(*, character_id: str, resolution: LpcCreditsResolution) -> str` — formats deterministic LF-terminated text containing header (`LPC Credits for <character_id>`), matched entries (`File`, `Authors`, `Licenses`, optional `URLs`/`Notes`), and an `Unmatched Layers` section if `resolution.unmatched_layers` is non-empty.
     - `export_lpc_character_credits(*, character_id: str, assets_dir: Path, layers: Sequence[str], output_dir: Path) -> LpcCreditsExportResult` — resolves `<assets_dir>/CREDITS.csv`; on missing/invalid CSV, logs warning and returns `LpcCreditsExportResult(csv_path=None, txt_path=None, matched_count=0, unmatched_layers=(), skipped_reason=...)`. Otherwise resolves layers, logs warning for unmatched layers, writes `<character_id>_credits.csv` (`csv.DictWriter(f=handle, fieldnames=LPC_CREDITS_CSV_FIELDNAMES, lineterminator="\n")`) and `<character_id>_credits.txt` (`encoding="utf-8", newline="\n"`), and returns `LpcCreditsExportResult`.
2. **`src/paccli/commands/sprite.py`**:
   - In `build_cmd(*, config_path: Path) -> None`: invoke `export_lpc_character_credits(character_id=character_id, assets_dir=Path(assets_dir), layers=[str(layer) for layer in layers], output_dir=output_png.parent)`. Echo warnings to stderr when `skipped_reason is not None` or `unmatched_layers` is non-empty; echo exported credit file paths to stdout when written.
3. **`src/paccli/commands/lpc_setup.py`**:
   - In `generate_example_spritesheets(...)`: invoke `export_lpc_character_credits(character_id=spec.character_id, assets_dir=assets_dir, layers=spec.layers, output_dir=char_dir)` after writing the manifest for each example character.
4. **`src/pacdesigner/sprite_creator/exporter.py`**:
   - Extend `ExportResult` (`@dataclass(frozen=True, kw_only=True)`):
     - `sheet_path: Path`
     - `definition_path: Path`
     - `manifest_path: Path`
     - `credits_csv_path: Path | None = None`
     - `credits_txt_path: Path | None = None`
     - `unmatched_credit_layers: tuple[str, ...] = ()`
     - `credits_skipped_reason: str | None = None`
   - In `export_sprite(...)`: call `export_lpc_character_credits(character_id=character_id, assets_dir=assets_dir, layers=layers, output_dir=output_dir)` and return populated `ExportResult`.
5. **`src/pacdesigner/sprite_creator/dialog.py`**:
   - Extract small helper `_format_export_summary(self, *, result: ExportResult) -> str` (per `CDE-PYT-021`) used by `_on_export_clicked` to list exported files including `credits_csv_path` / `credits_txt_path` and any skip/unmatched warnings.

#### Design Decisions & Patterns
- **Single Source of Truth (`P-DES-ARC-004`):** Centralizing credits parsing, prefix matching, and CSV/TXT formatting in `pacframework.core.assets.lpc_credits` prevents logic duplication across CLI and Designer while respecting `P-DES-ARC-001-C-02`.
- **Best-Effort Graceful Degradation:** Missing/invalid `CREDITS.csv` or custom unmatched layers never break spritesheet generation; warnings are logged/surfaced explicitly.
- **Keyword-Only & Builtin Compliance (`P-CDE-PYT-007`):** All public APIs use `*` keyword-only arguments; stdlib CSV calls use keyword arguments (`csv.DictReader(f=...)`, `csv.DictWriter(f=..., fieldnames=..., lineterminator="\n")`, `writer.writerow(rowdict=...)`); no `pyproject.toml` whitelist changes required.
- **Declarative Overrides & Behavior Suppression:** None required.

#### Target Files & Work Packages
- [x] **WP1: Core LPC Credits Resolver & Exporter Service + Mirrored Unit Tests**
  - Source: `src/pacframework/core/assets/lpc_credits.py` (NEW), `src/pacframework/core/assets/__init__.py` (MODIFY), `docs/product/specs/fw/surface_ownership.yaml` (MODIFY)
  - Tests: `tests/functional/unit/pacframework/core/assets/test_lpc_credits.py` (NEW — exact match, stem match, parent-folder prefix fallback, POSIX normalization, deduplication, missing/invalid CSV warn+skip, unmatched layers warn+list, CSV/TXT output format)
  - Gate: `poetry run pytest tests/functional/unit/pacframework/core/assets/test_lpc_credits.py` + `poetry run python run_qa.py --preflight` -> `git commit`
- [x] **WP2: CLI Integrations (`pac sprite build` & `pac lpc setup`) + Mirrored Unit Tests**
  - Source: `src/paccli/commands/sprite.py` (MODIFY), `src/paccli/commands/lpc_setup.py` (MODIFY)
  - Tests: `tests/functional/unit/paccli/commands/test_sprite.py` (MODIFY — `@pytest.mark.constraint("F-FW-CLI-004-C-004")`), `tests/functional/unit/paccli/commands/test_lpc_setup.py` (MODIFY — `@pytest.mark.constraint("F-FW-LPC-CLI-001-C-006")`)
  - Gate: `poetry run pytest tests/functional/unit/paccli/commands/test_sprite.py tests/functional/unit/paccli/commands/test_lpc_setup.py` + `poetry run python run_qa.py --preflight` -> `git commit`
- [x] **WP3: Scene Designer LPC Sprite Creator Integration + Mirrored Unit Tests**
  - Source: `src/pacdesigner/sprite_creator/exporter.py` (MODIFY), `src/pacdesigner/sprite_creator/dialog.py` (MODIFY)
  - Tests: `tests/functional/unit/pacdesigner/sprite_creator/test_exporter.py` (MODIFY), `tests/functional/unit/pacdesigner/sprite_creator/test_dialog.py` (MODIFY — `@pytest.mark.constraint("F-DSN-LPC-SPRITE-CREATOR-005-C-004")`)
  - Gate: `poetry run pytest tests/functional/unit/pacdesigner/sprite_creator/` + `poetry run python run_qa.py --preflight` -> `git commit`
- [x] **WP4: E2E Test, Use Cases, Spec Sync & User Documentation (`DOC-SPC-006`, `P-DOC-SPC-008`)**
  - Tests: `tests/functional/e2e/pacdesigner/test_lpc_sprite_creator_e2e.py` (MODIFY — verify `<id>_credits.csv` & `<id>_credits.txt` generation on export)
  - Docs/Specs: `docs/product/specs/fw/FW-CLI.md`, `docs/product/specs/fw/FW-LPC-CLI.md`, `docs/product/specs/dsn/DSN-LPC-SPRITE-CREATOR.md` (mark `IMPLEMENTED` / `tested: true` and sync hashes), `docs/product/usecases/dsn/UC-DSN-007-lpc-sprite-creator-export-and-assignment.md`, `docs/product/usecases/dsn/e2e_coverage.yaml`, `docs/product/usecases/fw/e2e_coverage.yaml`, `docs/user/framework/cli-reference.md`, `docs/user/designer/lpc-sprite-creator.md`
  - Gate: `poetry run pytest tests/functional/e2e/pacdesigner/test_lpc_sprite_creator_e2e.py` + `poetry run python -m tools.indexing` + `poetry run python run_qa.py --preflight` -> `git commit`
- [x] **WP5: Compliance, Independent Audit & Full Quality Gate**
  - Verification: `poetry run python run_qa.py` (Full monolithic QA gate) + independent read-only subagent audit against target specs/invariants/guidelines -> final atomic commit

#### Module Size Pre-Flight Check (`CDE-PYT-018` & `CDE-TST-011`)
| Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
| :--- | :--- | :---: | :---: | :--- |
| `src/pacframework/core/assets/lpc_credits.py` | Source | 0 (NEW) | +180 | Keep (≤500 LOC, Green Zone) |
| `src/pacframework/core/assets/__init__.py` | Source | 5 | +15 | Keep (≤500 LOC, Green Zone) |
| `src/paccli/commands/sprite.py` | Source | 137 | +25 | Keep (≤500 LOC, Green Zone) |
| `src/paccli/commands/lpc_setup.py` | Source | 391 | +10 | Keep (≤500 LOC, Green Zone) |
| `src/pacdesigner/sprite_creator/exporter.py` | Source | 171 | +20 | Keep (≤500 LOC, Green Zone) |
| `src/pacdesigner/sprite_creator/dialog.py` | Source | 285 | +25 | Keep (≤500 LOC, Green Zone; extract `_format_export_summary`) |
| `tests/functional/unit/pacframework/core/assets/test_lpc_credits.py` | Test | 0 (NEW) | +200 | Keep (≤500 LOC, Green Zone) |
| `tests/functional/unit/paccli/commands/test_sprite.py` | Test | 78 | +80 | Keep (≤500 LOC, Green Zone) |
| `tests/functional/unit/paccli/commands/test_lpc_setup.py` | Test | 271 | +35 | Keep (≤500 LOC, Green Zone) |
| `tests/functional/unit/pacdesigner/sprite_creator/test_exporter.py` | Test | 54 | +60 | Keep (≤500 LOC, Green Zone) |
| `tests/functional/unit/pacdesigner/sprite_creator/test_dialog.py` | Test | 29 | +45 | Keep (≤500 LOC, Green Zone) |
| `tests/functional/e2e/pacdesigner/test_lpc_sprite_creator_e2e.py` | Test (E2E) | 87 | +25 | Keep (≤500 LOC, Green Zone) |

- **ADR Reference:** None required (reuses established `core/assets` layer and pure-Python service pattern from `TASK-249`).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///path/to/guidelines).
*(If deviations were necessary, document them here explicitly with justification)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Core Assets LPC Credits (`src/pacframework/core/assets/`)**
  - [NEW] [lpc_credits.py](file:///C:/Users/hansj/.gemini/antigravity/worktrees/pointAndClick/start_session_endpoint/src/pacframework/core/assets/lpc_credits.py)
  - [MODIFY] [__init__.py](file:///C:/Users/hansj/.gemini/antigravity/worktrees/pointAndClick/start_session_endpoint/src/pacframework/core/assets/__init__.py)
  - [MODIFY] [surface_ownership.yaml](file:///C:/Users/hansj/.gemini/antigravity/worktrees/pointAndClick/start_session_endpoint/docs/product/specs/fw/surface_ownership.yaml)
- [x] **Component: CLI Commands (`src/paccli/commands/`)**
  - [MODIFY] [sprite.py](file:///C:/Users/hansj/.gemini/antigravity/worktrees/pointAndClick/start_session_endpoint/src/paccli/commands/sprite.py)
  - [MODIFY] [lpc_setup.py](file:///C:/Users/hansj/.gemini/antigravity/worktrees/pointAndClick/start_session_endpoint/src/paccli/commands/lpc_setup.py)
- [x] **Component: Scene Designer LPC Sprite Creator (`src/pacdesigner/sprite_creator/`)**
  - [MODIFY] [exporter.py](file:///C:/Users/hansj/.gemini/antigravity/worktrees/pointAndClick/start_session_endpoint/src/pacdesigner/sprite_creator/exporter.py)
  - [MODIFY] [dialog.py](file:///C:/Users/hansj/.gemini/antigravity/worktrees/pointAndClick/start_session_endpoint/src/pacdesigner/sprite_creator/dialog.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] [test_lpc_credits.py](file:///C:/Users/hansj/.gemini/antigravity/worktrees/pointAndClick/start_session_endpoint/tests/functional/unit/pacframework/core/assets/test_lpc_credits.py)
  - [MODIFY] [test_sprite.py](file:///C:/Users/hansj/.gemini/antigravity/worktrees/pointAndClick/start_session_endpoint/tests/functional/unit/paccli/commands/test_sprite.py)
  - [MODIFY] [test_lpc_setup.py](file:///C:/Users/hansj/.gemini/antigravity/worktrees/pointAndClick/start_session_endpoint/tests/functional/unit/paccli/commands/test_lpc_setup.py)
  - [MODIFY] [test_exporter.py](file:///C:/Users/hansj/.gemini/antigravity/worktrees/pointAndClick/start_session_endpoint/tests/functional/unit/pacdesigner/sprite_creator/test_exporter.py)
  - [MODIFY] [test_dialog.py](file:///C:/Users/hansj/.gemini/antigravity/worktrees/pointAndClick/start_session_endpoint/tests/functional/unit/pacdesigner/sprite_creator/test_dialog.py)

- [x] **E2E Tests & Documentation**
  - [MODIFY] [test_lpc_sprite_creator_e2e.py](file:///C:/Users/hansj/.gemini/antigravity/worktrees/pointAndClick/start_session_endpoint/tests/functional/e2e/pacdesigner/test_lpc_sprite_creator_e2e.py)
  - [MODIFY] [UC-DSN-007-lpc-sprite-creator-export-and-assignment.md](file:///C:/Users/hansj/.gemini/antigravity/worktrees/pointAndClick/start_session_endpoint/docs/product/usecases/dsn/UC-DSN-007-lpc-sprite-creator-export-and-assignment.md)
  - [MODIFY] [e2e_coverage.yaml (dsn)](file:///C:/Users/hansj/.gemini/antigravity/worktrees/pointAndClick/start_session_endpoint/docs/product/usecases/dsn/e2e_coverage.yaml)
  - [MODIFY] [e2e_coverage.yaml (fw)](file:///C:/Users/hansj/.gemini/antigravity/worktrees/pointAndClick/start_session_endpoint/docs/product/usecases/fw/e2e_coverage.yaml)
  - [MODIFY] [FW-CLI.md](file:///C:/Users/hansj/.gemini/antigravity/worktrees/pointAndClick/start_session_endpoint/docs/product/specs/fw/FW-CLI.md), [FW-LPC-CLI.md](file:///C:/Users/hansj/.gemini/antigravity/worktrees/pointAndClick/start_session_endpoint/docs/product/specs/fw/FW-LPC-CLI.md), [DSN-LPC-SPRITE-CREATOR.md](file:///C:/Users/hansj/.gemini/antigravity/worktrees/pointAndClick/start_session_endpoint/docs/product/specs/dsn/DSN-LPC-SPRITE-CREATOR.md)
  - [MODIFY] [cli-reference.md](file:///C:/Users/hansj/.gemini/antigravity/worktrees/pointAndClick/start_session_endpoint/docs/user/framework/cli-reference.md), [lpc-sprite-creator.md](file:///C:/Users/hansj/.gemini/antigravity/worktrees/pointAndClick/start_session_endpoint/docs/user/designer/lpc-sprite-creator.md)

### 3. Execution Log / Notes
- **WP1:** Implemented pure-Python LPC credits resolver and CSV/TXT exporter in `src/pacframework/core/assets/lpc_credits.py` with mirrored unit tests (`6 passed`), updated `surface_ownership.yaml`, synced docstring audit cache and indices.
- **WP2:** Wired `export_lpc_character_credits` into `pac sprite build` (`src/paccli/commands/sprite.py`) and `pac lpc setup` example generation (`src/paccli/commands/lpc_setup.py`) with mirrored unit tests (`F-FW-CLI-004-C-004`, `F-FW-LPC-CLI-001-C-006`).
- **WP3:** Extended `ExportResult` and `export_sprite` (`src/pacdesigner/sprite_creator/exporter.py`) and extracted `_format_export_summary` in `LpcSpriteCreatorDialog` (`src/pacdesigner/sprite_creator/dialog.py`) with mirrored unit tests (`F-DSN-LPC-SPRITE-CREATOR-005-C-004`).
- **WP4:** Extended E2E test (`test_lpc_sprite_creator_e2e.py`) and `UC-DSN-007` to assert per-character credits generation, updated `e2e_coverage.yaml` (`dsn` & `fw`), synced all 3 specs (`IMPLEMENTED` / `tested: true`), and updated user docs (`cli-reference.md`, `lpc-sprite-creator.md`).
- **WP5 (Independent Audit):** Read-only `research` subagent (`5ddb6ce0-8f24-4771-86fa-f5f77f25ac29`) returned **PASS** across all 3 spec constraints, layer isolation (`P-DES-ARC-001-C-02`, `P-ARC-LAY-005`/`008`), and guardrails. Incorporated all 3 minor hardening suggestions: catch `csv.Error` + `utf-8-sig` BOM handling in `lpc_credits.py`, byte-level LF assertions in `test_lpc_credits.py`, and warning summary assertions in `test_dialog.py`.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** Targeted unit & E2E suites + full `poetry run pytest tests/` -> PASS
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py` -> PASS (15/15 checks)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================
  SUMMARY (118.04s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.63s)
  [PASS]  Ruff Lint Check (Framework) (0.65s)
  [PASS]  Pyright Type Check (Framework) (56.48s)
  [PASS]  ASE Static Compliance Check (51.86s)
  [PASS]  Pytest Functional (Framework) (81.13s)
  [PASS]  Pytest E2E (Scene Designer) (17.84s)
  [PASS]  Pytest E2E (Framework) (15.61s)
  [PASS]  Pytest Tools (75.34s)
  [PASS]  Pytest Repository Scripts (22.03s)
  [PASS]  Pytest Agent Skills (67.27s)
  [PASS]  Ruff Format Check (Demo Game) (0.47s)
  [PASS]  Ruff Lint Check (Demo Game) (0.52s)
  [PASS]  Pyright Type Check (Demo Game) (9.37s)
  [PASS]  Pytest Functional (Demo Game) (20.99s)
  [PASS]  Pytest Compliance (Demo Game) (17.48s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 6 user turns / 79 agent steps
- **Phases (Tools & Turns):** Prep: 74 tools (4 user turns) | Impl: 84 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 7 calls (before first code edit) | Prep Orient: 74 calls
- **Total Tool Invocations:** 158
- **Top Tools:** `edit_file`: 40 (25.3%), `read_file`: 34 (21.5%), `run_command`: 31 (19.6%), `update_focus`: 18 (11.4%), `call_mcp_tool`: 16 (10.1%)
- **Code Churn:** +1213 / -278 lines (Net: +935, Total: 1491 across 23 files)
- **Read-to-Write Ratio:** 1.30 | **AST-to-View Ratio:** 0.47 | **Targeted Inspection Ratio:** 0.50

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file re-editing detected (6 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- When adding new `DEFINED` constraints to spec tables before running `ase_compliance sync-spec-hashes`, use a non-empty 5-char placeholder (e.g. `00000`) in the `Hash` column rather than empty backticks `` `` `` so the parser matches on the first pass.
- In a fresh Windows git worktree, run `python tools/worktree_setup.py` before invoking `poetry run` so Poetry does not auto-create an empty `.venv`.
- Audited `docs/engineering/lessons_learned.md` for `TASK-319` (`last_audited_task: TASK-319`).


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-319-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

