---
name: create-usecase
description: Create or update a context-scoped End-to-End Use Case document under docs/product/usecases/<context>/ (e.g., dsn/, fw/, game/) following usecase_template.md with Action-State DSL scenarios, and register its hash-verified Spec Feature/Constraint mappings in e2e_coverage.yaml. Trigger when the user mentions "create usecase", "neuer usecase", "add e2e use case", or "document e2e scenario".
---

# Create Use Case Skill

This skill standardizes authoring of End-to-End Use Case documents under `docs/product/usecases/<context>/` and maintains the hash-verified Single Source of Truth (SSOT) coverage manifest `e2e_coverage.yaml`.

---

## 1. Directory & Naming Conventions
- Mirror `docs/product/specs/` context folders:
  - `docs/product/usecases/dsn/` — Scene Designer (`UC-DSN-XXX-<slug>.md`)
  - `docs/product/usecases/fw/` — Framework Engine (`UC-FW-XXX-<slug>.md`)
  - `docs/product/usecases/game/` — Demo Game (`UC-GAME-XXX-<slug>.md`)
- Template: `docs/product/usecases/usecase_template.md`
- Coverage SSOT Manifest: `docs/product/usecases/<context>/e2e_coverage.yaml`
- Line endings: Strictly **LF**.

---

## 2. Authoring Workflow

### Step 1: Determine Next Sequential ID
Inspect `docs/product/usecases/<context>/` to pick the next sequential 3-digit ID (e.g., `UC-DSN-008`).

### Step 2: Author Use Case Document from `usecase_template.md`
1. Populate YAML frontmatter (`id`, `title`, `type: usecase`, `status: draft | approved`, `description`, `subsystem`, `category`, `actor`, `tags`, `traceability.test_file`, `traceability.test_marker`).
   - Keep frontmatter lean: **do not** list Spec Feature/Constraint IDs in the Use Case frontmatter.
   - Use `status: draft` if the automated E2E test does not exist yet; switch to `status: approved` once the matching `@pytest.mark.usecase("UC-...")` test is implemented.
2. Fill Section 1 (`Context & Preconditions`), Section 2 (`Declarative Workflow Steps (Action-State DSL)`), and Section 3 (`Boundary & Error Scenarios`).
   - For multi-flow use cases, split Section 2 into `### Scenario A: ...`, `### Scenario B: ...` subsections, each with its own compact Action-State DSL table.
   - Keep DSL Action names intent-level (mapped to `DesignerAppDriver` during test implementation via `implement-e2e-test`).

### Step 3: Register Hash-Verified Coverage in `e2e_coverage.yaml`
Update `docs/product/usecases/<context>/e2e_coverage.yaml` with the covered Spec Feature (`F-*`) and Constraint (`F-*-C-*`) IDs and their exact 5-char SHA hashes from `docs/product/specs/<context>/`:

```yaml
covered:
  F-DSN-CANVAS-001-C-001:
    hash: "a1b2c"
    by: [UC-DSN-001]
implicit:
  F-DSN-SHELL-001-C-001:
    hash: "d3e4f"
    by: UC-DSN-001
    reason: "Bootstrapped by every E2E scenario."
skipped:
  F-DSN-PROJECT-IO-003-C-002:
    hash: "98abc"
    reason: "Pure YAML serialization invariant; verified by unit tests."
```

- **Rules:**
  - Every entry in `covered`, `implicit`, and `skipped` **must** carry the current 5-char `hash`.
  - A Spec ID may appear in **at most one** bucket (`covered`, `implicit`, or `skipped`).
  - For Features with constraints, list individual Constraint IDs (`F-*-C-*`); listing only the parent Feature ID does not auto-cover its child constraints.

### Step 4: Verify Compliance & Coverage Report
Run the E2E coverage check and preflight validation:
```powershell
poetry run python -m tools.ase_compliance e2e-coverage --context dsn
poetry run python run_qa.py --preflight
```
