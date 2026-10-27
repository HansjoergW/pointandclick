---
id: GDL-DESIGNER-ARCHITECTURE
title: Guidelines for Standalone Scene Designer Architecture
type: guideline
status: approved
description: Guidelines and architectural invariants for the Standalone Scene Designer (pacdesigner).
tags: [guidelines, engineering, designer, pacdesigner, pyside6]
enforcement: [test, agent]
prefix: DES-ARC
---

# Standalone Scene Designer Architecture Guidelines

## DES-ARC-001 Layer & Package Isolation
**Description:** The `pacdesigner` package must remain strictly isolated from `pacframework`. `pacframework` and `demo_game` must NEVER import any symbol from `pacdesigner`. `pacdesigner` may import from `pacframework` (schema models, data structures) but never vice versa.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DES-ARC-001-C-01 | No file in `src/pacframework/` or `demo_game/` imports `pacdesigner`. | Test | `tests/compliance/architecture/test_designer_layer_isolation.py::test_pacframework_never_imports_pacdesigner` |
| DES-ARC-001-C-02 | Verify layer isolation via architecture compliance tests. | Test | `tests/compliance/architecture/test_designer_layer_isolation.py::test_pacframework_never_imports_pacdesigner` |
| DES-ARC-001-C-03 | Verify new canvaspane package never imports legacy pacdesigner.canvas. | Test | `tests/compliance/architecture/test_designer_layer_isolation.py::test_canvaspane_never_imports_legacy_canvas` |

---

## DES-ARC-002 Decoupled State / DocumentContext Pattern
**Description:** Qt widgets and GraphicsItems must not mutate scene data directly. They must dispatch intentions/signals to `DocumentContext`, which performs mutations and broadcasts change signals to subscribers.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DES-ARC-002-C-01 | UI panels and canvaspane tools interact with `DocumentContext` instead of raw scene data structures. | Test | `tests/compliance/architecture/test_designer_architecture_compliance.py::TestDesignerArchitectureCompliance::test_designer_ui_never_mutates_scene_models_directly` |

---

## DES-ARC-003 Flow Coordinates Persistence
**Description:** All 2D coordinate pairs persisted to scene YAML by `pacdesigner` must strictly follow the flow sequence format `[<x>, <y>]` (or `- [<x>, <y>]`).

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DES-ARC-003-C-01 | Serialized scene YAML files validate against engine scene schema. | Test | `tests/compliance/architecture/test_designer_architecture_compliance.py::TestDesignerArchitectureCompliance::test_workspace_scene_yaml_files_validate_against_schema` |
| DES-ARC-003-C-02 | Coordinate lists in YAML use compact flow sequence style. | Test | `tests/compliance/document/test_yaml_coordinate_format.py::test_yaml_coordinate_flow_format` |

---

## DES-ARC-004 Framework Layout Calculation Reuse (Single Source of Truth)
**Description:** Visual positioning and bounding box math across all four placement categories (sprites with elevation/pivot, drop shadows, static images with drawboxes, and full-bleed layers) must NEVER be independently re-implemented or estimated in `pacdesigner`. Editor canvas elements must consume the canonical layout functions from `pacframework.rendering.layout` and project the resulting game-space bounding box into canvas coordinates via `project_bottom_left_to_top_left`.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DES-ARC-004-C-01 | Ensure no ad-hoc sprite, drawbox, shadow, or projection arithmetic exists in `pacdesigner`. | Test | `tests/compliance/architecture/test_designer_architecture_compliance.py::TestDesignerArchitectureCompliance::test_canvaspane_delegates_layout_math_to_pacframework` |
| DES-ARC-004-C-02 | Ensure all entity sprite, drawbox, and shadow placement delegates to `pacframework.rendering.layout`. | Test | `tests/compliance/architecture/test_designer_architecture_compliance.py::TestDesignerArchitectureCompliance::test_canvaspane_delegates_layout_math_to_pacframework` |
