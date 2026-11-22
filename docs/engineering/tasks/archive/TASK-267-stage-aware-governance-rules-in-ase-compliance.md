---
id: TASK-267
title: Stage-Aware Governance Rules in ASE Compliance
type: task
status: validating
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-267: Implement stage-aware compliance execution (--stage) in ase_compliance, fold task_governance and spec_governance into ase_compliance, and migrate all lifecycle skills to invoke ase_compliance directly."
tags: [task, harness_optimization, ase_compliance, task_governance, spec_governance, stages]
---

# TASK-267: Stage-Aware Governance Rules in ASE Compliance

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: [task_workflows.md](../../harness/task_workflows.md) (`HRN-TSK-001`)
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
  - Related Tasks:
    - [TASK-266-type-specific-task-workflows-and-compliance-gates.md](../archive/TASK-266-type-specific-task-workflows-and-compliance-gates.md)
    - [TASK-268-mandate-independent-subagent-audit-for-harness-feature-and-refactoring-tasks.md](../archive/TASK-268-mandate-independent-subagent-audit-for-harness-feature-and-refactoring-tasks.md)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `b6dd84f1-687c-40ad-a2be-be33bb3c6cd4`
  - **Implementation Conversation ID:** `b6dd84f1-687c-40ad-a2be-be33bb3c6cd4`
  - **Retrospective Conversation ID:** `b6dd84f1-687c-40ad-a2be-be33bb3c6cd4`
  - **Design & Thought Log:** [TASK-267-thoughts.md](../../../scratch/TASK-267-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-267-preparation-logs.zip](./TASK-267-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-267-logs.zip](./TASK-267-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-267-retro-logs.zip](./TASK-267-retro-logs.zip) (Optional)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or execute `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py map [package]` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation:** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites strictly via `inspect_ast.py` (`modules`, `symbol`, `find`, `tests`, `signature`, `body`, `imports`, `impact`, `subclasses`, `callers`) or indices (`code_index.json`, `test_index.json`).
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
Extend `tools/ase_compliance/` with first-class lifecycle-stage filtering and execution (`--stage <draft|ready|qa|archive>`), fold `tools/task_governance/` and `tools/spec_governance/` cleanly into `tools/ase_compliance/governance/` (Option B — zero legacy shims), implement stage-aware built-in rules (`DOC-TSK-001`, `DOC-SPC-002`), and migrate all lifecycle skills (`create-task`, `review-task`, `implement-task`, `finalize-task`, `finalize-spec-session`, `review-spec`), scripts, and `HRN-TSK-001` to invoke the official `tools.ase_compliance` tool directly. Project-specific rules under `rules/compliance/` default to `QA` with opt-in stage declaration and optional `pyproject.toml` stage overrides.

