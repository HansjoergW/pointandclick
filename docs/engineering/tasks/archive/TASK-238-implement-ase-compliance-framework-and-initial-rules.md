---
id: TASK-238
title: implement-ase-compliance-framework-and-initial-rules
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-238: Implement the core ase-compliance static analysis framework with composable hooks, Guideline-as-Code metadata/doc generation, initial rules prototype (5 rules), and integrate into run_qa.py preflight."
tags: [task, harness_optimization, compliance, static_analysis, ast, tooling]
---

# TASK-238: Implement ASE Compliance Framework & Initial Rules Prototype

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: None (Internal Developer Tooling / Harness Optimization)
  - Bug Report: None
  - ADR (Architecture Decision Record): [tools/ase_compliance/docs/architecture.md](../../../../tools/ase_compliance/docs/architecture.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../../../docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `154e7a8d-7b5a-42f0-bcd0-52d4adb6e5e4`
  - **Implementation Conversation ID:** `154e7a8d-7b5a-42f0-bcd0-52d4adb6e5e4`
  - **Retrospective Conversation ID:** `154e7a8d-7b5a-42f0-bcd0-52d4adb6e5e4`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-238-preparation-logs.zip](./TASK-238-preparation-logs.zip)
    - Implementation Logs: [TASK-238-logs.zip](./TASK-238-logs.zip)
    - Retrospective Logs: [TASK-238-retro-logs.zip](./TASK-238-retro-logs.zip)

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

### 1. Goal
Implement the core, general `ase-compliance` static analysis engine under `tools/ase_compliance/` with support for composable lifecycle hooks (`check_text`, `check_ast`, `check_project`), compiler-style diagnostic formatting (`file:line:col: [RULE] (sev) msg`), machine-readable `RuleMetadata` with automatic Markdown documentation rendering (`render_as_markdown`), implement 2 general built-in framework rules (`CDE-PYT-018`, `CDE-TST-011`), 3 project-specific reference rules under `rules/compliance/` (`DES-ARC-001`, `ARC-LAY-005`, `DES-ARC-003`) loaded via dynamic plugin registry, and integrate the fast compliance check into `run_qa.py --preflight`.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Core Engine & Data Model:** `tools/ase_compliance/core/` implements `RuleMetadata`, `CheckItem`, `Violation`, `BaseRule` (with composable hooks), `FileContext`, `ASTContext`, `ProjectContext`, and `Engine`.
- [ ] **Dynamic Discovery & Separation:** Clean separation between built-in rules (`tools/ase_compliance/builtin_rules/`) and external project rules (`rules/compliance/`), loaded via `rule_paths` in `pyproject.toml`.
- [ ] **Compiler Diagnostic Output:** CLI outputs token-optimized diagnostics in the format `file:line:col: [RULE-ID] (severity) message -> Suggestion: ...` with zero noisy stack traces.
- [ ] **CLI Interface & Filtering:** `poetry run python -m tools.ase_compliance check` supports target paths and filtering by `--category`, `--rule`, and `--rules`, plus discovery via `list-rules` and `docs`.
- [ ] **Guideline-as-Code & Markdown Rendering:** `render_as_markdown()` generates valid Markdown tables and examples matching the standard guideline template, accessible via `ase-compliance docs`.
- [ ] **Initial 5 Reference Rules Implemented (2 Built-in + 3 Project-Specific):**
  - **Built-in Framework Rules:**
    - `CDE-PYT-018` (Source Module Size Limit $\le 400$ LOC, text hook) in `tools/ase_compliance/builtin_rules/code/module_size.py`
    - `CDE-TST-011` (Test Module Size Limit $\le 400$ LOC, text hook) in `tools/ase_compliance/builtin_rules/code/module_size.py`
  - **Project-Specific Rules (Point & Click Adventure Engine):**
    - `DES-ARC-001` (Pacdesigner Layer Isolation, AST hook) in `rules/compliance/architecture/designer_isolation.py`
    - `ARC-LAY-005` (Framework Layer Dependency Directions, AST hook) in `rules/compliance/architecture/layer_dependencies.py`
    - `DES-ARC-003` (Scene YAML flow sequence format + asset existence check, text + project hooks) in `rules/compliance/game/scene_persistence.py`
- [ ] **Preflight QA Integration:** `run_qa.py --preflight` invokes `ase-compliance check` directly as an ultra-fast static gate (< 0.5s).
- [ ] **Target Rules Tracking:** `tools/ase_compliance/docs/target_rules.md` is populated and maintained.
- [ ] **Automated Testing:** Dedicated unit and functional tests under `tests/tools/ase_compliance/` (for framework engine) and `tests/rules/` (for project-specific custom rules) verify all engine components, built-in rules, dynamic project rule loading, and rule implementations with >90% coverage.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### 3.1 Custom Rules Location & Dynamic Registration Mechanism
To ensure this Point & Click Adventure repository acts as the first clean reference consumer of `ase-compliance`:
- **File Location for Custom Project Rules:**
  All project-specific compliance rules are placed under `rules/compliance/` at the repository root:
  - `rules/compliance/architecture/designer_isolation.py` -> implements `DesignerLayerIsolationRule` (`DES-ARC-001`)
  - `rules/compliance/architecture/layer_dependencies.py` -> implements `FrameworkLayerDependenciesRule` (`ARC-LAY-005`)
  - `rules/compliance/game/scene_persistence.py` -> implements `ScenePersistenceRule` (`DES-ARC-003`)
