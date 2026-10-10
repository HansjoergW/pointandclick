---
id: GDL-PYTHON-CODING
title: Guidelines for Python Coding
type: guideline
status: approved
description: Guidelines for Python Coding
tags: [guidelines, engineering, python, coding]
enforcement: [tool, test, agent]
prefix: CDE-PYT
---

# Python Coding Guidelines

## CDE-PYT-001 Strict Naming Conventions
**Description:** Files, functions, methods, and variables must use `snake_case`. Classes use `PascalCase`, constants use `UPPER_CASE`. Architectural packages must use correct prefixing (`a_business`, `b_adapter`, etc.).

### Examples
#### Good
> [!TIP]
> Correct PEP-8 naming with architectural prefix.
```python
# In a_business/a_entities/feature.py
MAX_RETRIES = 3
class FeatureLifecycle:
    def update_status(self, new_status: str): ...
```

#### Bad
> [!WARNING]
> Mixed naming conventions and wrong package naming.
```python
# In A_Business/feature-entity.py
MaxRetries = 3
class featureLifecycle:
    def UpdateStatus(self, NewStatus: str): ...
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-001-C-01 | Verify `ruff` passes for PEP-8 naming conventions. | Tool | `ruff` (N801, N802, N803, N806) |

---

## CDE-PYT-002 Mandatory Typing and Linting
**Description:** Type hints are required for all function signatures (args + return). Code must pass `pyright`, `ruff check`, and `ruff format`.

### Examples
#### Good
> [!TIP]
> Fully typed function signature.
```python
def calculate_velocity(distance: float, time_sec: int) -> float:
    return distance / time_sec
```

#### Bad
> [!WARNING]
> Missing type hints on arguments and return type.
```python
def calculate_velocity(distance, time_sec):  # ERROR
    return distance / time_sec
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-002-C-01 | Verify `pyright src/` returns exit code 0. | Tool | `poetry run pyright src/` |
| CDE-PYT-002-C-02 | Verify `ruff check src/` returns exit code 0. | Tool | `ruff check` |
| CDE-PYT-002-C-03 | Verify `ruff format --check src/` returns exit code 0. | Tool | `ruff format --check` |

---

## CDE-PYT-003 Standardized Documentation and Logging
**Description:** `print()` is forbidden in production code — use `logging` instead. All public modules, classes, and methods must have docstrings. (See also `ARC-SRV-003`.)

### Examples
#### Good
> [!TIP]
> Logger used instead of print, with docstring.
```python
import logging
logger = logging.getLogger(__name__)

def fetch_data() -> None:
    """Fetches data from the remote server."""
    logger.info("Starting data fetch")
```