### 2. Functional & Technical Acceptance Criteria
- [x] **AC1 (Stage-Aware Core Engine & CLI):** `tools.ase_compliance` defines `LifecycleStage` (`draft`, `ready`, `qa`, `archive`), `RuleMetadata.stages` (default `(LifecycleStage.QA,)`), `FileContext.stage` / `ProjectContext.stage` / `ASTContext.stage`, `RuleRegistry.filter_rules(..., stage=...)` (supporting optional `[tool.ase-compliance.rules.<ID>]` `stages` override), `ComplianceEngine.run_checks(..., stage=...)`, and CLI `--stage` on both `check` (default `qa`) and `list-rules`.
- [x] **AC2 (Zero Regression for Project Rules):** All existing project-specific rules under `rules/compliance/` run unchanged under `--stage qa` (`run_qa.py`) without requiring edits, and any rule under `rules/compliance/` can opt into additional stages via `RuleMetadata.stages` or `pyproject.toml` `stages` config.
- [x] **AC3 (Folded Governance Modules — Option B):** `tools/task_governance/` (`contracts.py`, `archive_checks.py`, `validator.py` — preserving `TSK-ARCH-AUDIT-001` from `TASK-268`) and `tools/spec_governance/` (`parser.py`, `hasher.py`, `drift.py`, `overview.py`) are moved into `tools/ase_compliance/governance/task/` and `tools/ase_compliance/governance/spec/`, and the old top-level `tools/task_governance/` and `tools/spec_governance/` packages are removed cleanly with no legacy shims.
- [x] **AC4 (Stage-Aware Task & Spec Built-In Rules):** `TaskWorkflowIntegrityRule` (`DOC-TSK-001`) declares `stages=(DRAFT, READY, QA, ARCHIVE)` and dispatches validation according to `context.stage` (folder-inferred `draft`/`ready` in `QA`; explicit `draft`/`ready`/`archive` otherwise). A new built-in `SpecificationDriftRule` (`DOC-SPC-002`) in `tools/ase_compliance/builtin_rules/docs/spec_drift_rule.py` replaces the empty stub in `rules/compliance/spec/governance.py` and enforces zero spec drift in `stages=(QA, ARCHIVE)`.
- [x] **AC5 (Unified Skill, Script & Caller Migration):** `create_task.py`, `finalize_task.py`, `finalize_spec_session.py`, `rules/compliance/spec/spec_rules.py`, `tools/task_efficiency/dashboard/builder.py`, lifecycle skills (`create-task`, `review-task`, `implement-task`, `finalize-task`, `finalize-spec-session`, `review-spec`), and `docs/engineering/harness/task_workflows.md` (`HRN-TSK-001`) all reference `tools.ase_compliance` directly (including `ase_compliance check --stage <stage>` and `tools.ase_compliance.governance.spec.overview` / `hasher`).
- [x] **AC6 (Module Size Compliance & Tests):** Every modified/new source and test file remains $\le 500$ LOC (`CDE-PYT-018` / `CDE-TST-011`). Migrated and new unit tests under `tests/tools/ase_compliance/` verify `--stage` filtering, `pyproject.toml` stage overrides, multi-stage `DOC-TSK-001` (`draft`/`ready`/`qa`/`archive` including `TSK-ARCH-AUDIT-001`), `DOC-SPC-002` drift detection, and CLI exit codes.
- [x] **AC7 (Independent Audit & Full QA Gate):** Independent read-only `research` subagent audit completes with `PASS`, and `poetry run python run_qa.py` passes all checks cleanly.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Target Friction / Governance Scope
- **Source / Trigger:** Workflow Gap — lifecycle governance checks are fragmented across three separate tools (`tools/ase_compliance/`, `tools/task_governance/`, `tools/spec_governance/`) plus an empty `rules/compliance/spec/governance.py` stub, forcing skills to call different CLIs per phase.
- **Affected Skills / Scripts / Rules:**
  - `tools/ase_compliance/core/` (`rule.py`, `context.py`, `registry.py`, `engine.py`, `config.py`)
  - `tools/ase_compliance/cli.py`
  - `tools/ase_compliance/builtin_rules/docs/` (`task_rules.py`, new `spec_drift_rule.py`)
  - `tools/ase_compliance/governance/task/` (moved from `tools/task_governance/`: `contracts.py`, `archive_checks.py`, `validator.py`)
  - `tools/ase_compliance/governance/spec/` (moved from `tools/spec_governance/`: `parser.py`, `hasher.py`, `drift.py`, `overview.py`)
  - `rules/compliance/spec/` (`governance.py` deleted; `spec_rules.py` import paths updated)
  - `tools/task_efficiency/dashboard/builder.py` (import paths updated)
  - `.agents/skills/` (`create-task`, `review-task`, `implement-task`, `finalize-task`, `finalize-spec-session`, `review-spec`)
  - `docs/engineering/harness/task_workflows.md` (`HRN-TSK-001`)

