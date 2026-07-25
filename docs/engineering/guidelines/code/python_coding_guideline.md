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
