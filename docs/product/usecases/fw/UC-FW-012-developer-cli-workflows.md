---
id: UC-FW-012
title: Developer CLI Workflows (pac info, schema export, preview, sprite build)
type: usecase
status: approved
description: "CLI User invokes implemented pac developer CLI commands against a sandboxed project directory via CliAppDriver and verifies exit codes, structured output, and generated schema/sprite artifacts."
subsystem: pacframework
category: DEVELOPER_CLI
actor: CLI User
tags: [usecase, pacframework, e2e, cli, pac]
traceability:
  test_file: tests/functional/e2e/pacframework/test_e2e_fw_cli.py
  test_marker: UC-FW-012
---

# UC-FW-012: Developer CLI Workflows (pac info, schema export, preview, sprite build)

## Metadata
- **Category:** `DEVELOPER_CLI`
- **Subsystem:** `pacframework`
- **Actor:** `CLI User`
- **Status:** `APPROVED`
- **Spec Coverage SSOT:** Mapped with verified 5-char Spec hashes in `docs/product/usecases/fw/e2e_coverage.yaml`. *(Note: `FW-LPC-CLI` is out of scope until `TASK-249` implements `pac lpc setup`.)*

---

## 1. Context & Preconditions
- **Initial State / Fixture:** Sandboxed `tmp_path` project directory populated with synthetic game assets via `CliAppDriver` wrapping `click.testing.CliRunner`.
- **Active Runtime Mode:** In-process `CliRunner` execution (no GUI window).

---

## 2. Declarative Workflow Steps (Action-State DSL)

### Scenario A: Runtime Inspection (`pac info`) & Schema Export (`pac schema export`)

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `run_pac` | `["info"]` | Exits with code `0` and prints framework version and environment diagnostics. |
| 2 | `run_pac` | `["schema", "export", "--output-dir", "<tmp_schemas>"]` | Exits with code `0` and writes valid JSON Schema files into `<tmp_schemas>`. |

### Scenario B: Isolated Preview Validation & Sprite Build CLI

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `run_pac` | `["preview", "--help"]` / dry validation against missing scene | Help prints cleanly (exit `0`); invalid/missing scene path fails with non-zero exit code and actionable error message. |
| 2 | `run_pac` | `["sprite", "build", "--help"]` | Command entrypoint is registered and reports expected options cleanly. |

---

## 3. Boundary & Error Scenarios
- Invoking `pac schema export` with an unwritable or invalid target reports a clear error without leaving partial corrupted files.
- Unknown subcommands or invalid flags return non-zero exit codes with Click usage guidance.
