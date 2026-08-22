---
description: "Guidelines for Functional and Unit Test Structure"
prefix: "CDE-TST"
---

# Test Structure Guidelines

## CDE-TST-001 Mirrored Source Structure and Naming for Unit Tests
**Description:** Unit tests under `tests/functional/unit/` must strictly mirror the package and module structure of `src/`. Test files must follow `test_<modulename>.py` or optionally `test_<modulename>_<subcase>.py` if splitting test concerns for a single source module.

### Examples
#### Good
> [!TIP]
> Standard mirrored module test and specialized subcase test.
```text
src/pacframework/core/scene/scene_manager.py
tests/functional/unit/pacframework/core/scene/test_scene_manager.py
tests/functional/unit/pacframework/core/scene/test_scene_manager_z_order.py
```

#### Bad
> [!WARNING]
> Flat test files, unmirrored directories, or test names not matching any source module.
```text
tests/functional/test_scene_manager.py
tests/functional/unit/test_scene_manager.py
tests/functional/unit/pacframework/core/scene/test_unrelated_feature.py
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-001-C-01 | Verify all unit test files under `tests/functional/unit/` follow `test_<module>[_<subcase>].py` matching a valid `src/` module. | Test | `tests/compliance/code/test_test_structure.py::test_unit_tests_mirror_source_structure` |

---

## CDE-TST-002 No Loose Test Files in Functional Root
**Description:** All functional tests must be organized into `unit/`, `integration/`, or `e2e/` subdirectories. No `test_*.py` files are allowed directly in the root of `tests/functional/`.

### Examples
#### Good
> [!TIP]
> Tests located inside designated categorization subdirectories.
```text
tests/functional/unit/pacframework/core/navigation/test_pathfinding.py
tests/functional/integration/test_gameplay_loop.py
```

#### Bad
> [!WARNING]
> Test files placed directly in functional root directory.
```text
tests/functional/test_movement_controllers.py
tests/functional/test_perspective_scaling.py
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-002-C-01 | Verify that no `test_*.py` files exist directly in `tests/functional/`. | Test | `tests/compliance/code/test_test_structure.py::test_no_loose_tests_in_functional_root` |

---
