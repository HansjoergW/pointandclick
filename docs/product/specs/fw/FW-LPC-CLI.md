---
id: SPEC-FW-LPC-CLI
context_id: FW-LPC-CLI
title: "LPC Sprite Creator CLI & Asset Setup"
type: specification
status: active
description: "Defines the pacframework CLI commands for automated LPC spritesheet asset setup into localtools/lpc-spritesheets/ and standalone launching of the LPC Sprite Creator UI."
last_updated: 2026-12-24
tags: [specification, framework, cli, lpc, asset-setup]
related_specs:
  - SPEC-DSN-LPC-SPRITE-CREATOR
  - SPEC-FW-CLI
---

# SPEC-FW-LPC-CLI: LPC Sprite Creator CLI & Asset Setup

## Context

### Scope & Boundaries
- **In Scope:** CLI commands under `src/paccli/commands/` for (1) downloading, converting, and verifying Universal LPC spritesheet assets into `localtools/lpc-spritesheets/`, and (2) launching the LPC Sprite Creator UI in standalone mode (`pac lpc-creator`).
- **Out of Scope:** The internal 4-column UI, layer filtering, and animation preview logic of the LPC Sprite Creator, which are governed by `SPEC-DSN-LPC-SPRITE-CREATOR`.

### Narrative Story
> **As a** developer or designer setting up the workspace,
> **I want to** download/prepare LPC base assets and launch the Sprite Creator directly from the `pac` CLI,
> **So that** I do not have to manually clone repositories, run conversion scripts, or open the full PacDesigner just to create a character sprite.

### Related Specifications
- [SPEC-DSN-LPC-SPRITE-CREATOR](../dsn/DSN-LPC-SPRITE-CREATOR.md) — Defines the LPC Sprite Creator UI launched by the CLI.
- [SPEC-FW-CLI](./FW-CLI.md) — Defines the root `pac` CLI entrypoint and general developer commands (`info`, `schema`, `preview`, `sprite`).

---

## Features

### F-FW-LPC-CLI-001: Automated LPC Asset Setup Command
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `71adc`

The CLI provides `pac lpc setup` to automate downloading, flattening, licensing, and verifying Universal LPC spritesheet assets into a configurable `--assets-dir` (default: `localtools/lpc-spritesheets/`) and generating initial example character spritesheets.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-LPC-CLI-001-C-001` | Shallow-clones `Universal-LPC-Spritesheet-Character-Generator` into a temporary directory, flattens `universal/` subdirectories (`<folder>/universal/*.png` to `<folder>/*.png`), imports all PNGs without size filtering, and removes temporary checkouts unconditionally on completion or failure. | `IMPLEMENTED` | `true` | `1fd5d` |
| `F-FW-LPC-CLI-001-C-002` | Copies upstream `CREDITS.csv` and license files (`LICENSE`, `cc-by-sa-3_0.txt`, `gpl-3_0.txt`) into `<assets-dir>/` and generates a transparent `832x1344` RGBA `background.png` required by `lpcg-build`, without requiring `buxx/lpcg` or `standard-imghdr`. | `IMPLEMENTED` | `true` | `22db5` |
| `F-FW-LPC-CLI-001-C-003` | Verifies that `<assets-dir>/` contains `background.png`, a non-empty `CREDITS.csv` with valid CSV headers and attribution rows, and expected non-empty category folders (`body`, `head`, `torso`, `legs`, `hair`), reporting clear status output. | `IMPLEMENTED` | `true` | `aeade` |
| `F-FW-LPC-CLI-001-C-004` | Supports `--assets-dir <path>` (default: `localtools/lpc-spritesheets/`), `--force` to overwrite an existing non-empty target directory (aborting cleanly otherwise), and `--skip-examples` to bypass example generation. | `IMPLEMENTED` | `true` | `ac486` |
| `F-FW-LPC-CLI-001-C-005` | Generates initial example character spritesheets (`example_detective`, `example_elder`) with definition YAML, composited `832x1344` RGBA PNG, and companion `SpriteManifestModel` YAML under `<assets-dir>/examples/` by default. | `IMPLEMENTED` | `true` | `cceeb` |
| `F-FW-LPC-CLI-001-C-006` | Example character generation (`example_detective`, `example_elder`) also exports per-character `<character_id>_credits.csv` and `<character_id>_credits.txt` alongside each example's spritesheet and manifest under `<assets-dir>/examples/<character_id>/`. | `IMPLEMENTED` | `true` | `77fa7` |

---

### F-FW-LPC-CLI-002: Standalone Sprite Creator Launch Command
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `0f2ea`

The CLI provides `pac lpc-creator` to launch the LPC Sprite Creator UI directly as a standalone window without opening the full PacDesigner scene editor.

#### Constraints
| Constraint ID | 6b194 | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-LPC-CLI-002-C-001` | Supports optional `--assets-dir <path>`, `--definition <path>`, and `--output <dir>` arguments to configure the LPC resources path, pre-load an existing `<id>_definition.yaml`, or set the default export target directory. | `IMPLEMENTED` | `true` | `e9d96` |
| `F-FW-LPC-CLI-002-C-002` | Checks that `localtools/lpc-spritesheets/` exists before launching; if missing, prints an actionable message directing the user to run the setup command first. | `IMPLEMENTED` | `true` | `82c7e` |

