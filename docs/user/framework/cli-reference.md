---
id: UG-FW-CLI
title: "`pac` Developer CLI Reference"
type: userguide
status: active
description: Reference for all implemented pac CLI commands including pac info, pac schema export, pac preview, pac sprite build, pac lpc setup, pac lpc-creator, and pac docs.
tags: [userguide, framework, cli, schema, preview, sprite, lpc, docs]
---

# `pac` Developer CLI Reference

PACFramework provides the `pac` Click command-line interface (invocable as `pac` or `python -m paccli`) for environment diagnostics, dynamic Pydantic schema export, isolated scene previews, LPC spritesheet compilation, and launching the standalone LPC Sprite Creator.

---

## Root Command (`pac`)

```powershell
poetry run pac --help
poetry run pac --version
poetry run python -m paccli --help
```

Registered subcommands: `info`, `schema`, `preview`, `sprite`, `lpc`, `lpc-creator`, and `docs`.

---

## `pac info`

Prints runtime diagnostics including the installed `PACFramework` version, Python version and executable path, OS platform string, and `Arcade` version.

```powershell
poetry run pac info
```

---

## `pac schema export`

Dynamically exports Draft-07 JSON or YAML validation schemas directly from PACFramework's Pydantic v2 models (`SCHEMA_REGISTRY`). Every exported file includes `$schema` (`http://json-schema.org/draft-07/schema#`), `$id`, and `title`.

### Registered Schemas

| Schema Key | Pydantic Model | Purpose |
| :--- | :--- | :--- |
| `scene` | `SceneModel` | Declarative Room / Scene definitions (`room_*.yaml`). |
| `game_config` | `PACGameConfig` | Game configuration (`game_config.yaml`). |
| `inventory` | `InventoryDatabaseModel` | Global Inventory Item database (`items.yaml`). |
| `sprite` | `SpriteManifestModel` | Declarative `Sprite-Sheet Manifest`s (`*.yaml`). |
| `object_sheet` | `ObjectSheetManifestModel` | Declarative `Object-Sheet Manifest`s (`assets/objects/*.yaml`) mapping named object regions. |
| `i18n` | `I18nManifest` | Localization manifest (`i18n/i18n_manifest.yaml`). |
| `asset` | `AssetCatalogModel` | Structured asset catalog metadata. |

### Options & Examples

| Option | Default | Description |
| :--- | :--- | :--- |
| `-o`, `--out-dir <path>` | `data/schemas` | Output directory (created automatically if absent). |
| `-s`, `--schema <name>` | *(all)* | Export a single schema (case-insensitive). Exports all 6 when omitted. |
| `-f`, `--format <fmt>` | `json` | Output format: `json` or `yaml`. |

```powershell
# Export all 6 JSON schemas into ./schemas/
poetry run pac schema export --out-dir schemas

# Export only the scene schema in YAML format
poetry run pac schema export --schema scene --format yaml --out-dir schemas
```

---

## `pac preview`

Launches an isolated runtime preview (`launch_preview_window`) for a single Scene, optionally injecting a `SaveGameDataModel` JSON state file or loading an unsaved/staged scene definition directly.

### Options

| Option | Default | Description |
| :--- | :--- | :--- |
| `-p`, `--project <path>` | `.` | Game project root containing `game_config`. |
| `-s`, `--scene <id>` | `None` | Target scene ID to preview. |
| `--state-file <path>` | `None` | JSON state file validated against `SaveGameDataModel` (story flags, inventory, player position). |
| `--scene-file <path>` | `None` | Explicit YAML/JSON scene file override (useful for previewing uncommitted edits). |
| `--isolate-scene / --no-isolate-scene` | `True` | Block scene transitions so testing stays inside the target scene. |
| `--disable-menu / --no-disable-menu` | `True` | Hide the main menu button during isolated preview. |

### Scene ID Resolution Precedence

1. Explicit `--scene <id>`
2. `state_payload.scene_id` from `--state-file`
3. `SceneLoader.load_scene_from_file(path=scene_file).id` from `--scene-file`

If none provides a scene ID, `pac preview` exits with `click.UsageError`.

```powershell
# Preview a scene in demo_game
poetry run pac preview --project demo_game --scene room_street

# Preview a staged scene file with injected save state
poetry run pac preview --project demo_game --scene-file tmp/room_tavern.yaml --state-file tmp/door_unlocked.json
```

---

## `pac sprite build`

Compiles an LPC character spritesheet via `lpcg-build`, writes a standardized `64x64` companion `SpriteManifestModel` (`<character_id>.yaml`), and resolves per-character LPC attributions from `<assets_dir>/CREDITS.csv` into `<character_id>_credits.csv` and `<character_id>_credits.txt` alongside the output PNG (warning and skipping if `CREDITS.csv` is missing/invalid, and listing any unmatched layers in `<character_id>_credits.txt`).

### Options

| Option | Required | Description |
| :--- | :--- | :--- |
| `-c`, `--config <path>` | Yes | YAML or JSON character definition containing `character_id`, `output_path`, and optional `assets_dir` and `layers`. |

### Behavior

- Aborts with an error if `character_id` or `output_path` is missing.
- Runs `lpcg-build` to compile the PNG spritesheet. If `lpcg-build` is not on `PATH`, emits a warning and still generates the companion manifest; aborts on non-zero `lpcg-build` exit status.
- Generates `<character_id>.yaml` with standard LPC animation sequences: `idle_*`, `wait_*`, `loop` (360-degree turntable), `walk_*`, `cast_*`, `thrust_*`, `slash_*`, `shoot_*`, `hurt`, and `die`.

