---
description: "Guidelines for Python Coding"
prefix: "CDE-PYT"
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
**Description:** Type hints are required for all function signatures (args + return). Code must pass `mypy`, `ruff check`, and `ruff format`.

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
| CDE-PYT-002-C-01 | Verify `mypy src/` returns exit code 0. | Tool | `mypy --strict` |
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
| CDE-PYT-003-C-02 | Ensure no bare exceptions caught without logging. | Agent | Check for `except Exception` without `logger.error/exception` |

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
| CDE-PYT-004-C-01 | Verify `pyproject.toml` contains a `[tool.poetry]` section. | Agent | Check `pyproject.toml` for `[tool.poetry]` |
| CDE-PYT-004-C-02 | Verify `poetry.lock` exists in repository root. | Agent | Check file existence |
| CDE-PYT-004-C-03 | Ensure no `requirements.txt` exists in repository. | Agent | Check file absence |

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
