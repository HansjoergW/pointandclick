# ASE Compliance Framework: Target Rules Checklist

This document tracks all engineering guidelines and rules targeted for migration from `tests/compliance/` into the dedicated, token-optimized `ase-compliance` static analysis tool.

> [!IMPORTANT]
> **Separation of Concerns:**
> - **Built-in Rules (`tools/ase_compliance/builtin_rules/`):** General, project-agnostic ASE standards (e.g. module size limits, Google-style docstrings, task document structure, forbidden conversational language). These ship with the framework.
> - **Project-Specific Rules (`rules/compliance/`):** Custom domain and architectural rules specific to this Point & Click Adventure project (e.g. `DES-ARC-*`, `ARC-LAY-*`, scene schema/asset integrity). They are discovered dynamically via `rule_paths = ["rules/compliance"]` in `pyproject.toml`.

---

## 1. Initial Prototype Rules (Implemented in TASK-238)

These 5 reference rules serve as the primary end-to-end verification of the framework, exercising built-in rules, dynamically loaded project rules, and all lifecycle hooks (`check_text`, `check_ast`, `check_project`).

### Built-in Framework Rules (`tools/ase_compliance/builtin_rules/`)
- [x] **`CDE-PYT-018`**: Source Module Size Limits ($\le 400$ LOC)
  - **Type:** Built-in Framework Rule (`tools/ase_compliance/builtin_rules/code/module_size.py`)
  - **Category:** `code`
  - **Hooks:** `check_text`
  - **Target:** Files in configured source directories (e.g. `src/`)
  - **Existing test:** `tests/compliance/code/test_module_size.py`
  - **Status:** Completed in TASK-238

- [x] **`CDE-TST-011`**: Test Module Size Limits ($\le 400$ LOC)
  - **Type:** Built-in Framework Rule (`tools/ase_compliance/builtin_rules/code/module_size.py`)
  - **Category:** `tests`
  - **Hooks:** `check_text`
  - **Target:** Files in configured test directories (e.g. `tests/`)
  - **Existing test:** `tests/compliance/code/test_test_structure_rules.py`
  - **Status:** Completed in TASK-238

### Project-Specific Custom Rules (`rules/compliance/`)
- [x] **`DES-ARC-001`**: Standalone Designer Layer & Package Isolation
  - **Type:** Project Rule (`rules/compliance/architecture/designer_isolation.py`)
  - **Category:** `architecture` / `designer`
  - **Hooks:** `check_ast`
  - **Target:** Verify `src/pacframework/` and `demo_game/` never import `pacdesigner`
  - **Existing test:** `tests/compliance/architecture/test_designer_layer_isolation.py`
  - **Status:** Completed in TASK-238

- [x] **`ARC-LAY-005`**: Strict Layer Dependency Flow
  - **Type:** Project Rule (`rules/compliance/architecture/layer_dependencies.py`)
  - **Category:** `architecture`
  - **Hooks:** `check_ast`
  - **Target:** Enforce allowed directional imports (Core cannot import Presentation/CLI)
  - **Existing test:** `tests/compliance/architecture/test_layers_dependencies.py`
  - **Status:** Completed in TASK-238

- [x] **`DES-ARC-003`**: Scene YAML Flow Coordinates & Scene Asset Integrity (Multi-Faceted)
  - **Type:** Project Rule (`rules/compliance/game/scene_persistence.py`)
  - **Category:** `designer` / `game`
  - **Hooks:** `check_text` (flow sequence formatting) + `check_project` (referenced assets exist)
  - **Target:** Files in `demo_game/assets/data/scenes/*.yaml`
  - **Existing test:** `tests/compliance/document/test_yaml_coordinate_format.py`
  - **Status:** Completed in TASK-238

---

## 2. General Code Quality & Style Rules (`code/`)

### Built-in Framework Candidates (`tools/ase_compliance/builtin_rules/code/`)
- [x] **`CDE-PYT-001`**: Keyword-Only Arguments Policy (Zero Positional Arguments for public APIs)
  - **Type:** Built-in
  - **Hooks:** `check_ast`
  - **Existing test:** `tests/compliance/code/test_keyword_only_calls.py`
  - **Status:** Migrated in TASK-239
- [ ] **`CDE-PYT-002`**: Type Annotation Completeness
  - **Type:** Built-in
  - **Hooks:** `check_ast`
  - **Existing test:** `tests/compliance/code/test_type_annotations.py`
- [ ] **`CDE-PYT-003`**: Google-Style Docstrings Completeness
  - **Type:** Built-in
  - **Hooks:** `check_ast`
  - **Existing test:** `tests/compliance/code/test_docstring_completeness.py`
- [x] **`CDE-PYT-005`**: Pathlib Enforcement (Prohibit `os.path` where Pathlib is required)
  - **Type:** Built-in
  - **Hooks:** `check_ast`
  - **Existing test:** `tests/compliance/code/test_pathlib_usage.py`
  - **Status:** Migrated in TASK-239
- [x] **`CDE-PYT-006`**: Logging Enforcement (No raw `print` calls in production engine code)
  - **Type:** Built-in
  - **Hooks:** `check_ast`
  - **Existing test:** `tests/compliance/code/test_logging_rules.py`
  - **Status:** Migrated in TASK-239
- [x] **`CDE-PYT-008`**: Prohibit Dynamic `hasattr`/`getattr` in Production Code
  - **Type:** Built-in
  - **Hooks:** `check_ast`
  - **Existing test:** `tests/compliance/code/test_prohibit_hasattr.py`
  - **Status:** Migrated in TASK-239
