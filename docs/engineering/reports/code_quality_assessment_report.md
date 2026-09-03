---
id: DOC-CODE-QUALITY-ASSESSMENT-REPORT
title: Code Quality Assessment Report
type: general
status: approved
description: Documentation document for Code Quality Assessment Report.
tags: [documentation, code_quality_assessment_report]
---

# Code Quality Assessment & Rule Engineering Report

## Executive Summary
This report presents a senior-level, code-level quality assessment across `pacframework` (`src/`), `demo_game/`, and `tests/`. 
The analysis focuses strictly on **Code Consistency, Naming Patterns, Pythonic Design Patterns, Docstring Depth, Type Safety, and Error Handling**, specifically optimized for **Agentic Software Engineering (ASE)**.

### Why Optimize for Agentic Coding?
When autonomous AI agents (like Antigravity/ASE) develop and maintain code, ambiguity is the primary source of bugs and token waste:
1. **Zero Hallucination via Determinism:** Strict signatures (e.g. `*` keyword-only parameters, explicit return types, value objects) remove guessing and trial-and-error edits.
2. **Context Efficiency via Complete Docstrings:** Rich Google-style docstrings with explicit `Args:`, `Returns:`, and `Raises:` allow agents to understand class APIs without reading full source files.
3. **Fail-Fast Automated Guardrails:** Rules enforced via Ruff, Pyright, and AST tests instantly detect regressions before test execution.

---

## 1. Assessment Findings & Identified Inconsistencies

During the comprehensive scan of the repository, the following code-level patterns and inconsistencies were identified:

| Category | Current State & Pattern Issues | Agentic Impact |
| :--- | :--- | :--- |
| **Docstrings (`D`)** | 24 public methods/inits lack docstrings; missing trailing blank lines in Google docstrings (`D413`); some docstrings lack explicit `Raises:` sections. | Agents cannot determine whether a method raises custom exceptions without inspecting implementation code. |
| **Exception Names (`N818`)** | `ActionNotAvailable` is missing the `Error` suffix required by PEP-8 and the exception naming convention (`*Error`). | Agents confuse exceptions with action enum/state classes. |
| **Exception Chaining (`TRY`)** | Some `except Exception as e:` blocks instantiate new exceptions or log errors without explicit `from e` chaining (`TRY400`, `TRY003`). | Stack traces are broken, hindering automated root-cause localization. |
| **Path Operations (`PTH`)** | Builtin `open(file, ...)` is used in 12 locations instead of `Path.read_text()` / `Path.open()` / `Path.write_text()`. | Inconsistent path handling between primitive OS strings and `pathlib.Path`. |
| **Type Precision (`ANN`)** | 53 usages of `Any` (e.g. in component registry factories and serialization hooks) where generic bounds (`TypeVar`, `BaseModel`, `Mapping[str, Any]`) can be used. | Pyright cannot catch attribute access typos on `Any` types during static checking. |
| **Test Assertions (`PT`)** | Composite assertions (e.g. `assert a and b`) in 9 unit tests instead of individual atomic assertions (`assert a`, `assert b`). | Test failures don't pinpoint which half of the condition failed. |
| **Container Typings** | Inconsistent usage of concrete types (`list[Point]`, `dict[str, Any]`) in method signatures instead of abstract collection protocols (`Sequence[Point]`, `Mapping[str, Any]`). | Forces callers to convert iterables or tuples into concrete lists unnecessarily. |

---

## 2. Proposed Rules for Adoption

Below is the catalogue of proposed rules, complete with rationale, concrete Good/Bad code examples, enforcement strategies, and Agentic ROI.

---

### Rule 1: `CDE-DOC-001` Mandatory Exception Documentation in Docstrings
**Concept:** Every function or method that explicitly raises an exception (or forwards a domain error) must document it under a `Raises:` section in its docstring.

#### Examples
> [!TIP]
> **Good:** Method explicitly documents all thrown errors with trigger condition.
```python
def load_scene(*, scenes_path: Path, scene_id: str) -> SceneModel:
    """Load and validate a SceneModel from the specified directory.

    Args:
        scenes_path: Directory path where scene JSON files are located.
        scene_id: The scene identifier.

    Returns:
        The validated SceneModel instance.

    Raises:
        SceneNotFoundError: If the scene file cannot be found at the given path.
        ValidationError: If the JSON file does not conform to SceneModel schema.
    """
```

> [!WARNING]
> **Bad:** Method raises exceptions silently without declaring them in the docstring.
```python
def load_scene(*, scenes_path: Path, scene_id: str) -> SceneModel:
    """Load and validate a SceneModel."""
    if not (scenes_path / f"{scene_id}.json").exists():
        raise SceneNotFoundError(scene_id=scene_id)
```

