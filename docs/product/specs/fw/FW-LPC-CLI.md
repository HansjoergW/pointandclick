---
id: SPEC-FW-LPC-CLI
context_id: FW-LPC-CLI
title: "LPC Sprite Creator CLI & Asset Setup"
type: specification
status: DRAFT
description: "Defines the pacframework CLI commands for automated LPC spritesheet asset setup into localtools/lpc-spritesheets/ and standalone launching of the LPC Sprite Creator UI."
last_updated: 2026-11-13
tags: [specification, framework, cli, lpc, asset-setup]
related_specs:
  - SPEC-DSN-LPC-SPRITE-CREATOR
  - SPEC-FW-CLI
---

# SPEC-FW-LPC-CLI: LPC Sprite Creator CLI & Asset Setup

## Context

### Scope & Boundaries
- **In Scope:** CLI commands under `src/pacframework/cli/` for (1) downloading, converting, and verifying Universal LPC spritesheet assets into `localtools/lpc-spritesheets/`, and (2) launching the LPC Sprite Creator UI in standalone mode.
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
- **Status:** DRAFT
- **Tested:** false
- **Hash:** `22b03`

The CLI provides a setup command (e.g., `pac lpc setup`) that automates the manual installation steps documented in `localtools/README.md` to populate `localtools/lpc-spritesheets/`.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-LPC-CLI-001-C-001` | Clones `lpcg` and `Universal-LPC-Spritesheet-Character-Generator` into a temporary directory, runs `import_from_ulpcscg.py` targeting `localtools/lpc-spritesheets/`, and cleans up temporary checkouts afterward. | `DRAFT` | `false` | `552c6` |
| `F-FW-LPC-CLI-001-C-002` | Handles Python 3.13+ compatibility (e.g., `standard-imghdr` requirement) and skips failing `CREDITS.csv` / size-check entries gracefully without aborting the import. | `DRAFT` | `false` | `a5e40` |
| `F-FW-LPC-CLI-001-C-003` | Verifies that the target assets directory contains the expected category folders and `CREDITS.csv` upon completion, reporting clear status output. | `DRAFT` | `false` | `6f9e9` |
| `F-FW-LPC-CLI-001-C-004` | Supports an optional `--assets-dir <path>` argument (defaulting to `localtools/lpc-spritesheets/`) to configure where the converted LPC spritesheets are stored. | `DRAFT` | `false` | `532e1` |

---

### F-FW-LPC-CLI-002: Standalone Sprite Creator Launch Command
- **Status:** DRAFT
- **Tested:** false
- **Hash:** `7f493`

The CLI provides a command (e.g., `pac editor sprite` or `pac lpc creator`) to launch the LPC Sprite Creator UI directly as a standalone window without opening the full PacDesigner scene editor.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-LPC-CLI-002-C-001` | Supports optional `--assets-dir <path>`, `--definition <path>`, and `--output <dir>` arguments to configure the LPC resources path, pre-load an existing `<id>_definition.yaml`, or set the default export target directory. | `IMPLEMENTED` | `true` | `e9d96` |
| `F-FW-LPC-CLI-002-C-002` | Checks that `localtools/lpc-spritesheets/` exists before launching; if missing, prints an actionable message directing the user to run the setup command first. | `DRAFT` | `false` | `82c7e` |