- **Data Model Changes:**
  - `tools/ase_compliance/core/rule.py`:
    - New `class LifecycleStage(StrEnum)` with members: `DRAFT = "draft"`, `READY = "ready"`, `QA = "qa"`, `ARCHIVE = "archive"`.
    - `RuleMetadata`: add field `stages: tuple[LifecycleStage, ...] = (LifecycleStage.QA,)`.
    - `BaseRule.to_dict()`: include `"stages": [s.value for s in self.effective_stages]`.
    - `BaseRule.effective_stages` property: resolves `self.config.get("stages")` (validated against `LifecycleStage`) if configured in `pyproject.toml`, otherwise returns `self.metadata.stages`.
  - `tools/ase_compliance/core/context.py`:
    - `FileContext`: add `stage: LifecycleStage = LifecycleStage.QA`; update `from_file(cls, *, path: Path, stage: LifecycleStage = LifecycleStage.QA)`.
    - `ASTContext`: add `@property def stage(self) -> LifecycleStage: return self.file_context.stage`.
    - `ProjectContext`: add `stage: LifecycleStage = LifecycleStage.QA`; update `from_workspace(cls, *, workspace_root: Path, all_files: list[Path] | None = None, stage: LifecycleStage = LifecycleStage.QA)`.

- **Interface & API Changes:**
  - `tools/ase_compliance/core/registry.py`:
    - `RuleRegistry.filter_rules(self, *, categories: list[str] | None = None, rule_ids: list[str] | None = None, stage: LifecycleStage | None = None) -> list[BaseRule]` — when `stage is not None`, keeps only rules where `stage in r.effective_stages`.
  - `tools/ase_compliance/core/engine.py`:
    - `ComplianceEngine.run_checks(self, *, targets: list[Path] | None = None, rules: list[BaseRule] | None = None, is_single_file_target: bool = False, stage: LifecycleStage = LifecycleStage.QA) -> list[Violation]` — propagates `stage` to `FileContext.from_file` and `ProjectContext.from_workspace`.
  - `tools/ase_compliance/cli.py`:
    - Add `--stage` (`choices=[s.value for s in LifecycleStage]`, default `LifecycleStage.QA.value`) to `check` subparser; pass `stage` into `registry.filter_rules(...)` and `engine.run_checks(...)`.
    - Add optional `--stage` filter to `list-rules` subparser and print each rule's effective stages.
  - `tools/ase_compliance/builtin_rules/docs/task_rules.py` (`DOC-TSK-001`):
    - Declare `stages=(LifecycleStage.DRAFT, LifecycleStage.READY, LifecycleStage.QA, LifecycleStage.ARCHIVE)`.
    - In `check_text`: when `context.stage == LifecycleStage.QA`, keep existing folder-inferred behavior (`tasks/planned/` -> `"draft"`, `tasks/active/` -> `"ready"`, `tasks/archive/` exempt); when `context.stage in (DRAFT, READY, ARCHIVE)`, validate explicitly at `stage=context.stage.value` (including `TSK-ARCH-AUDIT-001` and QA stamp checks in `ARCHIVE`).
  - `tools/ase_compliance/builtin_rules/docs/spec_drift_rule.py` (`DOC-SPC-002`, NEW):
    - `SpecificationDriftRule(ProjectRule)` with `stages=(LifecycleStage.QA, LifecycleStage.ARCHIVE)` calling `audit_spec_drift(repo_root=context.workspace_root)` and emitting `Violation`s for any drifted spec/marker item.
  - `tools/ase_compliance/governance/task/` & `tools/ase_compliance/governance/spec/`:
    - Preserve existing public symbols (`validate_task_content`, `validate_task_file`, `SUBAGENT_AUDIT_QA_CHECKBOX`, `audit_spec_drift`, `compute_spec_hash`, `generate_all_overviews`, etc.) under the new canonical package paths.

