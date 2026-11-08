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
- [ ] **`CDE-PYT-001`**: Keyword-Only Arguments Policy (Zero Positional Arguments for public APIs)
  - **Type:** Built-in
  - **Hooks:** `check_ast`
  - **Existing test:** `tests/compliance/code/test_keyword_only_parameters.py`
- [ ] **`CDE-PYT-002`**: Type Annotation Completeness
  - **Type:** Built-in
  - **Hooks:** `check_ast`
  - **Existing test:** `tests/compliance/code/test_type_annotations.py`
- [ ] **`CDE-PYT-003`**: Google-Style Docstrings Completeness
  - **Type:** Built-in
  - **Hooks:** `check_ast`
  - **Existing test:** `tests/compliance/code/test_docstring_completeness.py`
- [ ] **`CDE-PYT-005`**: Pathlib Enforcement (Prohibit `os.path` where Pathlib is required)
  - **Type:** Built-in
  - **Hooks:** `check_ast`
  - **Existing test:** `tests/compliance/code/test_pathlib_usage.py`
- [ ] **`CDE-PYT-006`**: Logging Enforcement (No raw `print` calls in production engine code)
  - **Type:** Built-in
  - **Hooks:** `check_ast`
  - **Existing test:** `tests/compliance/code/test_logging_rules.py`
- [ ] **`CDE-PYT-008`**: Prohibit Dynamic `hasattr`/`getattr` in Production Code
  - **Type:** Built-in
  - **Hooks:** `check_ast`
  - **Existing test:** `tests/compliance/code/test_prohibit_hasattr.py`
- [ ] **`CDE-PYT-010`**: Prohibit Dynamic Runtime Event/Domain Mutation (`object.__setattr__`)
  - **Type:** Built-in
  - **Hooks:** `check_ast`
  - **Existing test:** `tests/compliance/code/test_runtime_mutation.py`
- [ ] **`CDE-PYT-015`**: Prohibit Dynamic Import Bypass (`importlib.import_module`)
  - **Type:** Built-in
  - **Hooks:** `check_ast`
  - **Existing test:** `tests/compliance/code/test_static_imports.py`

### Project-Specific Code Candidates (`rules/compliance/code/`)
- [ ] **`CDE-PYT-004`**: PAC Exception Hierarchy (Must inherit from EngineError)
  - **Type:** Project-Specific (`rules/compliance/code/pac_exceptions.py`)
  - **Hooks:** `check_ast`
  - **Existing test:** `tests/compliance/code/test_exception_hierarchy.py`

---

## 3. Architecture & Dependency Rules (`architecture/`)

### Built-in Framework Candidates (`tools/ase_compliance/builtin_rules/architecture/`)
- [ ] **`ARC-CYC-001`**: Generic Circular Dependency Detection Across Package Trees
  - **Type:** Built-in
  - **Hooks:** `check_project`
  - **Existing test:** `tests/compliance/architecture/test_layers_dependencies.py`

### Project-Specific Architecture Candidates (`rules/compliance/architecture/`)
- [ ] **`ARC-LAY-002`**: PAC Submodule Encapsulation (Private symbols `_` not imported across packages)
  - **Type:** Project-Specific (`rules/compliance/architecture/submodule_encapsulation.py`)
  - **Hooks:** `check_ast`
  - **Existing test:** `tests/compliance/architecture/test_submodule_encapsulation.py`
- [ ] **`ARC-LAY-003`**: PAC Reactive Encapsulation & EventBus Boundary
  - **Type:** Project-Specific (`rules/compliance/architecture/reactive_encapsulation.py`)
  - **Hooks:** `check_ast`
  - **Existing test:** `tests/compliance/architecture/test_reactive_encapsulation.py`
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
- [ ] **`CDE-TST-001`**: Mandatory Bi-Directional Unit Test Path Mirroring
  - **Type:** Built-in
  - **Hooks:** `check_project`
  - **Existing test:** `tests/compliance/code/test_test_structure_rules.py`
- [ ] **`CDE-TST-003`**: Test Directory Whitelist Enforcement
  - **Type:** Built-in
  - **Hooks:** `check_project`
  - **Existing test:** `tests/compliance/code/test_test_structure_rules.py`
- [ ] **`CDE-TST-005`**: Test Traceability Markers (`@pytest.mark.trace(...)`)
  - **Type:** Built-in
  - **Hooks:** `check_ast`
  - **Existing test:** `tests/compliance/code/test_test_traceability.py`

---

## 5. Documentation & Task Lifecycle Rules (`docs/`)

### Built-in Framework Candidates (`tools/ase_compliance/builtin_rules/docs/`)
- [ ] **`DOC-TSK-001`**: Task File Frontmatter & Mandatory Metadata Format
  - **Type:** Built-in
  - **Hooks:** `check_text`
  - **Existing test:** `tests/compliance/document/test_task_workflow_rules.py`
- [ ] **`DOC-TSK-002`**: Task File Structure (Section I, II, III, IV, V presence)
  - **Type:** Built-in
  - **Hooks:** `check_text`
  - **Existing test:** `tests/compliance/document/test_task_workflow_rules.py`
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
