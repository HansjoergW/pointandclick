---
id: TASK-172
title: optimize-keyword-only-compliance-whitelisting-for-qt-and-framework
type: task
status: COMPLETED
task_type: HARNESS_OPTIMIZATION
description: "Optimize keyword-only compliance checker (CDE-PYT-007) with wildcard, prefix, and namespace rules for PySide6 Qt methods, avoiding repetitive manual whitelisting in pyproject.toml."
tags: [task, harness_optimization, compliance, keyword-only, pyproject, pyside6, ast]
---

# TASK-172: Optimize Keyword-Only Compliance Whitelisting for Qt and Framework

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Active Guidelines: [docs/engineering/guidelines/code/python_coding_guideline.md](../../guidelines/code/python_coding_guideline.md) (`CDE-PYT-007`)
  - Lessons Learned: [docs/engineering/lessons_learned.md](../../lessons_learned.md) (`LL-IMP-004`)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `734628b2-3990-4a58-a33b-67f8a1c78cff`
  - **Preparation Conversation ID:** `a5b6bdfa-71cd-4c9e-8862-15032b47346e`
  - **Design & Thought Log:** [TASK-172-thoughts.md](../../../scratch/TASK-172-thoughts.md)
  - **Execution Logs Archive:** [TASK-172-logs.zip](./TASK-172-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **AST- & Index-First Code Exploration:** Investigating, navigating, or inspecting symbol signatures, bodies, inheritance, and test mappings must strictly use AST inspection tools (`inspect-ast` / `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py`) and indices (`code_index.json`, `test_index.json`). Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Currently, the keyword-only call compliance checker (`tests/compliance/code/test_keyword_only_calls.py`) verifies that every method call in `src/` uses keyword arguments unless the exact method name is listed in `pyproject.toml`. Because PySide6 and Qt components expose hundreds of standard C++ wrapper methods (`findChildren`, `emit`, `setFlags`, `setData`, `setHorizontalHeaderLabels`, `setSectionResizeMode`, `insertRow`, `setItem`, etc.), implementing new UI dialogs in `pacdesigner` triggers repetitive compliance failures and forces agents into lengthy trial-and-error edits in `pyproject.toml`.
The goal of this task is to enhance the keyword-only compliance checker to support namespace/object heuristics and method prefix/category matching for PySide6 Qt calls, while strictly preserving keyword-only enforcement on domain and internal framework code.

### 2. Functional & Technical Acceptance Criteria
- [x] `tests/compliance/code/test_keyword_only_calls.py` recognizes method calls on Qt objects without requiring every individual Qt method name to be listed in `pyproject.toml`.
- [x] Supported heuristics and configuration include:
  - `allowed_method_prefixes` in `[tool.compliance.keyword_only_calls]` for standard prefixes (e.g. `set`, `add`, `mouse`, `wheel`, `key`, `drag`, `drop`, `paint`, `close`, `resize`).
  - Native recognition for signal `.emit()` calls and Qt event handler overrides (methods ending in `Event`, e.g. `closeEvent`, `mousePressEvent`).
  - Addition of PySide6 namespaces (`QtCore`, `QtWidgets`, `QtGui`, `PySide6`) to `allowed_namespaces`.
- [x] `KeywordOnlyConfig` in `tests/compliance/support/config_loader.py` is updated to load and type `allowed_method_prefixes: tuple[str, ...]`.
- [x] Redundant individual Qt method names in `pyproject.toml` (`[tool.compliance.keyword_only_calls.allowed_methods.pyside6_qt]`) are pruned and consolidated to ~30 non-prefixed core methods.
- [x] Keyword-only enforcement on `pacframework` core domain objects, models, entities, and services remains 100% strict (no regressions on internal code).
- [x] Preflight (`run_qa.py --preflight`) and full QA gate (`run_qa.py`) pass cleanly.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Target Files:**
  - `tests/compliance/code/test_keyword_only_calls.py` (Current: ~80 LOC)
  - `tests/compliance/support/config_loader.py` (Current: ~108 LOC)
  - `pyproject.toml` (`[tool.compliance.keyword_only_calls]`)
- **Schema & Configuration Specification in `pyproject.toml`:**
  ```toml
  [tool.compliance.keyword_only_calls]
  allowed_namespaces = [
      "arcade", "logging", "math", "re", "time", "dataclasses", "operator",
      "QtCore", "QtWidgets", "QtGui", "PySide6"
  ]
  allowed_constructor_prefixes = ["Q"]
  allowed_method_prefixes = [
      "set", "add", "mouse", "wheel", "key", "drag", "drop", "paint", "close", "resize"
  ]
  allowed_builtins = [ ... ]

  [tool.compliance.keyword_only_calls.allowed_methods]
  pyside6_qt = [
      "connect", "disconnect", "exec", "show", "hide", "close", "scale",
      "fitInView", "expandAll", "itemData", "data", "findChildren", "scaled",
      "isNull", "clearSelection", "removeRow", "beginResetModel", "endResetModel",
      "createIndex", "hasIndex", "blockSignals", "itemChange", "removeItem",
      "cb", "selectionChanged", "showMessage", "insertRow", "setItem", "item",
      "Signal", "start", "waitForFinished", "getOpenFileName", "getSaveFileName",
      "getExistingDirectory"
  ]
  ```
- **AST Visitor Heuristics in `PositionalCallChecker`:**
  1. **Namespace Check:** Calls qualified by `allowed_namespaces` (e.g. `QtWidgets.QMessageBox.warning(...)`).
  2. **Constructor Prefix:** Constructor calls starting with `allowed_constructor_prefixes` (`Q*`).
  3. **Method Prefix Check:** Method attribute calls starting with any prefix in `allowed_method_prefixes` (e.g. `.setText(...)`, `.addWidget(...)`, `.setSectionResizeMode(...)`).
  4. **Qt Event & Signal Heuristics:**
     - Calls to `.emit(...)` on attributes are permitted.
     - Calls to methods ending in `Event` (e.g. `super().closeEvent(...)`, `mousePressEvent`) are permitted.
  5. **Exact Match:** Existing check against `allowed_builtins` and `allowed_methods`.
- **Work Packages:**
  - **WP1: Update `config_loader.py`**
    - Add `allowed_method_prefixes: tuple[str, ...]` to `KeywordOnlyConfig` dataclass.
    - Parse `allowed_method_prefixes` from `[tool.compliance.keyword_only_calls]` with type validation.
  - **WP2: Enhance `PositionalCallChecker` in `test_keyword_only_calls.py`**
    - Integrate prefix matching (`allowed_method_prefixes`).
    - Add native check for `.emit(...)` and `*Event` methods.
    - Add dedicated unit tests for the checker logic with sample AST snippets (Qt calls vs. domain calls).
  - **WP3: Consolidate `pyproject.toml` Whitelists**
    - Add `allowed_method_prefixes` and updated `allowed_namespaces`.
    - Prune redundant entries from `pyside6_qt` while keeping standard library / collections intact.
  - **WP4: Verification & QA Gate**
    - Run `poetry run pytest tests/compliance/code/test_keyword_only_calls.py`.
    - Run `poetry run python run_qa.py`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Keyword-Only Checker & Config**
  - [MODIFY] `tests/compliance/code/test_keyword_only_calls.py`
  - [MODIFY] `tests/compliance/support/config_loader.py`
  - [MODIFY] `tests/compliance/support/test_compliance_config_loader.py`
  - [MODIFY] `pyproject.toml`

#### Test Code Changes
- [x] **Compliance Tests**
  - [MODIFY] `tests/compliance/code/test_keyword_only_calls.py`
  - [MODIFY] `tests/compliance/support/test_compliance_config_loader.py`

### 3. Execution Log / Notes
- **WP1:** Added `allowed_method_prefixes: tuple[str, ...]` to `KeywordOnlyConfig` in `tests/compliance/support/config_loader.py`, initialized key in `pyproject.toml`, and committed (`50dfff1`).
- **WP2:** Enhanced `PositionalCallChecker` in `tests/compliance/code/test_keyword_only_calls.py` with prefix matching (`func_name.startswith(allowed_method_prefixes)`), signal `.emit(...)` exemption, and `*Event` override exemption. Added dedicated test `test_positional_call_checker_prefix_and_event_heuristics` and committed (`2ae915f`).
- **WP3:** Added PySide6 namespaces (`QtCore`, `QtWidgets`, `QtGui`, `PySide6`) and standard prefixes (`set`, `add`, `mouse`, `wheel`, `key`, `drag`, `drop`, `paint`, `close`, `resize`) to `[tool.compliance.keyword_only_calls]`. Pruned ~50 redundant entries from `pyside6_qt`. Updated `test_compliance_config_loader.py` and test index, then committed (`220712e`).
- **WP4:** Verified via `run_qa.py --preflight` and executed full project QA gate `run_qa.py` (all checks passed).

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Compliance Tests:** `poetry run pytest tests/compliance/code/test_keyword_only_calls.py`
- [x] **Full Static & QA Gate:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Module size limits enforced ($\le 400$ LOC).
  - `tests/compliance/code/test_keyword_only_calls.py`: 128 LOC
  - `tests/compliance/support/config_loader.py`: 84 LOC

### 3. Test & Verification Output
```bash
========================================================================
  SUMMARY (111.63s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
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
- **User Turns / Agent Steps:** 7 user turns / 107 agent steps
- **Phases (Tools & Turns):** Prep: 33 tools (6 user turns) | Impl: 60 tools (1 user turns)
- **Orientation Overhead:** Impl Orient: 6 calls (before first code edit) | Prep Orient: 33 calls
- **Total Tool Invocations:** 93
- **Top Tools:** `run_command`: 41 (44.1%), `view_file`: 22 (23.7%), `replace_file_content`: 11 (11.8%), `manage_task`: 8 (8.6%), `schedule`: 8 (8.6%)
- **Code Churn:** +254 / -197 lines (Net: +57, Total: 451 across 6 files)
- **Read-to-Write Ratio:** 3.40 | **AST-to-View Ratio:** 0.23 | **Targeted Inspection Ratio:** 0.23

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `pyproject.toml` (4 views): `c:/ieu/projects/pointAndClick/pyproject.toml`
  - `TASK-172-optimize-keyword-only-compliance-whitelisting-for-qt-and-framework.md` (4 views): `c:/ieu/projects/pointAndClick/docs/engineering/tasks/active/TASK-172-optimize-keyword-only-compliance-whitelisting-for-qt-and-framework.md`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (4x on 'pyproject.toml'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'TASK-172-optimize-keyword-only-compliance-whitelisting-for-qt-and-framework.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Multiple failed commands detected (3 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (4 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (22 view_file calls) without consulting architectural indexes. Consult 'code_index.json' or 'test_index.json' first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- None


## V. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-172-logs.zip`.
- [ ] Update execution logs archive link.
- [ ] Commit task documentation and code.