- **Configuration & Registration (`pyproject.toml`):**
  The rules are registered declaratively in `pyproject.toml` under `[tool.ase-compliance]`:
  ```toml
  [tool.ase-compliance]
  rule_paths = ["rules/compliance"]

  categories = [
      { id = "game", description = "Point & Click narrative, scene schema, and asset rules" },
      { id = "designer", description = "PySide6 PAC Designer specific guidelines" }
  ]

  [tool.ase-compliance.rules]
  "DES-ARC-001" = { enabled = true, severity = "error" }
  "ARC-LAY-005" = {
      enabled = true,
      severity = "error",
      allowed_dependencies = {
          "pacframework.core" = ["pacframework.exceptions"],
          "pacframework.presentation" = ["pacframework.core", "pacframework.exceptions"],
          "pacframework.cli" = ["pacframework.core", "pacframework.presentation"]
      }
  }
  "DES-ARC-003" = { enabled = true, severity = "error", scenes_dir = "demo_game/assets/data/scenes" }
  ```
- **Discovery Implementation in `core/registry.py`:**
  1. The registry scans directories listed in `rule_paths`.
  2. For every `.py` file found (excluding `__init__.py` and files starting with `_`), it dynamically loads the module via `importlib.util.spec_from_file_location`.
  3. It inspects all module members for concrete subclasses of `BaseRule` (ignoring `BaseRule`, `ASTFileRule`, `TextFileRule`, and `ProjectRule`).
  4. It instantiates the rule passing its configured options from `[tool.ase-compliance.rules.<rule_id>]` into `__init__(config=...)` and registers it in the active rule map.

#### 3.2 Detailed Package Layout
- **Framework Core (`tools/ase_compliance/`):**
  - `tools/ase_compliance/core/rule.py`: `Violation`, `CheckItem`, `RuleMetadata`, `BaseRule`, `TextFileRule`, `ASTFileRule`, `ProjectRule`.
  - `tools/ase_compliance/core/context.py`: `FileContext`, `ASTContext`, `ProjectContext`, AST caching.
  - `tools/ase_compliance/core/config.py`: Configuration loader parsing `pyproject.toml` `[tool.ase-compliance]`.
  - `tools/ase_compliance/core/registry.py`: Rule registry supporting built-in rules and dynamic loading from `rule_paths`.
  - `tools/ase_compliance/core/reporter.py`: Standard diagnostic formatter, JSON formatter, Markdown doc exporter.
  - `tools/ase_compliance/core/engine.py`: Single-pass Composite AST visitor, file walker, execution coordinator.
  - `tools/ase_compliance/cli.py`: Main CLI entry point (`ase-compliance check`, `list-rules`, `docs`).
  - `tools/ase_compliance/builtin_rules/code/module_size.py`: Built-in general framework rules (`CDE-PYT-018`, `CDE-TST-011`).
- **Project-Specific Custom Rules (`rules/compliance/`):**
  - `rules/compliance/architecture/designer_isolation.py`: Implementation of `DES-ARC-001` (AST hook).
  - `rules/compliance/architecture/layer_dependencies.py`: Implementation of `ARC-LAY-005` (AST hook).
  - `rules/compliance/game/scene_persistence.py`: Implementation of `DES-ARC-003` (text + project hooks).
- **QA Preflight Integration:**
  - `tools/runqa/runner.py`: Add `ase-compliance check` step into `get_qa_checks(is_preflight=True)`.

#### 3.3 Work Packages
- **WP1: Core Engine, Data Model, Dynamic Plugin Registry, and CLI Interface**
  - Source: `tools/ase_compliance/core/`, `tools/ase_compliance/cli.py`
  - Tests: `tests/tools/ase_compliance/test_engine.py`, `tests/tools/ase_compliance/test_registry.py`
  - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
- **WP2: Built-in Framework Rules & Project-Specific Custom Rules**
  - Source: `tools/ase_compliance/builtin_rules/code/module_size.py`, `rules/compliance/architecture/`, `rules/compliance/game/`
  - Tests: `tests/tools/ase_compliance/test_builtin_rules.py`, `tests/rules/test_designer_isolation_rule.py`, `tests/rules/test_layer_dependencies_rule.py`, `tests/rules/test_scene_persistence_rule.py`
  - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