- **Design Decisions & Patterns:**
  - **Option B (Unified Official Tool, Zero Legacy Shims):** Skills and QA scripts invoke `poetry run python -m tools.ase_compliance check --stage <stage> [target]` directly. Old `tools/task_governance/` and `tools/spec_governance/` directories and the empty `rules/compliance/spec/governance.py` stub are deleted cleanly per the "No Backwards Compatibility / Legacy Shims" guardrail.
  - **Default-Safe Stage Opt-In for Project Rules:** Existing project rules under `rules/compliance/` inherit `stages=(LifecycleStage.QA,)` automatically; future project rules can declare `stages=(...)` in `RuleMetadata` or override via `pyproject.toml` `[tool.ase-compliance.rules."<ID>"] stages = [...]`.
  - **Clean Layer Separation (`tools/`):** `tools/ase_compliance/core/` remains generic and never imports `governance/`; `builtin_rules/docs/` imports from `tools/ase_compliance/governance/`; `src/` never imports `tools/`.
  - **Single-File vs Project-Wide `--stage archive`:** When `finalize_task.py` runs `ase_compliance check --stage archive <task_file>`, `is_single_file_target=True` executes `DOC-TSK-001` (`TextFileRule`) on that exact task file (which already runs `audit_spec_drift` for `FEATURE_IMPLEMENTATION` tasks via `archive_checks.py`). When `run_qa.py` (`--stage qa`) or `finalize-spec-session` (`--stage archive --rule DOC-SPC-002`) runs workspace-wide, `DOC-SPC-002` (`ProjectRule`) executes `check_project()`.