#### Bad
> [!WARNING]
> print() used for logging, no docstring.
```python
def fetch_data():
    print("Starting data fetch")  # ERROR
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-003-C-01 | Search for `print(` in `src/` (excluding `d_interface/a_cli/`). | Tool | `ruff` (T201) |
| CDE-PYT-003-C-02 | Ensure no bare exceptions caught without logging. | Test | `tests/compliance/code/test_python_ast_rules.py::test_no_broad_exceptions_without_logging` |

---

## CDE-PYT-004 Standardized Dependency Management
**Description:** Dependencies are managed exclusively with `poetry`. `pip install` and `requirements.txt` are forbidden.

### Examples
#### Good
> [!TIP]
> Dependencies added and run via poetry.
```bash
poetry add rich
poetry run pytest
```

#### Bad
> [!WARNING]
> pip-based dependency management.
```bash
pip install rich > requirements.txt  # ERROR
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-004-C-01 | Verify `pyproject.toml` contains a `[tool.poetry]` section. | Test | `tests/compliance/code/test_packaging_compliance.py::test_pyproject_contains_poetry_or_project_section` |
| CDE-PYT-004-C-02 | Verify `poetry.lock` exists in repository root. | Test | `tests/compliance/code/test_packaging_compliance.py::test_poetry_lock_exists_in_root` |
| CDE-PYT-004-C-03 | Ensure no `requirements.txt` exists in repository. | Test | `tests/compliance/code/test_packaging_compliance.py::test_requirements_txt_is_absent` |

---

## CDE-PYT-005 Conventional Commits
**Description:** All commit messages must follow [Conventional Commits](https://www.conventionalcommits.org/): `<type>(<optional scope>): <description>`.

### Examples
#### Good
> [!TIP]
> Properly formatted commit messages.
```text
feat(auth): add JWT-based login
fix(db): resolve connection timeout issue
refactor: move models to domain package
```

#### Bad
> [!WARNING]
> Unstructured commit messages without type prefix.
```text
added login
fix bug
WIP
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-005-C-01 | Inspect git commit history for conventional commit format. | Human |  |

---

## CDE-PYT-006 Code Complexity and Metrics Limits
**Description:** Functions and methods must adhere to static complexity and size metrics to ensure LLM readability and safe automated refactoring. Functions exceeding thresholds must be split into dedicated helpers or configuration objects.

### Examples
#### Good
> [!TIP]
> Modular function with bundled config model, early returns, and low complexity.
```python
def process_order(data: OrderConfig) -> None:
    if not data.is_valid:
        return
    _apply_discount(data)
    _persist_order(data)
```

#### Bad
> [!WARNING]
> High complexity with 8+ positional arguments and deep branching.
```python
def process_order(item, qty, price, disc, tax, user, addr, pay, notify):
    if item:
        if qty > 0:
            if price > 0:
                ... # 50+ lines of branching logic
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-006-C-01 | Verify McCabe cyclomatic complexity is <= 12. | Tool | `ruff` (C901, max-complexity = 12) |
| CDE-PYT-006-C-02 | Verify function argument count is <= 5 and max positional args is 0. | Tool | `ruff` (PLR0913, PLR0917, max-args = 5, max-positional-args = 0) |
| CDE-PYT-006-C-03 | Verify maximum branch count is <= 12. | Tool | `ruff` (PLR0912, max-branches = 12) |
| CDE-PYT-006-C-04 | Verify maximum statement count is <= 50. | Tool | `ruff` (PLR0915, max-statements = 50) |
| CDE-PYT-006-C-05 | Verify maximum nested blocks depth is <= 4. | Tool | `ruff` (PLR1702, max-nested-blocks = 4) |
| CDE-PYT-006-C-06 | Verify `pyproject.toml` configures all required complexity and size limits. | Test | `test_ruff_complexity_and_metrics_configuration` |

---

## CDE-PYT-007 Named and Keyword-Only Arguments
**Description:** All functions and methods must define their arguments as keyword-only using a leading `*` parameter separator (`max-positional-args = 0`), except for `self`/`cls` and standard dunder methods requiring positional binding. Furthermore, callers across the codebase must supply arguments by name (keyword arguments), verified via AST compliance checking.

### Examples
#### Good
> [!TIP]
> Function defined with `*` and called with explicit argument keywords.
```python
def configure_scene(*, scene_id: str, background_path: str) -> Scene:
    ...

scene = configure_scene(scene_id="intro", background_path="assets/bg.png")
```

#### Bad
> [!WARNING]
> Function defined with positional parameters or called positionally.
```python
def configure_scene(scene_id: str, background_path: str) -> Scene:
    ...

scene = configure_scene("intro", "assets/bg.png")
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-007-C-01 | Ensure functions and methods enforce keyword-only definitions (`*`). | Tool | `ruff` (PLR0917, max-positional-args = 0) |
| CDE-PYT-007-C-02 | Ensure all call sites use keyword arguments (excluding whitelisted builtins). | Test | `test_all_calls_use_keyword_arguments` |

---

## CDE-PYT-008 Geometric and Positional Parameter Encapsulation
**Description:** Functions, methods, and data models must not use loose primitive coordinates (`x: float, y: float`) or size parameters (`width: float, height: float`). They must be encapsulated into structured `Point` or `Dimension` Value Objects.

### Examples
#### Good
> [!TIP]
> Position and size encapsulated as Point and Dimension value objects.
```python
def move_character(*, position: Point, viewport_bounds: Dimension) -> None: ...
```

#### Bad
> [!WARNING]
> Loose primitive coordinates and dimension parameters.
```python
def move_character(*, x: float, y: float, width: float, height: float) -> None: ...
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-008-C-01 | Ensure public function and method signatures encapsulate 2D positions and sizes into Point and Dimension objects. | Test | `test_geometric_and_positional_parameter_encapsulation` |

---

## CDE-PYT-009 No Backwards Compatibility Shims or Legacy Aliases
**Description:** In an unreleased codebase, code must not contain transitional backwards compatibility shims, top-level renames/aliases (e.g. `OldClass = NewClass` in `__init__.py` or module files), fallback property aliases, or flat-to-nested dictionary legacy adaptors. Every symbol, model, and property must have exactly ONE canonical name.

### Examples
#### Good
> [!TIP]
> Direct export of canonical class name without legacy alias.
```python
# In core/inventory/__init__.py
from pacframework.core.inventory.inventory_manager import InventoryManager

__all__ = ["InventoryManager"]
```

#### Bad
> [!WARNING]
> Alias defined purely for backwards compatibility.
```python
# In core/inventory/__init__.py
from pacframework.core.inventory.inventory_manager import InventoryManager

Inventory = InventoryManager  # Deprecated alias
__all__ = ["Inventory", "InventoryManager"]
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-009-C-01 | Verify no module-level class/callable alias assignments or backwards compatibility shims exist in `src/`. | Test | `test_no_backwards_compatibility_shims` |
| CDE-PYT-009-C-02 | Verify that production code in `src/` does not use `hasattr` or `getattr` calls for defensive attribute checks. | Test | `tests/compliance/code/test_no_backwards_compatibility_shims.py::test_no_defensive_hasattr_getattr` |
| CDE-PYT-009-C-03 | Verify that context protocols (*Context) and registry handler functions do not use untyped Any or false optionality (| None) on mandatory subsystems. | Test | `tests/compliance/code/test_no_backwards_compatibility_shims.py::test_no_untyped_context_handlers` |

---

## CDE-PYT-010 Mandatory Exception Documentation in Docstrings
**Description:** Every function or method that explicitly raises an exception (or forwards a custom engine/domain error) must document it under a `Raises:` section in its Google-style docstring. This ensures self-documenting APIs and prevents AI agents from guessing error contracts.

### Examples
#### Good
> [!TIP]
> Docstring explicitly lists all raised exceptions and trigger conditions.
```python
def load_scene(*, scene_id: str) -> SceneModel:
    """Load and validate a SceneModel from disk.

    Raises:
        SceneNotFoundError: If the scene JSON file is missing.
    """
```

#### Bad
> [!WARNING]
> Function raises exceptions without documenting them in a Raises: section.
```python
def load_scene(*, scene_id: str) -> SceneModel:
    """Load and validate a SceneModel from disk."""
    if not path.exists():
        raise SceneNotFoundError(f"Scene {scene_id} missing.")
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-010-C-01 | Verify that functions explicitly raising exceptions document them in a `Raises:` docstring block. | Test | `tests/compliance/code/test_docstring_exceptions.py::test_public_functions_document_raised_exceptions` |

---

## CDE-PYT-011 Strict Exception Naming and Inheritance
**Description:** All custom exceptions must end with the suffix `Error` (per PEP-8 / N818) and inherit from the base `EngineError` hierarchy in `src/pacframework/exceptions.py`. Custom exceptions must never inherit directly from bare `Exception` without engine categorization.

### Examples
#### Good
> [!TIP]
> Custom error inherits from EngineError and ends with Error suffix.
```python
class ActionNotAvailableError(EngineError):
    """Raised when an action cannot be dispatched in the current state."""
```

#### Bad
> [!WARNING]
> Exception inherits directly from Exception or lacks the Error suffix.
```python
class ActionNotAvailable(Exception):
    """Missing Error suffix and base EngineError inheritance."""
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-011-C-01 | Verify all custom exception classes end with `Error` and subclass `EngineError`. | Test | `tests/compliance/code/test_exception_hierarchy_and_naming.py::test_custom_exceptions_naming_and_inheritance` |

---

## CDE-PYT-012 Explicit Exception Chaining and Traceback Logging
**Description:** When re-raising or transforming exceptions in an `except` block, explicit exception chaining (`raise NewError(...) from e`) must be used. When catching exceptions without re-raising, use `logger.exception()` or `logger.error(..., exc_info=True)` to preserve root-cause diagnostic context.

### Examples
#### Good
> [!TIP]
> Explicit chaining with from e preserves the original traceback.
```python
try:
    data = json.loads(content)
except json.JSONDecodeError as e:
    raise InvalidSceneJsonError(f"Malformed JSON: {e}") from e
```

#### Bad
> [!WARNING]
> Exception re-raised without from e chaining, severing diagnostic history.
```python
try:
    data = json.loads(content)
except json.JSONDecodeError as e:
    raise InvalidSceneJsonError(f"Malformed JSON: {e}")
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-012-C-01 | Verify exception re-raising uses explicit `from e` chaining. | Tool | `ruff` (TRY201, B904) |
| CDE-PYT-012-C-02 | Verify exception logging uses `logger.exception` inside except blocks. | Tool | `ruff` (TRY400) |

---

## CDE-PYT-013 Abstract Input Collections in Signatures
**Description:** Public functions and methods should accept abstract collection protocols (`Sequence[T]`, `Mapping[K, V]`, `Iterable[T]`) for read-only input parameters instead of concrete mutable types (`list[T]`, `dict[K, V]`). Concrete collection types may be used for mutable return types or internal state.

### Examples
#### Good
> [!TIP]
> Function accepts Sequence protocol allowing lists, tuples, or custom iterables.
```python
def set_waypoints(*, points: Sequence[Point]) -> None: ...
```

#### Bad
> [!WARNING]
> Function restricts input strictly to mutable concrete list.
```python
def set_waypoints(*, points: list[Point]) -> None: ...
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-013-C-01 | Verify public method signatures favor abstract collection protocols (`Sequence`, `Mapping`). | Test | `tests/compliance/code/test_python_ast_rules.py::test_public_methods_favor_abstract_collection_protocols` |

---

## CDE-PYT-014 Idiomatic Pathlib Operations
**Description:** File system path operations must use `pathlib.Path` methods (`Path.read_text()`, `Path.read_bytes()`, `Path.write_text()`, `Path.open()`, `Path.exists()`). The built-in `open(...)` function and raw `os.path` operations are forbidden in production code.

### Examples
#### Good
> [!TIP]
> File read using idiomatic Path.read_text with UTF-8 encoding.
```python
content = path.read_text(encoding="utf-8")
```

#### Bad
> [!WARNING]
> Builtin open() function used on path string.
```python
with open(path, "r", encoding="utf-8") as f:
    content = f.read()
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-014-C-01 | Verify codebase uses `pathlib.Path` methods instead of `open()` and `os.path`. | Tool | `ruff` (PTH) |
| CDE-PYT-014-C-02 | Ensure AST compliance test detects no builtin `open()` calls in `src/`. | Test | `tests/compliance/code/test_pathlib_usage.py::test_no_builtin_open_in_src` |

---

## CDE-PYT-015 Boolean Flag and Property Naming Consistency
**Description:** Boolean variables, attributes, parameters, and property methods must be prefixed with a boolean qualifier such as `is_`, `has_`, `can_`, or `should_`. Bare nouns or ambiguous flags are prohibited.

### Examples
#### Good
> [!TIP]
> Unambiguous boolean flag naming.
```python
is_walkable: bool = True
has_inventory_item: bool = False
```

#### Bad
> [!WARNING]
> Ambiguous boolean variable name without predicate prefix.
```python
walkable: bool = True
inventory_item: bool = False
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-015-C-01 | Verify boolean attributes and properties use standard predicate prefixes. | Test | `tests/compliance/code/test_python_ast_rules.py::test_boolean_attributes_use_predicate_naming` |

---

## CDE-PYT-016 Google-Style Docstring Completeness
**Description:** All public functions and methods must follow the Google docstring format. Functions taking arguments must document each parameter in an `Args:` section (ensuring exact match with the function signature without missing or obsolete parameters), and functions returning a value must document the return in a `Returns:` section. Semantic quality is enforced via automated AI-as-a-Judge evaluations.

### Examples
#### Good
> [!TIP]
> Complete Google docstring documenting all arguments exactly as defined in the signature and the return value.
```python
def calculate_area(*, width: float, height: float) -> float:
    """Calculate the rectangle area.

    Args:
        width: Width of the rectangle.
        height: Height of the rectangle.

    Returns:
        The computed area.
    """
    return width * height
```

#### Bad
> [!WARNING]
> Public function lacks Args and Returns sections, or contains outdated/missing parameter names in Args.
```python
def calculate_area(*, width: float, height: float) -> float:
    """Calculate the rectangle area.

    Args:
        w: Old width parameter.
    """
    return width * height
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-016-C-01 | Verify all public functions document `Args:` with exact signature parameters and `Returns:` when returning a value. | Test | `tests/compliance/code/test_docstring_completeness.py::test_public_functions_have_complete_google_docstrings` |
| CDE-PYT-016-C-02 | Verify semantic depth and non-tautological explanations in public docstrings via AI SubAgent Judge. | Test | `tests/compliance/code/test_semantic_docstring_judge.py::test_subagent_judge_docstring_semantic_quality` |

---

## CDE-PYT-017 Semantic AST Refactoring Mandate
**Description:** Renaming Python symbols (classes, functions, methods, variables, modules) across files should be executed using semantic AST-based refactoring tools (Rope / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py` via the `refactor-symbol` skill) as the primary approach. Manual text-based find-and-replace across multiple files should be avoided for Python symbols unless AST tooling is inapplicable (e.g. non-Python assets, comments/docstrings, or broken syntax scratch states), and all refactorings must be validated via Pyright.

### Examples
#### Good
> [!TIP]
> Executing symbol renaming via the semantic AST refactoring toolchain as the primary method.
```bash
poetry run python .agents/skills/refactor-symbol/scripts/refactor_symbol.py --file src/pacframework/core/entity.py --symbol OldEntity --new-name NewEntity
```

#### Bad
> [!WARNING]
> Blindly using text-based find-and-replace across multiple files for Python symbols without AST analysis.
```python
# Unchecked global string replacement across multiple files causing collateral changes
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-017-C-01 | Verify AST-based refactoring tooling (`rope`, `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) is used for symbol renames and validated via Pyright. | Test | `tests/compliance/code/test_python_ast_rules.py::test_ast_refactoring_script_is_valid_and_executable` |

---

## CDE-PYT-018 Module Size Limit
**Description:** Python source modules under `src/` must not exceed 400 lines of code. Large modules impair readability, increase LLM orientation friction, and encourage god-classes. Modules approaching or exceeding this limit must be refactored into cohesive subpackages, coordinators, or helper classes. Pre-existing legacy modules exceeding 400 lines are strictly whitelisted and must not grow further.

### Examples
#### Good
> [!TIP]
> Focused module under 400 lines adhering to single-responsibility principles.
```python
# src/pacframework/presentation/coordinators/narrative_coordinator.py (180 lines)
```

#### Bad
> [!WARNING]
> Monolithic god-module exceeding 400 lines mixing multiple responsibilities.
```python
# src/pacframework/presentation/views/big_view.py (800+ lines)
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-018-C-01 | Verify no modules under `src/` exceed 400 lines (or exceed their recorded baseline if whitelisted). | Test | `tests/compliance/code/test_module_size.py::test_module_size_limit` |

---

## CDE-PYT-019 Static Import Integrity (No Dynamic Importlib Bypasses)
**Description:** Production source code under `src/` must rely on explicit, static module imports. Using `importlib` (such as `importlib.import_module`) or `__import__` to resolve or load modules dynamically within framework logic is strictly prohibited. Dynamic imports mask architectural coupling, break static analysis, and circumvent circular dependency detection. Circular dependencies must instead be solved cleanly via protocol interfaces, dependency injection, event-driven decoupling, or subpackage restructuring.

### Examples
#### Good
> [!TIP]
> Static module import at file top-level, or decoupled via Protocol / Dependency Injection.
```python
# In src/pacframework/core/audio/driver.py
import arcade

class ArcadeAudioDriver:
    def __init__(self) -> None:
        self._arcade = arcade
```

#### Bad
> [!WARNING]
> Dynamic module loader call used within function or class to hide dependencies or bypass cycle checks.
```python
# In src/pacframework/core/entities.py
def _resolve_handler():
    import importlib
    handler_module = importlib.import_module("pacframework.core.handlers")  # VIOLATION
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-019-C-01 | Verify production code under `src/` contains zero dynamic `importlib` or `__import__` calls. | Test | `tests/compliance/code/test_python_ast_rules.py::test_no_dynamic_importlib_in_production_code` |

---

## CDE-PYT-020 Prohibit Runtime Mutation of Frozen Domain Objects and Events
**Description:** Production code under `src/` must never mutate immutable `frozen=True` dataclasses or domain events at runtime using `object.__setattr__`, `__setattr__`, or monkey-patching. Bypassing immutability breaks event contracts, introduces unpredictable side effects across subscribers, and circumvents type safety. Engine behavior overrides (such as suppressing audio, cutscenes, or transitions during simulation) must instead be designed declaratively via configuration flags, builder parameters, or coordinator interfaces specified during design freeze.

### Examples
#### Good
> [!TIP]
> Declarative configuration parameter or coordinator option controlling engine side effects.
```python
# In src/pacdesigner/preview/scene_simulator.py
runner = InkRunner(story=story, event_bus=event_bus, suppress_side_effects=True)
```

#### Bad
> [!WARNING]
> Mutating immutable event instances at runtime using object.__setattr__ to disable side effects.
```python
# In src/pacdesigner/preview/scene_simulator.py
def _intercept_event(event: SceneTransitionEvent) -> None:
    object.__setattr__(event, "suppress_transition", True)  # VIOLATION: mutating frozen event
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-020-C-01 | Verify production code under `src/` contains zero calls to `object.__setattr__` or `__setattr__`. | Test | `tests/compliance/code/test_python_ast_rules.py::test_no_object_setattr_in_production_code` |

---

## CDE-PYT-021 UI Method Decomposition by Concern
**Description:** Methods that render, coordinate, or update visual elements in UI components (such as Qt canvas redraws or inspectors in `pacdesigner`) must be proactively decomposed by layer or visual concern. Combining background loading, coordinate transforms, walkbox geometry, and hotspot item updates inside a single monolithic method quickly breaches cyclomatic complexity thresholds (Ruff `PLR0912` branches > 12, `PLR0915` statements > 50). Complex UI routines must be structured into focused private helper methods (e.g. `_load_background_layer()`, `_update_walkbox_item()`, `_update_hotspot_items()`).

### Examples
#### Good
> [!TIP]
> Decomposing scene canvas rebuilds into focused private helpers.
```python
def rebuild_scene(self) -> None:
    """Orchestrate rebuilding canvas items from active scene model."""
    self._clear_items()
    self._rebuild_background_layer()
    self._rebuild_walkbox_items()
    self._rebuild_hotspot_items()
```

#### Bad
> [!WARNING]
> Monolithic method performing layer setup, coordinate mapping, and item creation sequentially.
```python
def rebuild_scene(self) -> None:
    # 80+ lines doing background loading, walkbox pen calculations,
    # hotspot iteration, and transform math inline in one method.
    ...
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-021-C-01 | Verify that UI methods adhere to Ruff complexity thresholds (max 12 branches, max 50 statements). | Tool | `ruff` (`PLR0912`, `PLR0915`) |
| CDE-PYT-021-C-02 | Verify that complex UI canvas rebuilds are decomposed into helper methods per concern. | Agent | Manual Review |