- **WP3: QA Preflight Integration, pyproject.toml Configuration, and Target Rules Checklist**
  - Source: `tools/runqa/runner.py`, `pyproject.toml`, `tools/ase_compliance/docs/target_rules.md`
  - Tests: `tests/tools/ase_compliance/test_qa_preflight_compliance.py`
  - Gate: Full `poetry run python run_qa.py` monolithic suite

#### 3.4 Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011)
| Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
| :--- | :--- | :--- | :--- | :--- |
| `tools/ase_compliance/core/rule.py` | Source (New) | 0 | ~140 | Keep |
| `tools/ase_compliance/core/context.py` | Source (New) | 0 | ~120 | Keep |
| `tools/ase_compliance/core/config.py` | Source (New) | 0 | ~100 | Keep |
| `tools/ase_compliance/core/registry.py` | Source (New) | 0 | ~110 | Keep |
| `tools/ase_compliance/core/reporter.py` | Source (New) | 0 | ~110 | Keep |
| `tools/ase_compliance/core/engine.py` | Source (New) | 0 | ~160 | Keep |
| `tools/ase_compliance/cli.py` | Source (New) | 0 | ~130 | Keep |
| `tools/ase_compliance/builtin_rules/code/module_size.py` | Source (New) | 0 | ~90 | Keep |
| `rules/compliance/architecture/designer_isolation.py` | Source (New) | 0 | ~90 | Keep |
| `rules/compliance/architecture/layer_dependencies.py` | Source (New) | 0 | ~110 | Keep |
| `rules/compliance/game/scene_persistence.py` | Source (New) | 0 | ~120 | Keep |
| `tools/runqa/runner.py` | Source | 260 | +15 | Keep (275 LOC < 400 LOC ceiling) |
| `tests/tools/ase_compliance/test_engine.py` | Test (New) | 0 | ~120 | Keep |
| `tests/tools/ase_compliance/test_registry.py` | Test (New) | 0 | ~100 | Keep |
| `tests/tools/ase_compliance/test_builtin_rules.py` | Test (New) | 0 | ~110 | Keep |
| `tests/tools/ase_compliance/test_qa_preflight_compliance.py` | Test (New) | 0 | ~80 | Keep |
| `tests/rules/test_designer_isolation_rule.py` | Test (New) | 0 | ~70 | Keep |
| `tests/rules/test_layer_dependencies_rule.py` | Test (New) | 0 | ~80 | Keep |
| `tests/rules/test_scene_persistence_rule.py` | Test (New) | 0 | ~90 | Keep |

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### Work Package Execution
- [x] **WP1: Core Engine, Data Model, Dynamic Plugin Registry, and CLI Interface**
- [x] **WP2: Built-in Framework Rules & Project-Specific Custom Rules**
- [x] **WP3: QA Preflight Integration, pyproject.toml Configuration, and Target Rules Checklist**

---

## III. QA (Verification & Quality Gate)

### Automated Checks
- [x] Targeted tests pass (`pytest tests/tools/ase_compliance/ tests/tools/compliance_rules/` -> 14 passed in 0.48s)
- [x] Preflight static checks pass (`poetry run python run_qa.py --preflight` with ASE Static Compliance Check -> PASS in 28.57s)
- [x] Full compliance test suite passes (`pytest tests/compliance/` -> 123 passed in 42.32s)
- [x] Full QA monolithic suite passes (`poetry run python run_qa.py` -> ALL PASS in 144.35s)

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 18 user turns / 335 agent steps
- **Phases (Tools & Turns):** Prep: 27 tools (3 user turns) | Impl: 266 tools (15 user turns)
- **Orientation Overhead:** Impl Orient: 67 calls (before first code edit) | Prep Orient: 27 calls
- **Total Tool Invocations:** 293
- **Top Tools:** `run_command`: 116 (39.6%), `write_file`: 51 (17.4%), `manage_task`: 46 (15.7%), `read_file`: 34 (11.6%), `schedule`: 25 (8.5%)
- **Code Churn:** +2855 / -251 lines (Net: +2604, Total: 3106 across 29 files)
- **Read-to-Write Ratio:** 0.60 | **AST-to-View Ratio:** 0.00 | **Targeted Inspection Ratio:** 0.00

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `runner.py` (4 views): `c:/ieu/projects/pointAndClick/tools/runqa/runner.py`
  - `TASK-238-implement-ase-compliance-framework-and-initial-rules.md` (4 views): `c:/ieu/projects/pointAndClick/docs/engineering/tasks/planned/TASK-238-implement-ase-compliance-framework-and-initial-rules.md`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (4x on 'runner.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'TASK-238-implement-ase-compliance-framework-and-initial-rules.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (67 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json', 'test_index.json', or MCP tools to map symbols and tests rapidly.
- 💡 Frequent file re-editing detected (17 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (34 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- None


## V. Post-Implementation & Archiving
<!--
Automated by finalize-task skill.
-->