- **Target Files & Work Packages:**
  - [x] **WP1: Stage-Aware Core Engine, Registry, Config Override & CLI (`tools/ase_compliance/core/` + `cli.py`)**
    - Source: `tools/ase_compliance/core/rule.py` (MODIFY), `tools/ase_compliance/core/context.py` (MODIFY), `tools/ase_compliance/core/registry.py` (MODIFY), `tools/ase_compliance/core/engine.py` (MODIFY), `tools/ase_compliance/cli.py` (MODIFY)
    - Tests: `tests/tools/ase_compliance/test_stages.py` (NEW), `tests/tools/ase_compliance/test_engine.py` (MODIFY)
    - Gate: `poetry run pytest tests/tools/ase_compliance/ -v` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: Fold `task_governance` & `spec_governance` into `tools/ase_compliance/governance/` & Implement Stage-Aware Built-In Rules**
    - Source:
      - Move `tools/task_governance/{contracts,archive_checks,validator}.py` -> `tools/ase_compliance/governance/task/` (DELETE old `tools/task_governance/`)
      - Move `tools/spec_governance/{parser,hasher,drift,overview}.py` -> `tools/ase_compliance/governance/spec/` (DELETE old `tools/spec_governance/`)
      - `tools/ase_compliance/builtin_rules/docs/task_rules.py` (MODIFY — multi-stage `DOC-TSK-001`)
      - `tools/ase_compliance/builtin_rules/docs/spec_drift_rule.py` (NEW — stage-aware `DOC-SPC-002`)
      - `rules/compliance/spec/governance.py` (DELETE empty stub)
      - `rules/compliance/spec/spec_rules.py` (MODIFY imports)
      - `tools/task_efficiency/dashboard/builder.py` (MODIFY imports)
    - Tests:
      - Move `tests/tools/task_governance/test_validator.py` -> `tests/tools/ase_compliance/test_task_governance.py` (MODIFY imports)
      - Move `tests/tools/spec_governance/test_{drift,hasher,overview}.py` -> `tests/tools/ase_compliance/test_spec_{drift,hasher,overview}.py` (MODIFY imports)
      - `tests/tools/compliance_rules/test_spec_rules.py` (MODIFY imports)
      - `tests/tools/ase_compliance/test_builtin_doc_rules.py` (MODIFY — test multi-stage `DOC-TSK-001` & `DOC-SPC-002`)
    - Gate: `poetry run pytest tests/tools/ -v` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: Migrate Lifecycle Skills, Scripts & `HRN-TSK-001` to Official `ase_compliance --stage` CLI**
    - Source:
      - `.agents/skills/create-task/scripts/create_task.py` (MODIFY imports)
      - `.agents/skills/create-task/SKILL.md` (MODIFY drift command)
      - `.agents/skills/review-task/SKILL.md` (MODIFY `--stage ready` & drift command)
      - `.agents/skills/implement-task/SKILL.md` (MODIFY `--stage archive` & drift command)
      - `.agents/skills/finalize-task/scripts/finalize_task.py` (MODIFY to invoke `ase_compliance` stage `archive`)
      - `.agents/skills/finalize-task/SKILL.md` (MODIFY docs)
      - `.agents/skills/finalize-spec-session/scripts/finalize_spec_session.py` (MODIFY overview & drift command)
      - `.agents/skills/finalize-spec-session/SKILL.md` (MODIFY docs)
      - `.agents/skills/review-spec/SKILL.md` (MODIFY hasher path)
      - `docs/engineering/harness/task_workflows.md` (MODIFY `HRN-TSK-001` canonical commands)
    - Tests: `tests/skills/test_create_task.py` (MODIFY imports) + dry-run `poetry run python -m tools.ase_compliance check --stage ready docs/engineering/tasks/active/TASK-267-...md` and `list-rules --stage archive`
    - Gate: `poetry run pytest tests/skills/ tests/tools/ -v` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP4: Independent Read-Only Subagent Audit & Full QA Gate**
    - Verification: Invoke read-only `research` subagent to audit `TASK-267` deliverables against `HRN-TSK-001` and Design-Freeze, resolve any findings, log verdict in Section II.3, tick Section III.2 audit checkbox, and run `poetry run python run_qa.py`.

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `tools/ase_compliance/core/rule.py` | Source | 162 | +30 | Keep (green zone $\le 500$ LOC) |
  | `tools/ase_compliance/core/context.py` | Source | 82 | +15 | Keep (green zone $\le 500$ LOC) |
  | `tools/ase_compliance/core/registry.py` | Source | 134 | +15 | Keep (green zone $\le 500$ LOC) |
  | `tools/ase_compliance/core/engine.py` | Source | 130 | +15 | Keep (green zone $\le 500$ LOC) |
  | `tools/ase_compliance/cli.py` | Source | 270 | +35 | Keep (green zone $\le 500$ LOC) |
  | `tools/ase_compliance/builtin_rules/docs/task_rules.py` | Source | 125 | +35 | Keep (green zone $\le 500$ LOC) |
  | `tools/ase_compliance/builtin_rules/docs/spec_drift_rule.py` | Source (NEW) | 0 | +75 | Keep (green zone $\le 500$ LOC) |
  | `tools/ase_compliance/governance/task/contracts.py` | Source (MOVE) | 124 | +0 | Keep (green zone $\le 500$ LOC) |
  | `tools/ase_compliance/governance/task/archive_checks.py` | Source (MOVE) | 289 | +0 | Keep (green zone $\le 500$ LOC) |
  | `tools/ase_compliance/governance/task/validator.py` | Source (MOVE) | 467 | -20 (drop standalone CLI) | Keep (green zone $\le 500$ LOC) |
  | `tools/ase_compliance/governance/spec/drift.py` | Source (MOVE) | 259 | +0 | Keep (green zone $\le 500$ LOC) |
  | `tools/ase_compliance/governance/spec/overview.py` | Source (MOVE) | 193 | +0 | Keep (green zone $\le 500$ LOC) |
  | `tools/ase_compliance/governance/spec/parser.py` | Source (MOVE) | 95 | +0 | Keep (green zone $\le 500$ LOC) |
  | `tools/ase_compliance/governance/spec/hasher.py` | Source (MOVE) | 23 | +0 | Keep (green zone $\le 500$ LOC) |
  | `rules/compliance/spec/spec_rules.py` | Source | 339 | +0 (import update) | Keep (green zone $\le 500$ LOC) |
  | `tools/task_efficiency/dashboard/builder.py` | Source | 206 | +0 (import update) | Keep (green zone $\le 500$ LOC) |
  | `.agents/skills/create-task/scripts/create_task.py` | Source | 201 | +0 (import update) | Keep (green zone $\le 500$ LOC) |
  | `.agents/skills/finalize-task/scripts/finalize_task.py` | Source | 512 | +5 (switch gate call) | Keep (soft advisory 500–800 LOC; cohesive archive CLI script) |
  | `.agents/skills/finalize-spec-session/scripts/finalize_spec_session.py` | Source | 276 | +5 | Keep (green zone $\le 500$ LOC) |
  | `tests/tools/ase_compliance/test_stages.py` | Test (NEW) | 0 | +150 | Keep (green zone $\le 500$ LOC) |
  | `tests/tools/ase_compliance/test_engine.py` | Test | 234 | +25 | Keep (green zone $\le 500$ LOC) |
  | `tests/tools/ase_compliance/test_builtin_doc_rules.py` | Test | 99 | +60 | Keep (green zone $\le 500$ LOC) |
  | `tests/tools/ase_compliance/test_task_governance.py` | Test (MOVE) | 464 | +0 (import update) | Keep (green zone $\le 500$ LOC) |
  | `tests/tools/ase_compliance/test_spec_drift.py` | Test (MOVE) | 116 | +0 (import update) | Keep (green zone $\le 500$ LOC) |
  | `tests/tools/ase_compliance/test_spec_hasher.py` | Test (MOVE) | 39 | +0 (import update) | Keep (green zone $\le 500$ LOC) |
  | `tests/tools/ase_compliance/test_spec_overview.py` | Test (MOVE) | 102 | +0 (import update) | Keep (green zone $\le 500$ LOC) |
  | `tests/tools/compliance_rules/test_spec_rules.py` | Test | 184 | +0 (import update) | Keep (green zone $\le 500$ LOC) |
  | `tests/skills/test_create_task.py` | Test | 85 | +0 (import update) | Keep (green zone $\le 500$ LOC) |
