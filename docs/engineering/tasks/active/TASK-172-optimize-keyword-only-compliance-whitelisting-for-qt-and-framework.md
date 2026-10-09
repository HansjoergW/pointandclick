---
id: TASK-172
title: optimize-keyword-only-compliance-whitelisting-for-qt-and-framework
type: task
status: IN_PROGRESS
task_type: HARNESS_OPTIMIZATION
description: "Optimize keyword-only compliance checker (CDE-PYT-007) with wildcard, prefix, and namespace rules for PySide6 Qt methods, avoiding repetitive manual whitelisting in pyproject.toml."
tags: [task, harness_optimization, compliance, keyword-only, pyproject, pyside6, ast]
---

# TASK-172: Optimize Keyword-Only Compliance Whitelisting for Qt and Framework

## metadata
- **Status:** PLANNED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Active Guidelines: [docs/engineering/guidelines/code/python_coding_guideline.md](../../guidelines/code/python_coding_guideline.md) (`CDE-PYT-007`)
  - Lessons Learned: [docs/engineering/lessons_learned.md](../../lessons_learned.md) (`LL-IMP-004`)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a5b6bdfa-71cd-4c9e-8862-15032b47346e`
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
- [ ] `tests/compliance/code/test_keyword_only_calls.py` recognizes method calls on Qt objects without requiring every individual Qt method name to be listed in `pyproject.toml`.
- [ ] Supported heuristics and configuration include:
  - `allowed_method_prefixes` in `[tool.compliance.keyword_only_calls]` for standard prefixes (e.g. `set`, `add`, `mouse`, `wheel`, `key`, `drag`, `drop`, `paint`, `close`, `resize`, `change`).
  - Native recognition for signal `.emit()` calls and Qt event handler overrides (methods ending in `Event`, e.g. `closeEvent`, `mousePressEvent`).
  - Addition of PySide6 namespaces (`QtCore`, `QtWidgets`, `QtGui`, `PySide6`) to `allowed_namespaces`.
- [ ] `KeywordOnlyConfig` in `tests/compliance/support/config_loader.py` is updated to load and type `allowed_method_prefixes: tuple[str, ...]`.
- [ ] Redundant individual Qt method names in `pyproject.toml` (`[tool.compliance.keyword_only_calls.allowed_methods.pyside6_qt]`) are pruned and consolidated to ~15-20 non-prefixed core methods.
- [ ] Keyword-only enforcement on `pacframework` core domain objects, models, entities, and services remains 100% strict (no regressions on internal code).
- [ ] Preflight (`run_qa.py --preflight`) and full QA gate (`run_qa.py`) pass cleanly.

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
      "emit", "connect", "disconnect", "exec", "show", "hide", "close",
      "scale", "fitInView", "expandAll", "itemData", "data", "findChildren",
      "beginResetModel", "endResetModel", "createIndex", "hasIndex",
      "blockSignals", "insertRow", "removeRow", "setItem", "item"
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
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Keyword-Only Checker & Config**
  - [MODIFY] `tests/compliance/code/test_keyword_only_calls.py`
  - [MODIFY] `tests/compliance/support/config_loader.py`
  - [MODIFY] `pyproject.toml`

#### Test Code Changes
- [ ] **Compliance Tests**
  - [MODIFY] `tests/compliance/code/test_keyword_only_calls.py`

### 3. Execution Log / Notes
*(To be populated during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Compliance Tests:** `poetry run pytest tests/compliance/code/test_keyword_only_calls.py`
- [ ] **Full Static & QA Gate:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Module size limits enforced ($\le 400$ LOC).

### 3. Test & Verification Output
```bash
# Output of run_qa.py
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **Turns & Steps:** TBD
- **Tool Distribution:** TBD
- **Code Churn:** TBD

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:** TBD
- **Inspection Loops:** TBD

### 3. Detected Recurrences & Lessons Evaluated
- TBD

### 4. Actionable Lessons Learned for Repository
- None

---

## V. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-172-logs.zip`.
- [ ] Update execution logs archive link.
- [ ] Commit task documentation and code.