```powershell
poetry run pac sprite build --config data/characters/hero.yaml
```

---

## `pac lpc setup`

Automates downloading, flattening, licensing, and verifying the Universal LPC spritesheet asset library into a local directory (default: `localtools/lpc-spritesheets/`) and generates initial example character spritesheets (including per-character `<character_id>_credits.csv` and `<character_id>_credits.txt`).

### Options

| Option | Default | Description |
| :--- | :--- | :--- |
| `--assets-dir <path>` | `localtools/lpc-spritesheets` | Target directory for converted LPC spritesheets, `CREDITS.csv`, licenses, and `background.png`. |
| `--force` | `False` | Overwrite an existing non-empty target directory (otherwise aborts cleanly). |
| `--skip-examples` | `False` | Skip generating initial example character spritesheets under `<assets-dir>/examples/`. |

### Behavior

- Shallow-clones `sanderfrenken/Universal-LPC-Spritesheet-Character-Generator` into a temporary directory, flattens `universal/` folders, preserves extended (>1344px) sheets, and cleans up temporary checkouts unconditionally.
- Copies upstream `CREDITS.csv` and license files (`LICENSE`, `cc-by-sa-3_0.txt`, `gpl-3_0.txt`) into `<assets-dir>/` and generates a transparent `832x1344` RGBA `background.png` for `lpcg-build` compatibility.
- Verifies `background.png`, non-empty `CREDITS.csv` attribution rows, and core category folders (`body`, `head`, `torso`, `legs`, `hair`).
- Generates `example_detective` and `example_elder` (definition YAML, Pillow-composited `832x1344` PNG, and companion `SpriteManifestModel` YAML) under `<assets-dir>/examples/` unless `--skip-examples` is passed.

```powershell
# Populate localtools/lpc-spritesheets/ and build initial example characters
poetry run pac lpc setup

# Refresh an existing directory without generating examples
poetry run pac lpc setup --force --skip-examples
```

---

## `pac lpc-creator`

Launches the LPC Sprite Creator GUI as a standalone window without opening the full PacDesigner scene editor.

```powershell
poetry run pac lpc-creator
```

---

## `pac docs`

Resolves, lists, reads, and searches the bundled `PACFramework`, `PAC Scene Designer`, and `Game Production Playbook` user documentation directly from the installed `pacframework` distribution — enabling standalone game projects and AI agents to query version-locked documentation without hardcoded sibling repository paths.

### Documentation Root Resolution Precedence

1. **`PAC_DOCS_DIR` environment variable:** Explicit override directory (fails fast with an error if set to a non-existent path).
2. **Bundled package data:** `paccli/_bundled_docs/user/` packaged inside the installed `pacframework` wheel.
3. **Editable-install fallback:** `<repo_root>/docs/user/` when running from a development checkout.

### Subcommands

| Command | Options | Description |
| :--- | :--- | :--- |
| `pac docs path` | *(none)* | Prints the resolved absolute path of the documentation root directory. |
| `pac docs list` | `-s`, `--section <framework\|designer\|gamedev>` | Lists available Markdown topics as sorted POSIX relative paths with titles. |
| `pac docs read <topic>` | *(none)* | Prints the full UTF-8 content of a topic (accepts with or without `.md`; blocks path traversal). |
| `pac docs search <query>` | `-s`, `--section <section>`; `-n`, `--max-results <int>` (default `25`) | Performs case-insensitive search across topic paths, titles, and body lines (`topic:line: excerpt`). |

```powershell
# Inspect resolved documentation root
poetry run pac docs path

# List all Game Production Playbook topics
poetry run pac docs list --section gamedev

# Read a specific topic (with or without .md suffix)
poetry run pac docs read gamedev/story-and-puzzles

# Search across framework docs
poetry run pac docs search "Walkbox" --section framework --max-results 10
```

---

## Spec Traceability

| Feature ID | Specification | Summary |
| :--- | :--- | :--- |
| `F-FW-CLI-001` | [FW-CLI](../../product/specs/fw/FW-CLI.md) | Root `pac` Click entrypoint, `--help`/`--version`, subcommand registration, and `pac info`. |
| `F-FW-CLI-002` | [FW-CLI](../../product/specs/fw/FW-CLI.md) | `pac schema export` Draft-07 JSON/YAML export for all 7 registered Pydantic models (including `object_sheet`). |
| `F-FW-CLI-003` | [FW-CLI](../../product/specs/fw/FW-CLI.md) | `pac preview` isolated scene preview launcher and scene ID precedence. |
| `F-FW-CLI-004` | [FW-CLI](../../product/specs/fw/FW-CLI.md) | `pac sprite build` LPC spritesheet compilation and companion `SpriteManifestModel` export. |
| `F-FW-CLI-005` | [FW-CLI](../../product/specs/fw/FW-CLI.md) | `pac docs` package-bundled user documentation lookup (`path`, `list`, `read`, `search`) and `PAC_DOCS_DIR` precedence. |
| `F-FW-LPC-CLI-001` | [FW-LPC-CLI](../../product/specs/fw/FW-LPC-CLI.md) | `pac lpc setup` automated Universal LPC spritesheet download, flattening, licensing, verification, and example generation. |
| `F-FW-LPC-CLI-002` | [FW-LPC-CLI](../../product/specs/fw/FW-LPC-CLI.md) | `pac lpc-creator` standalone LPC Sprite Creator GUI launcher. |