- **ADR Reference:** None (governed by `HRN-TSK-001` in `docs/engineering/harness/task_workflows.md`).

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Stage-Aware Core Engine & CLI (`tools/ase_compliance/`)**
  - [MODIFY] `tools/ase_compliance/core/rule.py`
  - [MODIFY] `tools/ase_compliance/core/context.py`
  - [MODIFY] `tools/ase_compliance/core/registry.py`
  - [MODIFY] `tools/ase_compliance/core/engine.py`
  - [MODIFY] `tools/ase_compliance/cli.py`
- [x] **Component: Folded Governance & Stage-Aware Built-In Rules (`tools/ase_compliance/governance/`, `builtin_rules/docs/`, `rules/compliance/spec/`)**
  - [NEW/MOVE] `tools/ase_compliance/governance/task/{contracts,archive_checks,validator}.py` (removed `tools/task_governance/`)
  - [NEW/MOVE] `tools/ase_compliance/governance/spec/{parser,hasher,drift,overview}.py` (removed `tools/spec_governance/`)
  - [MODIFY] `tools/ase_compliance/builtin_rules/docs/task_rules.py`
  - [NEW] `tools/ase_compliance/builtin_rules/docs/spec_drift_rule.py`
  - [DELETE] `rules/compliance/spec/governance.py`
  - [MODIFY] `rules/compliance/spec/spec_rules.py`
  - [MODIFY] `tools/task_efficiency/dashboard/builder.py`

- [x] **Component: Lifecycle Skills, Scripts & `HRN-TSK-001` Migration**
  - [MODIFY] `.agents/skills/create-task/scripts/create_task.py`
  - [MODIFY] `.agents/skills/finalize-task/scripts/finalize_task.py`
  - [MODIFY] `.agents/skills/finalize-spec-session/scripts/finalize_spec_session.py`
  - [MODIFY] `.agents/skills/{create-task,review-task,implement-task,finalize-task,finalize-spec-session,review-spec}/SKILL.md`
  - [MODIFY] `docs/engineering/harness/task_workflows.md`

#### Test Code Changes (New & Modified Tests)
- [x] **Unit & Compliance Tests**
  - [NEW] `tests/tools/ase_compliance/test_stages.py`
  - [MODIFY] `tests/tools/ase_compliance/test_builtin_doc_rules.py`
  - [MOVE] `tests/tools/ase_compliance/test_task_governance.py`
  - [MOVE] `tests/tools/ase_compliance/test_{drift,hasher,overview}.py`
  - [MODIFY] `tests/tools/compliance_rules/test_spec_rules.py`
  - [MODIFY] `tests/skills/test_create_task.py`

