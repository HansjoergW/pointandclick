---
id: TASK-249
title: Implement pac lpc setup CLI Command for LPC Asset Download
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-249: Implement the pac lpc setup CLI command automating localtools/README.md to download and convert LPC spritesheets into a configurable --assets-dir."
tags: [task, feature_implementation, cli, lpc, asset-setup]
---

# TASK-249: Implement pac lpc setup CLI Command for LPC Asset Download

## metadata
- **Status:** PLANNED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Specification: [FW-LPC-CLI.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/fw/FW-LPC-CLI.md) (`F-FW-LPC-CLI-001`)
  - Setup Guide: [localtools/README.md](file:///c:/ieu/projects/pointAndClick/localtools/README.md)
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `d4a829fb-a5f4-42b0-88d7-b605e5ce7566`
  - **Implementation Conversation ID:** `None`
  - **Retrospective Conversation ID:** `None`

---

## I. WHAT (Definition & Scope)

### 1. Goal
Implement the `pac lpc setup` CLI command (per `F-FW-LPC-CLI-001`) to automate cloning `lpcg` and `Universal-LPC-Spritesheet-Character-Generator`, running `import_from_ulpcscg.py` into `--assets-dir` (default: `localtools/lpc-spritesheets/`), handling Python 3.13+ compatibility and `CREDITS.csv` verification, and cleaning up temporary checkouts.

### 2. Functional & Technical Acceptance Criteria
- [ ] `pac lpc setup --assets-dir <path>` clones upstream repositories into a temporary directory, runs `import_from_ulpcscg.py`, and removes temporary checkouts afterward.
- [ ] Handles Python 3.13+ compatibility (`standard-imghdr`) and skips failing `CREDITS.csv` / size-check entries gracefully.
- [ ] Verifies expected category folders and `CREDITS.csv` exist in the target directory and prints clear status output.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `F-FW-LPC-CLI-001` | Feature | `pac lpc setup` CLI command automating LPC asset download & import | [ ] | [ ] | [ ] |

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | [To be populated during review] | - | - | - | - |

---

## II. HOW (Implementation Log)
*(To be populated during implementation)*

---

## III. QA (Validation & Quality Gate)
*(To be executed upon implementation)*

---

## IV. Retrospective & Efficiency Analysis
- None

---

## V. Post-Implementation & Archiving
- [ ] Archive session logs and move task to `docs/engineering/tasks/archive/`.

