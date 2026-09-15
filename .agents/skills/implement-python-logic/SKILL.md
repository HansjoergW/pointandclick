---
name: implement-python-logic
description: Use this skill to implement or modify Python source code under src/ following coding, exception handling, and layer isolation guidelines. It enforces clean architecture schicht boundaries and dynamic guideline checking.
---

# Implement Python Logic Skill

This skill guides the implementation of clean, maintainable, and architecturally isolated Python source code inside `src/`.

## 1. Directory Structure
Source code is organized in concentric layers under `src/payment/`:
- `a_business/`: Domain Entities and pure business rules. No imports from other layers.
- `c_service/`: Service layer use cases (e.g. `PaymentService`).
- `b_adapter/`: Infrastructure adapters (SQLAlchemy database repository, API clients, ports).
- `d_interface/`: User presentation (Click CLI).

## 2. Execution Workflow

### Step 1: Dynamic Guideline Inspection
Before writing any code, you must locate and read the guidelines in `doc/engineering/guidelines/` related to the layers you are modifying:
- Read `doc/engineering/guidelines/architecture/layer_architecture_guideline.md` (ARC-LAY).
- If modifying the CLI, read `doc/engineering/guidelines/architecture/cli_click_guideline.md` (ARC-CLI) and `doc/engineering/guidelines/code/click_coding_guideline.md` (CDE-CLI).
- Read general guidelines like `doc/engineering/guidelines/code/python_coding_guideline.md` (CDE-PYT).

You **must** comply with all active rules defined in these guidelines.

### Step 2: Layer Boundary Verification
Ensure your imports do not violate layer isolation:
- Outer layers (e.g. CLI) must not directly import concrete adapter classes (e.g., repositories or SQLAlchemy models).
- Resolve dependencies at the Composition Root: [payment.main](file:///c:/ieu/projects/ASE_Framework/example/src/payment/main.py).

### Step 3: Domain Exception Translation
- Ensure business failures raise custom domain exceptions defined in `a_business/exceptions.py` (e.g. `PaymentValidationError`).
- Catch and handle these domain exceptions at the presentation boundary (`d_interface/a_cli/commands.py`), converting them to human-readable console error output.

### Step 4: Strict Typings & Canonical Object Contracts
- Add type annotations (hints) to all function inputs, outputs, and class variables.
- Never use `hasattr()` or `getattr()` on domain objects, views, or context protocols under `src/`.
- Ensure objects and test fixtures satisfy canonical type contracts; model optional domain fields as `T | None = None` and check with `if obj.field is not None:`.
- Run static type checking via Pyright (`poetry run python run_qa.py`) to verify type compliance.

### Step 5: Synchronize Architecture Diagrams
- After making any architectural or package structure changes (such as adding imports, modules, or modifying dependencies), you **must** run the diagram generation script:
  ```bash
  poetry run python scripts/generate_architecture_diagrams.py
  ```
  This updates the actual component diagram in [architecture_blueprint.md](file:///c:/ieu/projects/ASE_Framework/example/doc/product/architecture/architecture_blueprint.md).
- If the control flow or process interaction between components changes, you must also manually review and update the relevant Mermaid sequence diagrams in [architecture_blueprint.md](file:///c:/ieu/projects/ASE_Framework/example/doc/product/architecture/architecture_blueprint.md).

