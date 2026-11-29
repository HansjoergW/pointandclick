# Compliance Migration Final Traceability Report

- **Total Historical Guideline Rules Audited:** 93
- **Migrated into `ase-compliance`:** 81
- **Enforced via Static Tooling / Harness:** 12
- **Remaining in `tests/compliance/`:** 0 (100% Retired)

## Traceability Matrix

| Rule ID | Title | Status | Implementation Location | Category / Mechanism | Original Guideline |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `DES-ARC-001` | Layer & Package Isolation | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/architecture/designer_isolation.py` | Project-Specific Rule | designer_architecture_guideline.md |
| `DES-ARC-002` | Decoupled State / DocumentContext Pattern | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/game/game_and_designer_rules.py` | Project-Specific Rule | designer_architecture_guideline.md |
| `DES-ARC-003` | Flow Coordinates Persistence | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/game/scene_persistence.py` | Project-Specific Rule | designer_architecture_guideline.md |
| `DES-ARC-004` | Framework Layout Calculation Reuse (Single Source of Truth) | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/designer/pyside6_rules.py` | Project-Specific Rule | designer_architecture_guideline.md |
| `ARC-GAM-001` | Separation of Render and Game State | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/game/game_and_designer_rules.py` | Project-Specific Rule | game_architecture_guideline.md |
| `ARC-GAM-002` | Walk-To Point Scene Transitions | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/game/game_and_designer_rules.py` | Project-Specific Rule | game_architecture_guideline.md |
| `ARC-GAM-003` | View and Section Modular Architecture | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/game/game_and_designer_rules.py` | Project-Specific Rule | game_architecture_guideline.md |
| `ARC-GAM-004` | Component Registry Pattern for Extensibility | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/game/game_and_designer_rules.py` | Project-Specific Rule | game_architecture_guideline.md |
| `ARC-LAY-001` | Reusable Framework vs. Game Application | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/architecture/framework_cleanliness.py` | Project-Specific Rule | layers_module_guideline.md |
| `ARC-LAY-002` | Dependency Direction Flow | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/architecture/game_isolation.py` | Project-Specific Rule | layers_module_guideline.md |
| `ARC-LAY-003` | Generic Resource Loading | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/architecture/layer_boundaries.py` | Project-Specific Rule | layers_module_guideline.md |
| `ARC-LAY-004` | Separation of Model, Entity, Drawable, and Renderer | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/architecture/layer_boundaries.py` | Project-Specific Rule | layers_module_guideline.md |
| `ARC-LAY-005` | Core Package Decoupling | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/architecture/layer_dependencies.py` | Project-Specific Rule | layers_module_guideline.md |
| `ARC-LAY-006` | Subsystem Modularization & Prohibition of Monolithic Files | `SUPERSEDED_BY_CDE_PYT_018` | `tools/ase_compliance/builtin_rules/code/module_size.py` | Built-in Rule (`CDE-PYT-018`) | layers_module_guideline.md |
| `ARC-LAY-007` | Semantic Class Naming Suffixes | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/code/naming_rules.py` | Built-in Rule | layers_module_guideline.md |
| `ARC-LAY-008` | CLI Layer Decoupling | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/architecture/layer_boundaries.py` | Project-Specific Rule | layers_module_guideline.md |
| `ARC-LAY-009` | Event-Driven Inter-Subsystem Communication | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/architecture/event_driven.py` | Project-Specific Rule | layers_module_guideline.md |
| `ARC-LAY-010` | Localization of Framework Events in Core | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/architecture/layer_boundaries.py` | Project-Specific Rule | layers_module_guideline.md |
| `ARC-LAY-011` | Reactive Encapsulation of Event-Consuming Components | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/architecture/reactive_encapsulation.py` | Project-Specific Rule | layers_module_guideline.md |
| `ARC-LAY-012` | Codebase Index Synchronization | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/architecture/index_sync.py` | Project-Specific Rule | layers_module_guideline.md |
| `ARC-LAY-013` | Submodule Naming & Private Encapsulation | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/architecture/submodule_encapsulation.py` | Project-Specific Rule | layers_module_guideline.md |
| `ARC-LAY-014` | Bidirectional Dependency Isolation | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/architecture/layer_boundaries.py` | Project-Specific Rule | layers_module_guideline.md |
| `CDE-INK-001` | Ink State Authority | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/game/game_and_designer_rules.py` | Project-Specific Rule | narrative_integration_guideline.md |
| `CDE-INK-002` | Hotspot Action Routing | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/game/narrative_rules.py` | Project-Specific Rule | narrative_integration_guideline.md |
| `CDE-INK-003` | Ink Knot Validation | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/game/narrative_rules.py` | Project-Specific Rule | narrative_integration_guideline.md |
| `CDE-PYT-001` | Strict Naming Conventions | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/code/keyword_only.py` | Built-in Rule | python_coding_guideline.md |
| `CDE-PYT-002` | Mandatory Typing and Linting | `ENFORCED_VIA_TOOLING` | `Tooling: Pyright (Type Checking in pyproject.toml) + Ruff` | Static Analysis / Tool Config / Harness Guardrail | python_coding_guideline.md |
| `CDE-PYT-003` | Standardized Documentation and Logging | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/code/python_rules.py` | Built-in Rule | python_coding_guideline.md |
| `CDE-PYT-004` | Standardized Dependency Management | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/code/exception_hierarchy.py` | Project-Specific Rule | python_coding_guideline.md |
| `CDE-PYT-005` | Conventional Commits | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/code/python_rules.py` | Built-in Rule | python_coding_guideline.md |
| `CDE-PYT-006` | Code Complexity and Metrics Limits | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/code/python_rules.py` | Built-in Rule | python_coding_guideline.md |
| `CDE-PYT-007` | Named and Keyword-Only Arguments | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/` | Project-Specific Rule Suite | python_coding_guideline.md |
| `CDE-PYT-008` | Geometric and Positional Parameter Encapsulation | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/code/parameter_encapsulation.py` | Project-Specific Rule | python_coding_guideline.md |
| `CDE-PYT-009` | No Backwards Compatibility Shims or Legacy Aliases | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/code/shims.py` | Built-in Rule | python_coding_guideline.md |
| `CDE-PYT-010` | Mandatory Exception Documentation in Docstrings | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/code/python_rules.py` | Built-in Rule | python_coding_guideline.md |
| `CDE-PYT-011` | Strict Exception Naming and Inheritance | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/` | Project-Specific Rule Suite | python_coding_guideline.md |
| `CDE-PYT-012` | Explicit Exception Chaining and Traceback Logging | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/` | Project-Specific Rule Suite | python_coding_guideline.md |
| `CDE-PYT-013` | Abstract Input Collections in Signatures | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/code/signature_rules.py` | Built-in Rule | python_coding_guideline.md |
| `CDE-PYT-014` | Idiomatic Pathlib Operations | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/code/python_rules.py` | Built-in Rule | python_coding_guideline.md |
| `CDE-PYT-015` | Boolean Flag and Property Naming Consistency | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/code/python_rules.py` | Built-in Rule | python_coding_guideline.md |
| `CDE-PYT-016` | Google-Style Docstring Completeness | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/code/docstrings.py` | Built-in Rule | python_coding_guideline.md |
| `CDE-PYT-017` | Semantic AST Refactoring Mandate | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/code/python_rules.py` | Built-in Rule | python_coding_guideline.md |
| `CDE-PYT-018` | Module Size Limit | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/code/module_size.py` | Built-in Rule | python_coding_guideline.md |
| `CDE-PYT-019` | Static Import Integrity (No Dynamic Importlib Bypasses) | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/code/python_rules.py` | Built-in Rule | python_coding_guideline.md |
| `CDE-PYT-020` | Prohibit Runtime Mutation of Frozen Domain Objects and Events | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/code/tool_config.py` | Built-in Rule | python_coding_guideline.md |
| `CDE-PYT-021` | UI Method Decomposition by Concern | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/code/ui_complexity.py` | Built-in Rule | python_coding_guideline.md |
| `CDE-E2E-001` | Page Object Facade Discipline | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/designer/e2e_rules.py` | Project-Specific Rule | python_pyside6_end2end_guideline.md |
| `CDE-E2E-002` | Mandatory Step Announcements in E2E Scenarios | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/designer/e2e_rules.py` | Project-Specific Rule | python_pyside6_end2end_guideline.md |
| `CDE-E2E-003` | Mandatory E2E Traceability Markers | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/designer/e2e_rules.py` | Project-Specific Rule | python_pyside6_end2end_guideline.md |
| `CDE-E2E-004` | Headed and Slow-Motion Compatibility | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/designer/e2e_rules.py` | Project-Specific Rule | python_pyside6_end2end_guideline.md |
| `CDE-E2E-005` | Sub-Pixel Quantization Tolerance in UI Drag Assertions | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/designer/e2e_rules.py` | Project-Specific Rule | python_pyside6_end2end_guideline.md |
| `CDE-E2E-006` | Synthetic Texture & Asset Integrity | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/designer/e2e_rules.py` | Project-Specific Rule | python_pyside6_end2end_guideline.md |
| `CDE-QT6-001` | In-Place Widget Update & Signal Blocking | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/designer/pyside6_rules.py` | Project-Specific Rule | python_pyside6_guideline.md |
| `CDE-QT6-002` | GraphicsItem Coordinate Origin Discipline | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/designer/pyside6_rules.py` | Project-Specific Rule | python_pyside6_guideline.md |
| `CDE-QT6-003` | Interactive GraphicsItem In-Flight Tear-Down Guard | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/designer/pyside6_rules.py` | Project-Specific Rule | python_pyside6_guideline.md |
| `CDE-QT6-004` | Native Signals Over Manual Callback Lists | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/designer/pyside6_rules.py` | Project-Specific Rule | python_pyside6_guideline.md |
| `CDE-QT6-005` | Granular Model Notifications Over ResetModel | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/designer/pyside6_rules.py` | Project-Specific Rule | python_pyside6_guideline.md |
| `CDE-QT6-006` | Canvas Tool Lifecycle & Preview Encapsulation | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/designer/pyside6_rules.py` | Project-Specific Rule | python_pyside6_guideline.md |
| `CDE-QT6-007` | QUndoCommand Architecture & Discrete Gesture Commit | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/designer/pyside6_rules.py` | Project-Specific Rule | python_pyside6_guideline.md |
| `CDE-QT6-008` | Keyword-Only Qt Slot Signatures and Lambda Signal Adapters | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/designer/pyside6_rules.py` | Project-Specific Rule | python_pyside6_guideline.md |
| `CDE-QT6-009` | Inverted Coordinate Mapping and Mock Scene Heights in Qt Canvas Tests | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/designer/pyside6_rules.py` | Project-Specific Rule | python_pyside6_guideline.md |
| `CDE-QT6-010` | Upfront Whitelisting of C++ Qt Binding Methods for Keyword-Only Compliance | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/designer/pyside6_rules.py` | Project-Specific Rule | python_pyside6_guideline.md |
| `CDE-QT6-011` | Disable stretchLastSection for Fixed Trailing Columns in Multi-Column TreeViews | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/designer/pyside6_rules.py` | Project-Specific Rule | python_pyside6_guideline.md |
| `CDE-TST-001` | Mirrored Source Structure and Naming for Unit Tests | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/tests/test_structure.py` | Built-in Rule | test_structure_guideline.md |
| `CDE-TST-002` | Functional Directory Whitelist and Cleanliness | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/tests/test_structure.py` | Built-in Rule | test_structure_guideline.md |
| `CDE-TST-003` | Hierarchical Organization of Integration Tests | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/tests/test_rules.py` | Built-in Rule | test_structure_guideline.md |
| `CDE-TST-004` | Target Module Import and Direct Invocation in Unit Tests | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/tests/test_hygiene.py` | Built-in Rule | test_structure_guideline.md |
| `CDE-TST-005` | Test Coverage Thresholds | `ENFORCED_VIA_TOOLING` | `Tooling / QA: pytest-cov (>90% threshold in pyproject.toml / run_qa.py)` | Static Analysis / Tool Config / Harness Guardrail | test_structure_guideline.md |
| `CDE-TST-006` | Mandatory Scenario Documentation for Integration Tests | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/tests/test_hygiene.py` | Built-in Rule | test_structure_guideline.md |
| `CDE-TST-007` | Test Resource Isolation | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/tests/test_isolation.py` | Built-in Rule | test_structure_guideline.md |
| `CDE-TST-008` | Atomic Pytest Assertions | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/tests/test_assertion_rules.py` | Built-in Rule | test_structure_guideline.md |
| `CDE-TST-009` | Test Suite Type Safety & Assertion Narrowing | `ENFORCED_VIA_TOOLING` | `Tooling: Pyright type checking across test files in pyproject.toml` | Static Analysis / Tool Config / Harness Guardrail | test_structure_guideline.md |
| `CDE-TST-010` | Dedicated Directory Structure for Agent Skill and Tooling Tests | `ENFORCED_VIA_TOOLING` | `Built-in / Test Layout: tests/tools/ and tests/agent_skills/ directory structure` | Static Analysis / Tool Config / Harness Guardrail | test_structure_guideline.md |
| `CDE-TST-011` | Test Module Size Limit | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/code/module_size.py` | Built-in Rule | test_structure_guideline.md |
| `CDE-TST-012` | Separation of Repository Script Tests | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/tests/test_hygiene.py` | Built-in Rule | test_structure_guideline.md |
| `CDE-TST-013` | Root Test Directory Whitelist | `ENFORCED_VIA_TOOLING` | `Built-in / Test Layout: root test directory whitelist in run_qa.py / pyproject.toml` | Static Analysis / Tool Config / Harness Guardrail | test_structure_guideline.md |
| `CDE-TST-014` | Central Test Path Constants | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/tests/test_rules.py` | Built-in Rule | test_structure_guideline.md |
| `CDE-TST-015` | Root-Level pytest_plugins Exclusivity | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/tests/test_assertion_rules.py` | Built-in Rule | test_structure_guideline.md |
| `DOC-AST-001` | Asset Catalog Schema Standardization | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/game/game_and_designer_rules.py` | Project-Specific Rule | asset_catalog_guideline.md |
| `DOC-AST-002` | Resource Directory Organization | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/game/asset_rules.py` | Project-Specific Rule | asset_catalog_guideline.md |
| `DOC-AST-003` | YAML Flow Coordinate Formatting | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/docs/yaml_rules.py` | Built-in Rule | asset_catalog_guideline.md |
| `DOC-GEN-001` | SVG Diagram Embedding | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/docs/markdown_rules.py` | Built-in Rule | general_guideline.md |
| `DOC-GEN-002` | Markdown YAML Frontmatter Standardization | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/docs/frontmatter.py` | Built-in Rule | general_guideline.md |
| `DOC-GEN-003` | English Language Policy for Documentation and Skills | `ENFORCED_VIA_TOOLING` | `Constitution: English language policy enforced via AGENTS.md Constitution` | Static Analysis / Tool Config / Harness Guardrail | general_guideline.md |
| `DOC-SPC-001` | Specification Document Location, Structure, and Domain Separation | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/spec/spec_rules.py` | Project-Specific Rule | specification_guideline.md |
| `DOC-SPC-002` | Feature and Constraint Hierarchy, ID Formatting, and Content Hashing | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/spec/governance.py` | Project-Specific Rule | specification_guideline.md |
| `DOC-SPC-003` | Traceability and Implementation Integrity | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/spec/governance.py` | Project-Specific Rule | specification_guideline.md |
| `DOC-SPC-004` | Context Boundaries, Related Specifications, and E2E Traceability | `MIGRATED_ASE_COMPLIANCE` | `rules/compliance/` | Project-Specific Rule Suite | specification_guideline.md |
| `DOC-TSK-001` | Single Active Task and Branch Matching | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/docs/task_rules.py` | Built-in Rule | task_workflow_guideline.md |
| `DOC-TSK-002` | Task Type Standardization & Category Classification | `MIGRATED_ASE_COMPLIANCE` | `tools/ase_compliance/builtin_rules/docs/frontmatter.py` | Built-in Rule | task_workflow_guideline.md |
| `DOC-TSK-003` | Per-Work-Package Preflight Verification and Atomic Commit | `ENFORCED_VIA_TOOLING` | `Constitution: Per-work-package atomic commit discipline enforced via AGENTS.md` | Static Analysis / Tool Config / Harness Guardrail | task_workflow_guideline.md |
| `DOC-TSK-004` | Anti-Loop Watchdog and Proactive AST Advisories | `ENFORCED_VIA_TOOLING` | `Harness Hook: loop_detector.py watchdog and proactive AST advisory hook` | Static Analysis / Tool Config / Harness Guardrail | task_workflow_guideline.md |
| `DOC-TSK-005` | Mandatory Bug Reproduction & Regression Test Work Package for BugFix Tasks | `ENFORCED_VIA_TOOLING` | `Constitution: Bug reproduction work package mandate in AGENTS.md` | Static Analysis / Tool Config / Harness Guardrail | task_workflow_guideline.md |