- **Enforcement Strategy:** Ruff rule `D` (Google docstring convention) + AST compliance test checking that any AST `Raise` node within a public function corresponds to a `Raises:` line in `ast.get_docstring()`.
- **Agentic ROI:** Agents writing integration tests or error-handling flows know exactly what exceptions to catch without exploring internal function implementations.

---

### Rule 2: `CDE-EXC-001` Strict Exception Naming and Inheritance (`*Error`)
**Concept:** All custom exceptions must inherit from `EngineError` and strictly end with the `Error` suffix (e.g. `ActionNotAvailable` -> `ActionNotAvailableError`).

#### Examples
> [!TIP]
> **Good:** Exception has `Error` suffix and inherits from domain root exception.
```python
class ActionNotAvailableError(EngineError):
    """Raised when a requested animation action is not available for a sprite."""
```

> [!WARNING]
> **Bad:** Exception lacks `Error` suffix, causing ambiguity with state enums or action descriptors.
```python
class ActionNotAvailable(EngineError): ...
```

- **Enforcement Strategy:** Ruff rule `N818` (`error-suffix-on-exception-name`) + AST compliance test in `tests/compliance/code/test_exceptions.py`.
- **Agentic ROI:** Prevents agent hallucinations when importing symbols (e.g. confusing action enum `ActionNotAvailable` with exception class).

---

### Rule 3: `CDE-EXC-002` Explicit Exception Chaining and Diagnostic Logging
**Concept:** When catching an exception and raising a custom engine error, re-raise explicitly using `from e`. When logging an exception in an error handler, use `logger.exception()` or `logger.error(..., exc_info=True)` to preserve traceback context.

#### Examples
> [!TIP]
> **Good:** Exception chain is preserved via `from e` and logged with full traceback.
```python
try:
    data = json.loads(content)
except json.JSONDecodeError as e:
    logger.exception("Failed to parse scene JSON from %s", path)
    raise SchemaValidationError(file_path=str(path), message=str(e)) from e
```

> [!WARNING]
> **Bad:** Broken exception context and opaque error logging.
```python
try:
    data = json.loads(content)
except json.JSONDecodeError as e:
    logger.error("Error occurred")
    raise SchemaValidationError(file_path=str(path))  # Context lost
```

- **Enforcement Strategy:** Ruff rules `TRY003`, `TRY400`, `B904` (`raise-without-from-inside-except`).
- **Agentic ROI:** In autonomous debugging loops, the agent receives the full nested traceback in the test failure output, allowing instant one-shot root cause identification.

---

### Rule 4: `CDE-TYP-001` Abstract Input Collections (`Sequence` / `Mapping`)
**Concept:** Function and method input parameters accepting collections must type-annotate abstract protocols (`collections.abc.Sequence`, `collections.abc.Mapping`, `collections.abc.Iterable`) instead of concrete mutable types (`list`, `dict`), unless mutation of the input is explicitly intended.

#### Examples
> [!TIP]
> **Good:** Accepts any sequence (list, tuple) and returns a concrete immutable tuple or list.
```python
from collections.abc import Sequence

def compute_polygon_bounds(*, vertices: Sequence[Point]) -> tuple[Point, Point]:
    min_x = min(p.x for p in vertices)
    ...
```

> [!WARNING]
> **Bad:** Inflexibly restricts input to a concrete list.
```python
def compute_polygon_bounds(*, vertices: list[Point]) -> tuple[Point, Point]: ...
```

- **Enforcement Strategy:** Pyright type checking + AST compliance rule.
- **Agentic ROI:** Agents don't have to emit redundant `list(...)` conversions when passing tuples or immutable sequences into framework functions.

---

### Rule 5: `CDE-PTH-001` Idiomatic Pathlib Operations (`no-builtin-open`)
**Concept:** File reading, writing, and path manipulations must use `pathlib.Path` methods (`Path.read_text()`, `Path.write_text()`, `Path.open()`) rather than builtin `open()`.

#### Examples
> [!TIP]
> **Good:** Clean, expressive pathlib file operations.
```python
content = config_path.read_text(encoding="utf-8")
```

> [!WARNING]
> **Bad:** Builtin open call with string/path conversions.
```python
with open(config_path, encoding="utf-8") as f:
    content = f.read()
```

- **Enforcement Strategy:** Ruff rule `PTH` (flake8-use-pathlib: `PTH123`, `PTH100`, `PTH107`, `PTH110`).
- **Agentic ROI:** Eliminates string-vs-Path type mismatch bugs across OS file systems.

