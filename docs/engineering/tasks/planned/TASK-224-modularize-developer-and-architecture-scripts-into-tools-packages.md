---
id: TASK-224
title: modularize-developer-and-architecture-scripts-into-tools-packages
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-224: Catalog and modularize architectural, documentation, and lifecycle scripts into cohesive tools packages (indexing, arch_graph, task_lifecycle, spec_governance)."
tags: [task, harness_optimization, tooling, refactoring, scripts]
---

# TASK-224: Modularize Developer and Architecture Scripts into `tools/` Packages

## metadata
- **Status:** PLANNED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `5cd0ad23-81aa-456c-881d-2935039127df`
  - **Implementation Conversation ID:** `None`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-224-thoughts.md](../../../scratch/TASK-224-thoughts.md)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-224-preparation-logs.zip](./TASK-224-preparation-logs.zip)
    - Implementation Logs: [TASK-224-logs.zip](./TASK-224-logs.zip)
    - Retrospective Logs: [TASK-224-retro-logs.zip](./TASK-224-retro-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; keep only intentional CLI entrypoint shims.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol`) for renaming classes, methods, or modules where applicable.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md`.
  2. **AST Navigation:** Explore package inventories and symbols via `inspect_ast.py`.
  3. **Targeted View Only:** Exploratory full-file reads on Python source files (>200 lines) are strictly prohibited.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md`.
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Over the course of the project, numerous developer automations, architectural visualizers, and governance routines were authored as standalone scripts in `scripts/` and across various `.agents/skills/*/scripts/`.
While simple asset pipeline helpers (such as sprite crop/conversion tools) appropriately belong in `scripts/`, several complex subsystems exceed or approach the 400 LOC ceiling or duplicate AST/git logic across separate files.
This task catalogs all candidate subsystems for Phase 2 modularization into dedicated `tools/` packages. The exact subset to implement will be decided during task review/elaboration.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Subsystem Candidate Catalog:** All candidate clusters are clearly evaluated with LOC metrics, cohesion rationale, and proposed `tools/` package targets.
- [ ] **Selection & Scope Freeze:** During task refinement, select which candidate packages will be moved and structured under `tools/`.
- [ ] **Decomposition & Ceiling Compliance:** Any target module exceeding 250–300 LOC (such as `generate_interactive_graph.py` at 468 LOC or `finalize_task.py` at 402 LOC) is decomposed into cohesive submodules strictly $\le 400$ LOC.
- [ ] **Test Coverage & Location:** All migrated logic is tested under `tests/tools/<subsystem>/`.
- [ ] **Backward-Compatible Entry Points:** Thin root forwarding scripts remain in `scripts/` (e.g. `scripts/update_code_index.py`) so existing commands in developer workflows and prechecks continue to function seamlessly.

### 3. Architecture & Design Specification (Candidate Clusters)

The following candidates are identified across the workspace:

#### Candidate 1: Architectural Indices & Module Mapping (`tools/indexing/` or `tools/codebase_index/`)
- **Current Scripts:**
  - `scripts/update_module_map.py` (251 LOC)
  - `scripts/update_code_index.py` (227 LOC)
  - `scripts/update_test_index.py` (266 LOC)
- **Rationale:** All three scripts perform AST parsing, layer mapping, and JSON formatting with shared filesystem heuristics. Consolidating them into a cohesive package eliminates code duplication and simplifies index maintenance.
- **Proposed Target:** `tools/indexing/` (`module_map.py`, `code_index.py`, `test_index.py`, `ast_common.py`).

#### Candidate 2: Architecture Graph & Visualization (`tools/arch_graph/` or `tools/graph/`)
- **Current Scripts:**
  - `scripts/generate_interactive_graph.py` (468 LOC - currently exceeds 400 LOC ceiling!)
  - `scripts/generate_dependency_graph.py` (95 LOC)
- **Rationale:** `generate_interactive_graph.py` embeds data extraction, graph layout calculations, and large HTML/CSS/JS strings into a single file. Decomposing it into `tools/arch_graph/` (e.g. `extractor.py`, `layout.py`, `html_renderer.py`) resolves compliance violations and improves maintainability.

#### Candidate 3: Task & Session Lifecycle Engine (`tools/task_lifecycle/`)
- **Current Scripts:**
  - `.agents/skills/finalize-task/scripts/finalize_task.py` (402 LOC - at 400 LOC ceiling!)
  - `.agents/skills/finalize-preparation-task/scripts/finalize_preparation.py` (165 LOC)
  - `.agents/skills/finalize-retro/scripts/finalize_retro.py` (163 LOC)
  - `.agents/skills/finalize-spec-session/scripts/finalize_spec_session.py` (203 LOC)
- **Rationale:** These scripts duplicate git checks, branch verifications, zip archiving of conversation logs, and YAML frontmatter manipulations. Extracting them into `tools/task_lifecycle/` unifies common archive/git utilities.

#### Candidate 4: Specification Governance & Drift Engine (`tools/spec_governance/`)
- **Current Scripts:**
  - `scripts/generate_spec_overview.py` (216 LOC)
  - `scripts/check_spec_drift.py` (214 LOC)
  - `scripts/spec_hash.py` (26 LOC)
- **Rationale:** Combines spec document parsing, feature/requirement hash generation, and drift detection against test decorators into a unified specification governance engine.

---

### Non-Candidate Scripts (Preserved in `scripts/` or local skills)
- `scripts/compile_story.py` (63 LOC)
- `scripts/build_player_spritesheet.py` (62 LOC)
- `scripts/apply_spritesheet_transparency.py` (38 LOC)
- `scripts/crop_backgrounds_to_16_9.py` (16 LOC)
- `scripts/export_sprites.py` (11 LOC)
- `scripts/loop_detector.py` (247 LOC - Active Antigravity tool hook in `.antigravity/hooks.json`)

---

## II. HOW (Implementation Log)
To be populated during execution.

---

## III. QA (Validation & Quality Gate)
To be executed after selection and implementation.

---

## IV. Retrospective & Efficiency Analysis
To be populated upon closing.

---

## V. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-224-logs.zip`.
- [ ] Update `Execution Logs Archive` link.
- [ ] Commit completed task file and logs archive.

