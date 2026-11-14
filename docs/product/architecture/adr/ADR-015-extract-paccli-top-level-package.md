---
id: ADR-015
title: Extract paccli as a Top-Level Package
type: architecture
status: ACCEPTED
date: 2026-11-14
tags: [adr, architecture, layering, cli, paccli]
---

# ADR-015: Extract `paccli` as a Top-Level Package

## Context
Previously, the CLI lived inside `src/pacframework/cli/`. Because `DES-ARC-001` forbids `pacframework` from importing `pacdesigner`, CLI commands such as `pac lpc-creator` could not directly instantiate `pacdesigner` dialogs and had to fall back to `subprocess.run([sys.executable, "-m", ...])`.

## Decision
Extract `src/pacframework/cli/` into a dedicated top-level package **`src/paccli/`** with the following strict dependency hierarchy:
- `paccli` → may import `pacdesigner` and `pacframework`
- `pacdesigner` → may import `pacframework`
- `pacframework` → imports neither `pacdesigner` nor `paccli`

## Consequences
- `paccli` can directly instantiate `pacdesigner` dialogs and `pacframework` runners in-process without subprocess workarounds.
- `pacframework` remains a pure runtime/engine package without Click or developer-tool dependencies.
- `pyproject.toml` (`[tool.poetry.scripts]`), `docs/engineering/guidelines/architecture/layers_module_guideline.md`, and `DES-ARC-001` compliance rules must be updated to recognize `paccli`.