---

### Rule 6: `CDE-TST-001` Atomic Pytest Assertions and Fixture Purity
**Concept:** Tests must avoid composite assertions (e.g. `assert a and b`) and must declare explicit fixture dependencies rather than accessing module-level mutable state.

#### Examples
> [!TIP]
> **Good:** Two separate, atomic assertions with informative error reporting.
```python
assert view.inventory_ui.enabled is True
assert view.inventory_ui.hovered_item_id == "small_key"
```

> [!WARNING]
> **Bad:** Combined assertion obscures which condition failed.
```python
assert view.inventory_ui.enabled is True and view.inventory_ui.hovered_item_id == "small_key"
```

- **Enforcement Strategy:** Ruff rule `PT018` (`pytest-composite-assertion`) + `PT004`, `PT011`.
- **Agentic ROI:** When a test fails in QA, the agent sees the exact failing variable and value in `pytest` output without having to add debug print statements.

---

### Rule 7: `CDE-NAM-001` Boolean Flag and Property Naming Consistency
**Concept:** Boolean variables, parameters, attributes, and property getters must use standard prefix verbs (`is_`, `has_`, `can_`, `should_`, `enabled`), avoiding bare adjectives or ambiguous nouns.

#### Examples
> [!TIP]
> **Good:** Unambiguous boolean naming.
```python
class UIComponent:
    is_active: bool
    has_focus: bool
    can_receive_input: bool
```

> [!WARNING]
> **Bad:** Ambiguous boolean names.
```python
class UIComponent:
    active: bool
    focus: bool
    input: bool
```

- **Enforcement Strategy:** AST compliance test scanning class field definitions and boolean parameter names.
- **Agentic ROI:** Eliminates hallucinations where agents guess whether a property is named `active`, `is_active`, or `enabled`.

---

## 3. Tooling & Enforcement Roadmap

To enforce these standards automatically and protect the codebase without human micromanagement, the following tool configuration is recommended:

### Step 1: Extend Ruff Configuration (`pyproject.toml`)
Enable the following high-value rule sets in `[tool.ruff.lint]`:
```toml
select = [
    "E", "F", "W", "I", "UP", "B", "SIM", "RUF",
    "C901",    # Complexity
    "PLR0912", # Max branches
    "PLR0915", # Max statements
    "PLR0917", # Max positional arguments
    "PLR1702", # Max nesting depth
    "N",       # PEP-8 Naming (catches N818 exception naming)
    "D",       # pydocstyle (Google convention, docstrings)
    "PTH",     # flake8-use-pathlib (PTH123, etc.)
    "TRY",     # tryceratops / exception hygiene (TRY003, TRY400)
    "PT",      # flake8-pytest-style (PT018 atomic assertions)
    "PIE",     # flake8-pie (clean code idioms)
    "RET",     # flake8-return (clean return branching)
]
```

### Step 2: AST Compliance Test Suite (`tests/compliance/`)
Add dedicated AST compliance test files:
- `tests/compliance/code/test_docstrings_and_raises.py`: Verifies `Raises:` documentation in public APIs.
- `tests/compliance/code/test_exception_hierarchy.py`: Verifies `*Error` naming and `EngineError` base.
- `tests/compliance/code/test_boolean_naming.py`: Verifies `is_`, `has_`, `can_` prefixes on boolean fields.

---

## 4. Prioritization & Next Steps

| Priority | Initiative | Implementation Effort | ROI for AI Agents |
| :---: | :--- | :---: | :---: |
| **P1** | **Exception Hygiene & Rename `ActionNotAvailable` -> `ActionNotAvailableError`** | Low (1 Task) | **High:** Eliminates broken tracebacks and symbol ambiguity. |
| **P1** | **Pathlib Modernization (`PTH`) & Atomic Assertions (`PT018`)** | Low (Auto-fixable via `ruff --fix`) | **High:** Deterministic test diagnostics and path handling. |
| **P2** | **Docstring Completeness & `Raises:` Documentation** | Medium (1 Task) | **High:** Zero-hallucination context ingestion for AI agents. |
| **P2** | **Abstract Collection Types (`Sequence`/`Mapping`)** | Medium (1 Task) | **Medium:** Eliminates redundant type casting in callers. |
| **P3** | **Boolean Naming Normalization (`is_`, `has_`)** | Medium (1 Task) | **Medium:** Standardized property and parameter access. |

---
*Report generated for TASK-082 (Code-Level Quality Assessment & Rule Engineering).*
