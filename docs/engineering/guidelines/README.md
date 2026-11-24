---
id: GDL-README
title: Engineering Guidelines and Compliance Rules
type: guideline
status: active
description: Overview of the automated ASE compliance guidelines and Single Source of Truth architecture.
tags: [guidelines, compliance, architecture, overview]
---

# Engineering Guidelines & Compliance Rules

Welcome to the engineering guidelines and architectural standards of the **Point & Click Adventure Engine**.

---

## 1. Single Source of Truth (SSoT) Architecture

In accordance with modern **Agentic Software Engineering (ASE)** standards, engineering guidelines and rules are no longer manually maintained in static prose documents.

Instead, **`ase-compliance`** serves as the executable single source of truth:
- Every guideline rule is implemented as a deterministic Python rule (`Rule` subclass).
- Rule metadata (ID, title, description, category, severity, rationale, checklist items, and good/bad code examples) is defined directly in code.
- Guidelines documentation in this directory is **automatically generated** from the registered rule definitions.

---

## 2. Rule Organization & Taxonomy

Rules are strictly partitioned between project-agnostic framework standards and project-specific custom domain rules:

### A. Built-in Framework Standards (`tools/ase_compliance/builtin_rules/`)
General ASE coding guardrails, docstring requirements, module size policies, and task document structures that ship with the framework:
- **`code/`**: Python language conventions (zero positional args `CDE-PYT-001`, logging enforcement `CDE-PYT-006`, prohibition of `hasattr`/`getattr` `CDE-PYT-008`, static imports `CDE-PYT-015`, module size ceiling `CDE-PYT-018`).
- **`tests/`**: Test suite standards (bi-directional unit test mirroring `CDE-TST-001`, central test paths `CDE-TST-014`, test module sizing `CDE-TST-011`).
- **`docs/`**: Documentation and workflow integrity (task document completeness `DOC-TSK-001`, English language policy `DOC-GEN-003`, guideline freshness `DOC-GDL-001`).

### B. Project-Specific Custom Rules (`rules/compliance/`)
Custom architectural boundaries and domain validations specific to the Point & Click engine:
- **`architecture/`**: Strict layer dependency flows (`ARC-LAY-005`), game layer isolation (`ARC-LAY-002`), reactive coordinator encapsulation (`ARC-LAY-011`).
- **`designer/`**: PySide6 Scene Designer package isolation (`DES-ARC-001`), scene YAML coordinate integrity (`DES-ARC-003`).
- **`code/`**: PAC exception hierarchy (`CDE-PYT-002`), geometric parameter encapsulation (`CDE-PYT-007`).

---

## 3. Generated Guidelines Catalogs

Consult the automatically exported markdown documents by category:
- **[Code Quality & Style Guidelines](./code.md)** (`code.md`)
- **[Architecture & Layer Boundaries](./architecture.md)** (`architecture.md`)
- **[Testing & Test Suite Architecture](./tests.md)** (`tests.md`)
- **[Designer & GUI Architecture](./designer.md)** (`designer.md`)
- **[Documentation & Task Workflows](./docs.md)** (`docs.md`)

---

## 4. How to Generate Guidelines Documentation

To synchronize or regenerate the markdown catalogs after adding or updating rules, run:

```powershell
poetry run python -m tools.ase_compliance docs --output-dir docs/engineering/guidelines --split-categories
```

---

## 5. Authoring a New Compliance Rule

To add a new rule:

1. **Choose Scope:**
   - Put general Python / testing / task rules into `tools/ase_compliance/builtin_rules/<category>/`.
   - Put Point & Click specific architecture or domain rules into `rules/compliance/<category>/`.
2. **Implement `Rule` Subclass:**
   Inherit from `TextFileRule`, `ASTFileRule`, or `ProjectRule`.
3. **Add Unit Tests:**
   - Built-in rules: under `tests/tools/ase_compliance/`.
   - Project-specific rules: under `tests/tools/compliance_rules/`.
4. **Regenerate Documentation:** Run the `docs` command to update the markdown catalogs.