- [x] **`CDE-PYT-010`**: Prohibit Dynamic Runtime Event/Domain Mutation (`object.__setattr__`)
  - **Type:** Built-in
  - **Hooks:** `check_ast`
  - **Existing test:** `tests/compliance/code/test_runtime_mutation.py`
  - **Status:** Migrated in TASK-239
- [x] **`CDE-PYT-015`**: Prohibit Dynamic Import Bypass (`importlib.import_module`)
  - **Type:** Built-in
  - **Hooks:** `check_ast`
  - **Existing test:** `tests/compliance/code/test_static_imports.py`
  - **Status:** Migrated in TASK-239
- [x] **`CDE-PYT-017`**: Semantic AST Refactoring Mandate
  - **Type:** Built-in
  - **Hooks:** `check_ast`
  - **Status:** Migrated in TASK-239

### Project-Specific Code Candidates (`rules/compliance/code/`)
- [x] **`CDE-PYT-004`**: PAC Exception Hierarchy (Must inherit from EngineError)
  - **Type:** Project-Specific (`rules/compliance/code/exception_hierarchy.py`)
  - **Hooks:** `check_ast`
  - **Existing test:** `tests/compliance/code/test_exception_hierarchy_and_naming.py`
  - **Status:** Migrated in TASK-239

---

## 3. Architecture & Dependency Rules (`architecture/`)

### Built-in Framework Candidates (`tools/ase_compliance/builtin_rules/architecture/`)
- [ ] **`ARC-CYC-001`**: Generic Circular Dependency Detection Across Package Trees
  - **Type:** Built-in
  - **Hooks:** `check_project`
  - **Existing test:** `tests/compliance/architecture/test_layers_dependencies.py`

### Project-Specific Architecture Candidates (`rules/compliance/architecture/`)
- [x] **`ARC-LAY-002`**: PAC Framework and Game Layer Isolation
  - **Type:** Project-Specific (`rules/compliance/architecture/game_isolation.py`)
  - **Hooks:** `check_ast`
  - **Existing test:** `tests/compliance/architecture/test_layers_cleanliness.py`
  - **Status:** Migrated in TASK-239
- [x] **`ARC-LAY-011`**: PAC Reactive Encapsulation & EventBus Boundary
  - **Type:** Project-Specific (`rules/compliance/architecture/reactive_encapsulation.py`)
  - **Hooks:** `check_ast`
  - **Existing test:** `tests/compliance/architecture/test_reactive_encapsulation.py`
  - **Status:** Migrated in TASK-239
- [ ] **`ARC-MAP-001`**: Architecture Module Map Synchronization (`docs/product/architecture/module_map.md`)
  - **Type:** Project-Specific (`rules/compliance/architecture/module_map_sync.py`)
  - **Hooks:** `check_project`
  - **Existing test:** `tests/compliance/architecture/test_module_map_sync.py`
- [ ] **`ARC-IDX-001`**: Codebase Symbol Index Synchronization (`docs/product/architecture/code_index.json`)
  - **Type:** Project-Specific (`rules/compliance/architecture/code_index_sync.py`)
  - **Hooks:** `check_project`
  - **Existing test:** `tests/compliance/architecture/test_code_index_sync.py`

---

## 4. Test Suite Structure Rules (`tests/`)

### Built-in Framework Candidates (`tools/ase_compliance/builtin_rules/tests/`)
- [x] **`CDE-TST-001`**: Mandatory Bi-Directional Unit Test Path Mirroring
  - **Type:** Built-in
  - **Hooks:** `check_project`
  - **Status:** Migrated in TASK-239
- [x] **`CDE-TST-014`**: Central Test Path Constants Enforcement
  - **Type:** Built-in
  - **Hooks:** `check_ast`
  - **Existing test:** `tests/compliance/code/test_central_test_paths.py`
  - **Status:** Migrated in TASK-239

---

## 5. Documentation & Task Lifecycle Rules (`docs/`)

### Built-in Framework Candidates (`tools/ase_compliance/builtin_rules/docs/`)
- [x] **`DOC-GEN-001`**: Mandatory English Language Policy
  - **Type:** Built-in
  - **Hooks:** `check_text`
  - **Existing test:** `tests/compliance/document/test_language_policy.py`
  - **Status:** Migrated in TASK-239
- [x] **`DOC-TSK-001`**: Task Document Structure and Section Completeness
  - **Type:** Built-in
  - **Hooks:** `check_text`
  - **Status:** Migrated in TASK-239
- [ ] **`DOC-TSK-003`**: Work Packages and Target Files Specification
  - **Type:** Built-in
  - **Hooks:** `check_text`
  - **Existing test:** `tests/compliance/document/test_task_workflow_rules.py`
- [ ] **`DOC-TSK-004`**: Module Size Pre-Flight Check Table in Task Document
  - **Type:** Built-in
  - **Hooks:** `check_text`
  - **Existing test:** `tests/compliance/document/test_task_workflow_rules.py`
- [ ] **`DOC-GEN-001`**: Strictly Prohibit Conversational German in Code & Documentation
  - **Type:** Built-in
  - **Hooks:** `check_text`
  - **Existing test:** `tests/compliance/document/test_general_guidelines.py`
- [ ] **`DOC-GDL-001`**: Guideline Checklist Item Table Synchronization
  - **Type:** Built-in
  - **Hooks:** `check_text` / `check_project`
  - **Existing test:** `tests/compliance/test_guideline_coverage.py`
