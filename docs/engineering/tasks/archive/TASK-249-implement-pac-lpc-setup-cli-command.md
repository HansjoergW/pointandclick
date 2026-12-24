---
id: TASK-249
title: Implement pac lpc setup CLI Command for LPC Asset Download
type: task
status: validating
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-249: Implement the pac lpc setup CLI command automating Universal LPC spritesheet download, flattening, licensing, verification, and example character generation."
tags: [task, feature_implementation, cli, lpc, asset-setup]
---

# TASK-249: Implement pac lpc setup CLI Command for LPC Asset Download

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Specification: [FW-LPC-CLI.md](../../../product/specs/fw/FW-LPC-CLI.md) (`F-FW-LPC-CLI-001`, `F-FW-LPC-CLI-001-C-001..005`, `F-FW-LPC-CLI-002-C-002`)
  - Surface Ownership: [surface_ownership.yaml](../../../product/specs/fw/surface_ownership.yaml) (`src/paccli/commands: [FW-CLI, FW-LPC-CLI]`)
  - E2E Coverage SSOT: [e2e_coverage.yaml](../../../product/usecases/fw/e2e_coverage.yaml)
  - User Documentation: [cli-reference.md](../../../user/framework/cli-reference.md), [docs/user/framework/README.md](../../../user/framework/README.md), [lpc-sprite-creator.md](../../../user/designer/lpc-sprite-creator.md), [docs/user/designer/README.md](../../../user/designer/README.md) (`P-DOC-SPC-008`)
  - Setup Guide: [localtools/README.md](../../../../localtools/README.md)
  - Active Guidelines: [architecture.md](../../guidelines/architecture.md), [code.md](../../guidelines/code.md) (`CDE-PYT-018`), [tests.md](../../guidelines/tests.md) (`CDE-TST-001`, `CDE-TST-011`), [spec.md](../../guidelines/spec.md) (`DOC-SPC-002`, `DOC-SPC-006`, `P-DOC-SPC-007`, `P-DOC-SPC-008`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `fcea7ab1-d5d6-44dc-aa41-1570409a9779`
  - **Implementation Conversation ID:** `fcea7ab1-d5d6-44dc-aa41-1570409a9779`
  - **Retrospective Conversation ID:** `fcea7ab1-d5d6-44dc-aa41-1570409a9779`
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-249-preparation-logs.zip](./TASK-249-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-249-logs.zip](./TASK-249-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-249-retro-logs.zip](./TASK-249-retro-logs.zip) (Optional)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`).
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace manual scripts; do not depend on `buxx/lpcg` or `standard-imghdr`.
- 🛠️ **Canonical Attribute Access:** Typed dataclasses with explicit optional types (`T | None = None`).
- 🔒 **Zero Positional Arguments Policy:** Public functions, methods, and dataclasses must enforce keyword-only arguments (`*` / `kw_only=True`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in [glossary.md](../../../domain/glossary.md) (`Sprite-Sheet Manifest`, `LPC Sprite Creator`).
- 🧪 **Test-First & QA Gate:** Maintain >90% test coverage and pass `poetry run python run_qa.py`.

---

## I. WHAT (Definition & Scope)

### 1. Goal
Implement the `pac lpc setup` CLI command (per `F-FW-LPC-CLI-001`) using the live-verified pure-Python setup workflow:
1. Shallow-clone `sanderfrenken/Universal-LPC-Spritesheet-Character-Generator` (`--depth 1`) into a temporary directory via `git`.
2. Flatten `universal/` subdirectories (`<folder>/universal/*.png` → `<folder>/*.png`) and import all PNGs into `--assets-dir` (default: `localtools/lpc-spritesheets/`) without size filtering (preserving extended >1344px animation sheets).
3. Copy upstream `CREDITS.csv` and license files (`LICENSE`, `cc-by-sa-3_0.txt`, `gpl-3_0.txt`) into `<assets-dir>/` and generate a transparent `832x1344` RGBA `background.png` via Pillow (ensuring `lpcg-build` compatibility without cloning `buxx/lpcg` or requiring `standard-imghdr`).
4. Verify `<assets-dir>/` integrity (`background.png`, non-empty `CREDITS.csv` with valid header & rows, expected non-empty category folders) and remove temporary checkouts unconditionally.
5. Generate initial example character spritesheets (`example_detective`, `example_elder`) with definition YAML, composited `832x1344` RGBA PNG (via pure-Python Pillow alpha-compositing so it works even without Rust/`lpcg-build`), and companion `SpriteManifestModel` YAML under `<assets-dir>/examples/` unless `--skip-examples` is passed.

*Explicitly Out of Scope (Follow-Up Task):* Per-character credit extraction (`<character_id>_credits.csv` / `.txt` during `pac sprite build` and `pac lpc-creator` exports).

### 2. Functional & Technical Acceptance Criteria
- [x] `pac lpc setup` is registered under a new `pac lpc` Click group in `src/paccli/main.py` and accepts `--assets-dir <path>` (default: `localtools/lpc-spritesheets/`), `--force`, and `--skip-examples`.
- [x] Running `pac lpc setup` against an already non-empty target directory without `--force` aborts cleanly with an actionable `click.ClickException` message; with `--force`, it refreshes the target directory.
- [x] If `git` is missing from `PATH` or `git clone` fails, `pac lpc setup` exits with a clear `click.ClickException` and cleans up the temporary directory.
- [x] `universal/` subdirectories are flattened (`<folder>/universal/*.png` → `<folder>/*.png`) and sibling per-animation subfolders under a `universal/`-containing parent are skipped; all other PNGs are imported preserving relative paths with no 832×1344 size filter.
- [x] Upstream `CREDITS.csv` and available license files (`LICENSE`, `cc-by-sa-3_0.txt`, `gpl-3_0.txt`) are copied into `<assets-dir>/`, and a transparent `832x1344` RGBA `background.png` is generated in `<assets-dir>/`.
- [x] Post-import verification confirms `background.png`, non-empty `CREDITS.csv` (header + ≥1 row), and expected category folders (`body`, `head`, `torso`, `legs`, `hair`) exist and contain PNGs, printing a structured summary.
- [x] Unless `--skip-examples` is set, `example_detective` and `example_elder` are generated under `<assets-dir>/examples/<character_id>/` with `<id>_definition.yaml`, `<id>_sheet.png` (`832x1344` RGBA), and `<id>.yaml` (validated `SpriteManifestModel`).
- [x] `pac lpc-creator` missing-assets error message directs users to run `pac lpc setup`.
- [x] User & project docs are updated: [cli-reference.md](../../../user/framework/cli-reference.md) (`pac lpc setup` section + `F-FW-LPC-CLI-001` traceability row per `P-DOC-SPC-008`), [docs/user/framework/README.md](../../../user/framework/README.md), [lpc-sprite-creator.md](../../../user/designer/lpc-sprite-creator.md) (setup prerequisite note), [docs/user/designer/README.md](../../../user/designer/README.md), [README.md](../../../../README.md), [localtools/README.md](../../../../localtools/README.md), and `.agents/skills/lpcg-builder/scripts/build_lpc_character.py` (fix stale `pacframework.cli.commands.sprite` import).
- [x] All unit tests run completely offline/headless (mocking `git clone` with synthetic local fixtures) and pass `poetry run python run_qa.py` with ≥90% coverage.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `F-FW-LPC-CLI-001` | Feature | `pac lpc setup` CLI command for automated LPC asset setup & examples | [x] | [x] | [x] |
| `F-FW-LPC-CLI-001-C-001` | Constraint | Shallow clone ULPC, flatten `universal/`, no size filter, unconditional temp cleanup | [x] | [x] | [x] |
| `F-FW-LPC-CLI-001-C-002` | Constraint | Copy `CREDITS.csv` + license files, generate `832x1344` `background.png`, no `buxx/lpcg`/`imghdr` | [x] | [x] | [x] |
| `F-FW-LPC-CLI-001-C-003` | Constraint | Verify `background.png`, non-empty `CREDITS.csv`, and expected category folders | [x] | [x] | [x] |
| `F-FW-LPC-CLI-001-C-004` | Constraint | Support `--assets-dir`, `--force`, and `--skip-examples` CLI flags | [x] | [x] | [x] |
| `F-FW-LPC-CLI-001-C-005` | Constraint | Generate `example_detective` & `example_elder` (definition, PNG, manifest) in `<assets-dir>/examples/` | [x] | [x] | [x] |
| `F-FW-LPC-CLI-002-C-002` | Constraint | Update `pac lpc-creator` missing-assets message to reference `pac lpc setup` | [x] | [x] | [x] |

#### Layer Allocation & Boundaries
- **CLI Layer (`src/paccli/commands/`):** All new modules live under `src/paccli/commands/` (already mapped to `[FW-CLI, FW-LPC-CLI]` in `surface_ownership.yaml`). No `src/pacframework/core/` changes required.
- **Dependency Direction:** `paccli.commands.lpc` → `paccli.commands.lpc_setup` → `paccli.commands.sprite.generate_lpc_manifest_dict` + stdlib (`csv`, `shutil`, `subprocess`, `tempfile`, `pathlib`) + `PIL.Image` + `yaml`.

#### Interfaces, Data Models & Signatures
1. **`src/paccli/commands/lpc_setup.py`** (Pure-Python setup & example generator service, ~220 LOC):
   - Constants:
     - `DEFAULT_LPC_ASSETS_DIR = Path("localtools/lpc-spritesheets")`
     - `ULPC_REPO_URL = "https://github.com/sanderfrenken/Universal-LPC-Spritesheet-Character-Generator.git"`
     - `REQUIRED_CATEGORY_DIRS: tuple[str, ...] = ("body", "head", "torso", "legs", "hair")`
     - `UPSTREAM_LICENSE_FILES: tuple[str, ...] = ("CREDITS.csv", "LICENSE", "cc-by-sa-3_0.txt", "gpl-3_0.txt")`
     - `LPC_SHEET_SIZE: tuple[int, int] = (832, 1344)`
   - Dataclasses (`@dataclass(frozen=True, kw_only=True)`):
     - `ExampleCharacterSpec(character_id: str, layers: tuple[str, ...])`
     - `LpcVerificationReport(assets_dir: Path, category_count: int, png_count: int, credits_rows: int, missing_items: tuple[str, ...])`
     - `LpcSetupResult(assets_dir: Path, imported_pngs: int, copied_license_files: tuple[str, ...], verification: LpcVerificationReport, generated_examples: tuple[Path, ...])`
   - Public Functions (all keyword-only `*`):
     - `clone_ulpc_repository(*, target_dir: Path, repo_url: str = ULPC_REPO_URL) -> Path`
     - `flatten_ulpc_spritesheets(*, source_spritesheets_dir: Path, target_assets_dir: Path) -> int`
     - `copy_license_and_credits(*, repo_root: Path, target_assets_dir: Path) -> tuple[str, ...]`
     - `generate_background_png(*, target_assets_dir: Path) -> Path`
     - `verify_lpc_assets_dir(*, assets_dir: Path) -> LpcVerificationReport`
     - `composite_lpc_layers(*, assets_dir: Path, layers: Sequence[str], output_png: Path) -> Path` (pure-Python Pillow `Image.alpha_composite` onto `832x1344` RGBA canvas, raising `FileNotFoundError` if a layer PNG is missing)
     - `generate_example_spritesheets(*, assets_dir: Path, examples_dir: Path | None = None, specs: Sequence[ExampleCharacterSpec] = DEFAULT_EXAMPLE_CHARACTERS) -> tuple[Path, ...]` (writes `<id>_definition.yaml`, composites `<id>_sheet.png`, writes `<id>.yaml` via `generate_lpc_manifest_dict`)
     - `setup_lpc_assets(*, assets_dir: Path = DEFAULT_LPC_ASSETS_DIR, force: bool = False, skip_examples: bool = False, repo_url: str = ULPC_REPO_URL) -> LpcSetupResult` (orchestrates guard check, `tempfile.TemporaryDirectory`, clone, flatten, credits/licenses, `background.png`, verification, and optional examples)
2. **`src/paccli/commands/lpc.py`** (Click command group, ~70 LOC):
   - `lpc_group` (`@click.group(name="lpc")`)
   - `setup_cmd(*, assets_dir: Path | None, force: bool, skip_examples: bool) -> None` (`@lpc_group.command(name="setup")`)
   - Translates `RuntimeError` / `FileNotFoundError` into clean `click.ClickException(message=...)` messages and prints structured setup & verification output.
   - **Compliance (`P-CDE-PYT-007`):** Use keyword-only arguments for Pillow (`Image.new(mode=..., size=..., color=...)`, `Image.open(fp=...)`, `Image.alpha_composite(im1=..., im2=...)`, `.convert(mode="RGBA")`), `csv.DictReader(f=...)`, `shutil.move(src=..., dst=...)`, and raise `RuntimeError` (whitelisted builtin) rather than `FileExistsError` so no `pyproject.toml` whitelist changes are required.
3. **`src/paccli/main.py`** (~42 LOC):
   - Register `cli.add_command(lpc_group)`.
4. **`src/paccli/commands/lpc_creator.py`** (~56 LOC):
   - Update missing-assets `click.ClickException` message to: `"LPC assets directory not found: {resolved_assets}. Run 'pac lpc setup' first or provide --assets-dir."`

#### Work Packages (Sequential)
- **WP1 — Core Setup & Example Generation Service + Unit Tests:**
  - Implement `src/paccli/commands/lpc_setup.py`.
  - Implement mirrored unit tests in `tests/functional/unit/paccli/commands/test_lpc_setup.py` with `@pytest.mark.feature("F-FW-LPC-CLI-001")` and constraint markers `C-001..C-005` using synthetic temporary directories and mocked `subprocess.run`.
- **WP2 — Click CLI Integration (`pac lpc setup`) & `pac lpc-creator` Message Update + Unit Tests:**
  - Implement `src/paccli/commands/lpc.py`, wire `lpc_group` in `src/paccli/main.py`, and update `src/paccli/commands/lpc_creator.py`.
  - Add/update mirrored unit tests in `tests/functional/unit/paccli/commands/test_lpc.py`, `tests/functional/unit/paccli/test_main.py`, and `tests/functional/unit/paccli/test_lpc_creator.py`.
- **WP3 — Documentation (`docs/user/`), Spec Sync & Skill Script Fix:**
  - Update `docs/product/specs/fw/FW-LPC-CLI.md` (`F-FW-LPC-CLI-001` and `C-001..C-005` → `IMPLEMENTED`, `tested: true`, verify hashes).
  - Update `docs/user/framework/cli-reference.md` with `pac lpc setup` section and `F-FW-LPC-CLI-001` traceability row (`P-DOC-SPC-008`).
  - Update `docs/user/framework/README.md`, `docs/user/designer/lpc-sprite-creator.md`, `docs/user/designer/README.md`, and root `README.md` to reference `pac lpc setup`.
  - Update `localtools/README.md` to reference `poetry run pac lpc setup`, remove legacy `localtools/import_from_ulpcscg.py` and 0-byte root `CREDITS.csv`, and fix stale import in `.agents/skills/lpcg-builder/scripts/build_lpc_character.py`.
- **WP4 — Compliance, Independent Audit & Full Quality Gate (Standalone):**
  - Run `poetry run python run_qa.py` (Ruff, Pyright, Pytest ≥90% coverage, spec & compliance rules).
  - Run independent read-only subagent audit over changed files against all ACs and guidelines.
  - Record results in Section III (QA) and prepare atomic commit.

#### Module Size Pre-Flight Check (`CDE-PYT-018` & `CDE-TST-011`)
| Target File | Type | Current LOC | Est. Additions | Est. Total | Action Required (>500 LOC) |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `src/paccli/commands/lpc_setup.py` | Source (New) | 0 | ~220 | ~220 | None (Normal Zone) |
| `src/paccli/commands/lpc.py` | Source (New) | 0 | ~70 | ~70 | None (Normal Zone) |
| `src/paccli/main.py` | Source (Edit) | 39 | +3 | ~42 | None (Normal Zone) |
| `src/paccli/commands/lpc_creator.py` | Source (Edit) | 56 | +2 | ~58 | None (Normal Zone) |
| `tests/functional/unit/paccli/commands/test_lpc_setup.py` | Test (New) | 0 | ~260 | ~260 | None (Normal Zone; mirrors `lpc_setup.py`) |
| `tests/functional/unit/paccli/commands/test_lpc.py` | Test (New) | 0 | ~110 | ~110 | None (Normal Zone; mirrors `lpc.py`) |
| `tests/functional/unit/paccli/test_main.py` | Test (Edit) | 34 | +15 | ~49 | None (Normal Zone) |
| `tests/functional/unit/paccli/test_lpc_creator.py` | Test (Edit) | 34 | +10 | ~44 | None (Normal Zone) |
| `docs/user/framework/cli-reference.md` | Docs (Edit) | 145 | +35 | ~180 | None |
| `docs/user/framework/README.md` | Docs (Edit) | 60 | +2 | ~62 | None |
| `docs/user/designer/lpc-sprite-creator.md` | Docs (Edit) | 85 | +5 | ~90 | None |
| `docs/user/designer/README.md` | Docs (Edit) | 60 | +4 | ~64 | None |
| `README.md` | Docs (Edit) | 57 | +1 | ~58 | None |

---

## II. HOW (Implementation Log)

### 1. Source Code Changes
- [x] `src/paccli/commands/lpc_setup.py`: Implemented pure-Python ULPC shallow clone, `universal/` flattening, `CREDITS.csv` + license copying, transparent `832x1344` `background.png` generation, directory verification, Pillow layer compositing, and example character generation (`example_detective`, `example_elder`).
- [x] `src/paccli/commands/lpc.py`: Added `pac lpc` Click group and `setup` subcommand (`--assets-dir`, `--force`, `--skip-examples`).
- [x] `src/paccli/main.py`: Registered `lpc_group` on root `pac` CLI.
- [x] `src/paccli/commands/lpc_creator.py`: Updated missing-assets error message to direct users to `pac lpc setup`.

### 2. Test Code Changes
- [x] `tests/functional/unit/paccli/commands/test_lpc_setup.py`: Added 8 offline unit tests covering `F-FW-LPC-CLI-001` and `C-001..C-005`.
- [x] `tests/functional/unit/paccli/commands/test_lpc.py`: Added 3 Click runner unit tests for `pac lpc setup` defaults, custom flags, and error handling.
- [x] `tests/functional/unit/paccli/test_main.py` & `tests/functional/unit/paccli/test_lpc_creator.py`: Verified `lpc` registration in root `--help` and `pac lpc setup` guidance in `pac lpc-creator`.

### 3. Execution Log / Notes
- **WP1:** Implemented `lpc_setup.py` + `test_lpc_setup.py`; fixed `FW-LPC-CLI.md` frontmatter status (`active`), `joinpath` -> `/` path composition (`CDE-PYT-001`), and Ruff `SIM117` combined `with` statements. Committed `703850c8`.
- **WP2:** Implemented `lpc.py`, wired `lpc_group` in `main.py`, updated `lpc_creator.py` error message, and added unit tests. Committed `0407af5f`.
- **WP3:** Promoted `F-FW-LPC-CLI-001` (`C-001..C-005`) to `IMPLEMENTED` / `tested: true` in `FW-LPC-CLI.md`; updated `docs/user/framework/cli-reference.md`, `docs/user/framework/README.md`, `docs/user/designer/lpc-sprite-creator.md`, `docs/user/designer/README.md`, `README.md`, `localtools/README.md`, and `.agents/skills/lpcg-builder/scripts/build_lpc_character.py`; removed legacy `localtools/import_from_ulpcscg.py` and 0-byte root `CREDITS.csv`. Committed `43a194ef`.
- **WP4 (Independent Subagent Audit):** Audited by fresh read-only `research` subagent (`5efc2b1f-4835-4602-bf8f-7271b48488a9`). Production code, CLI wiring, docs, spec hashes, and guardrails passed 100%; 2 edge-case test coverage gaps were flagged (temp cleanup on clone failure, and 0-byte/header-only/invalid-header `CREDITS.csv` + failed verification path in `setup_lpc_assets`). Added both tests in `tests/functional/unit/paccli/commands/test_lpc_setup.py`.

---

## III. QA (Validation & Quality Gate)

### 1. Acceptance Criteria Verification
- [x] `pac lpc setup` registered under `pac lpc` Click group with `--assets-dir`, `--force`, `--skip-examples`.
- [x] Non-empty target directory guard without `--force`; refreshes with `--force`.
- [x] Missing `git` / clone failure exits cleanly and removes temporary directory.
- [x] `universal/` flattening preserves extended (>1344px) sheets and skips sibling animation folders.
- [x] Upstream `CREDITS.csv` + license files copied and `832x1344` transparent `background.png` generated.
- [x] Verification checks `background.png`, non-empty valid `CREDITS.csv`, and core category folders.
- [x] Initial example spritesheets (`example_detective`, `example_elder`) generated with definition, PNG, and validated `SpriteManifestModel` YAML.
- [x] `pac lpc-creator` missing-assets error directs users to `pac lpc setup`.
- [x] All `docs/user/`, `README.md`, `localtools/README.md`, and `build_lpc_character.py` updated.
- [x] Offline/headless unit tests pass full QA gate with ≥90% coverage.

### 2. Compliance & Audit Checklist
- [x] Full QA gate passed (`poetry run python run_qa.py`)
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline
- [x] `DOC-SPC-002` / `DOC-SPC-006` / `P-DOC-SPC-007` / `P-DOC-SPC-008` verified with 0 drift.

### 3. Test & Verification Output
```text
========================================================================
  SUMMARY (92.39s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.34s)
  [PASS]  Ruff Lint Check (Framework) (0.34s)
  [PASS]  Pyright Type Check (Framework) (44.44s)
  [PASS]  ASE Static Compliance Check (48.90s)
  [PASS]  Pytest Functional (Framework) (58.73s)
  [PASS]  Pytest E2E (Scene Designer) (17.16s)
  [PASS]  Pytest E2E (Framework) (14.00s)
  [PASS]  Pytest Tools (50.69s)
  [PASS]  Pytest Repository Scripts (16.71s)
  [PASS]  Pytest Agent Skills (50.79s)
  [PASS]  Ruff Format Check (Demo Game) (0.26s)
  [PASS]  Ruff Lint Check (Demo Game) (0.25s)
  [PASS]  Pyright Type Check (Demo Game) (7.44s)
  [PASS]  Pytest Functional (Demo Game) (16.40s)
  [PASS]  Pytest Compliance (Demo Game) (12.84s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 13 user turns / 97 agent steps
- **Phases (Tools & Turns):** Prep: 88 tools (10 user turns) | Impl: 64 tools (3 user turns)
- **Orientation Overhead:** Impl Orient: 9 calls (before first code edit) | Prep Orient: 88 calls
- **Total Tool Invocations:** 152
- **Top Tools:** `read_file`: 40 (26.3%), `run_command`: 39 (25.7%), `update_focus`: 27 (17.8%), `edit_file`: 27 (17.8%), `write_file`: 7 (4.6%)
- **Code Churn:** +1324 / -140 lines (Net: +1184, Total: 1464 across 20 files)
- **Read-to-Write Ratio:** 1.40 | **AST-to-View Ratio:** 0.07 | **Targeted Inspection Ratio:** 0.10

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file re-editing detected (5 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- Proving external upstream workflows live in an isolated temp directory before design-freeze caught two critical hidden constraints early (`lpcg-build` requires `background.png`, and the legacy `import_from_ulpcscg.py` left `CREDITS.csv` empty on Windows due to backslash path keys), eliminating both `buxx/lpcg` and `standard-imghdr` dependencies.
- Pre-checking `[tool.compliance.keyword_only_calls]` in `pyproject.toml` during `/review-task` prevented late `P-CDE-PYT-007` failures on Pillow, `csv.DictReader`, and builtin exceptions.
- The independent read-only audit subagent effectively surfaced two edge-case test coverage gaps (temp dir cleanup on failure and empty/invalid `CREDITS.csv` verification) prior to the final `run_qa.py` run.


## V. Post-Implementation & Archiving
- [ ] Archive session logs and move task to `docs/engineering/tasks/archive/`.
