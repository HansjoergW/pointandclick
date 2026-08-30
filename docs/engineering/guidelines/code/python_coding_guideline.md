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
| CDE-PYT-006-C-02 | Verify function argument count is <= 5. | Tool | `ruff` (PLR0913, PLR0917, max-args = 5) |
| CDE-PYT-006-C-03 | Verify maximum branch count is <= 12. | Tool | `ruff` (PLR0912, max-branches = 12) |
| CDE-PYT-006-C-04 | Verify maximum statement count is <= 50. | Tool | `ruff` (PLR0915, max-statements = 50) |
| CDE-PYT-006-C-05 | Verify maximum nested blocks depth is <= 4. | Tool | `ruff` (PLR1702, max-nested-blocks = 4) |
| CDE-PYT-006-C-06 | Verify `pyproject.toml` configures all required complexity and size limits. | Test | `test_ruff_complexity_and_metrics_configuration` |

---

## CDE-PYT-007 Named and Keyword-Only Arguments
**Description:** Functions and methods must use keyword-only argument separators (`*`) for parameters beyond the primary target to prevent parameter order hallucinations. Callers must supply parameters by name.

### Examples
#### Good
> [!TIP]
> Keyword-only separator ensures explicit parameter naming at call sites.
```python
def configure_entity(entity: Entity, *, speed: float = 100.0, scale: float = 1.0) -> None:
    ...

configure_entity(player, speed=150.0, scale=1.2)
```

#### Bad
> [!WARNING]
> Positional primitive parameters leading to silent order errors.
```python
def configure_entity(entity: Entity, speed: float, scale: float) -> None:
    ...

configure_entity(player, 1.2, 150.0)  # Inverted speed and scale
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-007-C-01 | Verify functions define at most 1 positional argument via Ruff `max-positional-args = 1`. | Tool | `ruff` (PLR0917, max-positional-args = 1) |
| CDE-PYT-007-C-02 | Verify `pyproject.toml` sets `max-positional-args = 1`. | Test | `test_ruff_complexity_and_metrics_configuration` |

---