### 3. Execution Log / Notes
- **WP1 Completed:** Implemented `LifecycleStage` (`draft`, `ready`, `qa`, `archive`), `RuleMetadata.stages` (default `QA`), `BaseRule.effective_stages` (honoring `pyproject.toml` `stages` override), `FileContext`/`ASTContext`/`ProjectContext.stage`, `RuleRegistry.filter_rules(stage=...)`, `ComplianceEngine.run_checks(stage=...)`, and CLI `--stage` on `check` and `list-rules`. Verified via `tests/tools/ase_compliance/` (38 passed) and `run_qa.py --preflight`.
- **WP2 Completed:** Folded `tools/task_governance/` and `tools/spec_governance/` into `tools/ase_compliance/governance/{task,spec}/` (updating `REPO_ROOT` depth to `parents[4]` and removing legacy top-level packages), upgraded `DOC-TSK-001` to multi-stage `(draft, ready, qa, archive)`, added built-in `DOC-SPC-002` (`SpecificationDriftRule`) replacing the empty `rules/compliance/spec/governance.py` stub, updated `spec_rules.py` & `dashboard/builder.py` imports, and migrated all governance tests under `tests/tools/ase_compliance/`.
- **WP3 Completed:** Migrated `finalize_task.py`, `finalize_spec_session.py`, all 6 lifecycle `SKILL.md` files, `overview.py` generator attribution, and `docs/engineering/harness/task_workflows.md` (`HRN-TSK-001`) to invoke `tools.ase_compliance` directly with `--stage`.
- **WP4 Independent Audit & Remediation:** Fresh read-only `research` subagent (`f66cbd05-c044-4ad2-8671-5f8dd2e882c1`) audited `TASK-267` against Section I & `HRN-TSK-001`, confirming `AC1`/`AC2`/`AC3`/`AC5`/`AC6` and identifying 2 concrete defects + 3 hygiene items: (1) `spec_drift_rule.py` & `test_builtin_doc_rules.py` referenced `spec_hash` instead of `hash`, (2) `task_rules.py` omitted `check_qa_stamp=(target_stage == "archive")`, (3) stale help text in `validator.py`, (4) stale `tools.spec_governance.drift` ref in `docs/ase/spec_session_workflow_guide.md`, and (5) leftover untracked `__pycache__` folders. All 5 items were resolved and re-verified via targeted pytest.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/tools/ tests/skills/ -v`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Modified skill, rule, or governance script verified via test or dry-run
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```bash
========================================================================
  SUMMARY (103.34s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  ASE Static Compliance Check
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest E2E (Scene Designer)
  [PASS]  Pytest Tools
  [PASS]  Pytest Repository Scripts
  [PASS]  Pytest Agent Skills
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
  [PASS]  Pytest Functional (Demo Game)
  [PASS]  Pytest Compliance (Demo Game)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 8 user turns / 69 agent steps
- **Phases (Tools & Turns):** Prep: 48 tools (6 user turns) | Impl: 146 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 27 calls (before first code edit) | Prep Orient: 48 calls
- **Total Tool Invocations:** 194
- **Top Tools:** `edit_file`: 84 (43.3%), `run_command`: 53 (27.3%), `read_file`: 51 (26.3%), `write_file`: 5 (2.6%), `invoke_subagent`: 1 (0.5%)
- **Code Churn:** +848 / -552 lines (Net: +296, Total: 1400 across 39 files)
- **Read-to-Write Ratio:** 1.70 | **AST-to-View Ratio:** 0.06 | **Targeted Inspection Ratio:** 0.08

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (27 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json', 'test_index.json', or MCP tools to map symbols and tests rapidly.
- 💡 Frequent file re-editing detected (3 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (51 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- Folding `tools/task_governance/` and `tools/spec_governance/` into `tools/ase_compliance/governance/` required updating `REPO_ROOT` relative depth (`parents[2]` -> `parents[4]`); checking `REPO_ROOT` paths upfront before moving modules prevented path-resolution regressions.
- The independent read-only `research` subagent audit (`WP4`, `HRN-TSK-001`) proved high value by catching a real `spec_hash` vs `hash` parameter mismatch in `DOC-SPC-002` + its test, as well as missing `check_qa_stamp` wiring in `task_rules.py` archive mode, before running the full QA suite.
- Audited `docs/engineering/lessons_learned.md` for `TASK-267` (no new recurring friction patterns).


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-267-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
