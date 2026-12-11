# Developer Guide: Project Architecture & Testing Strategy for Compliance Rules

## 1. Directory Layout & Separation Rationale

This document records the architectural decisions regarding where compliance code, project-specific custom rules, and their corresponding tests are located in this repository.

### Directory Mapping
```
pointAndClick/
├── tools/ase_compliance/             # Framework Engine (Project-agnostic, extractable)
│   ├── core/                         # Rule protocols, contexts, engine, registry, reporter
│   ├── builtin_rules/                # General built-in ASE rules (NO `P-` prefix; e.g. CDE-PYT-018, DOC-TSK-001)
│   ├── cli.py                        # CLI entrypoint (poetry run python -m tools.ase_compliance)
│   └── docs/                         # Architecture, developer guide, user guide, target rules
│
├── rules/compliance/                 # Project-Specific Custom Rules (MANDATORY `P-` prefix)
│   ├── architecture/                 # Designer isolation (P-DES-ARC-001), layer dependencies (P-ARC-LAY-005)
│   ├── game/                         # Scene schema & asset persistence (P-DES-ARC-003)
│   └── code/                         # Engine exception hierarchy (P-CDE-PYT-002), geometry params (P-CDE-PYT-007)
│
├── tests/
│   ├── tools/ase_compliance/         # Unit & functional tests for the Framework Engine & built-in rules
│   └── tools/compliance_rules/       # Unit tests for project-specific custom rules (`P-*`)
```

### Rule ID Namespace Contract (`InvalidRuleIdNamespaceError`)
To prevent ID collisions when `tools/ase_compliance/` is upgraded or extracted into other repositories, `RuleRegistry.register_rule_class()` mechanically enforces a strict namespace boundary via `PROJECT_RULE_PREFIX = "P-"`:
- **Built-in Rules (`is_builtin=True`, under `tools/ase_compliance/builtin_rules/`):** `RuleMetadata.id` and every `CheckItem.id` **must NOT** start with `P-`.
- **Project-Specific Rules (`is_builtin=False`, under `rules/compliance/`):** `RuleMetadata.id`, every `CheckItem.id`, and all emitted `Violation.rule_id` values **MUST** start with `P-` (e.g. `P-DES-ARC-001`, `P-DES-ARC-001-C-01`).
- Violations raise `InvalidRuleIdNamespaceError` during discovery/registration. Generated category guidelines under `docs/engineering/guidelines/*.md` automatically partition rules into `## Built-in Framework Rules` and `## Project-Specific Rules` subsections.

---

## 2. Why Custom Rules Live in `rules/compliance/` (Not `src/`)

1. **Clean Packaging & Wheel Distribution**:
   - `src/` is explicitly declared in `pyproject.toml` as containing the production runtime packages:
     ```toml
     [tool.poetry]
     packages = [
         { include = "pacframework", from = "src" },
         { include = "pacdesigner", from = "src" },
     ]
     ```
   - Compliance rules are developer and build-time tooling. Placing them under `src/` would bundle static analysis linters into production game releases and engine wheels.

2. **Decoupled Architecture & Project Governance**:
   - `rules/compliance/` cleanly separates project governance from game runtime logic, similar to how `.agents/` holds agent definitions and `docs/` holds specifications.
   - It serves as a drop-in directory configured declaratively in `pyproject.toml` via `rule_paths = ["rules/compliance"]`.

---

## 3. Why Tests Live in `tests/tools/ase_compliance/` and `tests/tools/compliance_rules/` (Not `tests/functional/unit/`)

In this project, guideline `CDE-TST-001` strictly mandates:
> **Bi-Directional Unit Test Path Mirroring:** Every unit test file under `tests/functional/unit/` must strictly mirror a module or package inside `src/`.

Placing tests for `tools/ase_compliance/` or `rules/compliance/` inside `tests/functional/unit/` would fail `CDE-TST-001`. Therefore:
- Engine and built-in rule tests live in: **`tests/tools/ase_compliance/`** (matching `tests/tools/runqa/` and `tests/tools/task_efficiency/`).
- Custom project rule (`P-*`) tests live in: **`tests/tools/compliance_rules/`**.

---

## 4. How Compliance Rules are Tested (Best Practices)

In contrast to legacy compliance testing in Pytest (where the test *was* the rule and inspected the real repository workspace), `ase-compliance` rules are tested as **isolated units**:

1. **Synthetic Code & Fixtures**:
   - Tests instantiate the rule class directly: `rule = DesignerLayerIsolationRule()`.
   - Tests construct synthetic violating and compliant code snippets in temporary directories (`tmp_path`) or in-memory contexts.
   - Fast execution: each test executes in **< 1 millisecond**.

2. **Testing Pattern Example (AST Rule)**:
   ```python
   from pathlib import Path
   from rules.compliance.architecture.designer_isolation import DesignerLayerIsolationRule
   from tools.ase_compliance.core.context import ASTContext


   def test_designer_isolation_catches_illegal_import(tmp_path: Path):
       rule = DesignerLayerIsolationRule()

       # 1. Test violation (positive case)
       bad_code = "from pacdesigner.canvas import CanvasWidget\n"
       bad_file = tmp_path / "src" / "pacframework" / "core" / "scene.py"
       bad_file.parent.mkdir(parents=True)
       bad_file.write_text(bad_code, encoding="utf-8")

       context = ASTContext.from_file(file_path=bad_file)
       violations = rule.check_ast(context=context)

       assert len(violations) == 1
       assert violations[0].rule_id == "P-DES-ARC-001"
       assert violations[0].line == 1

       # 2. Test clean code (negative case / false-positive check)
       good_code = "from pacframework.exceptions import EngineError\n"
       good_file = tmp_path / "src" / "pacframework" / "core" / "good.py"
       good_file.write_text(good_code, encoding="utf-8")

       good_context = ASTContext.from_file(file_path=good_file)
       assert rule.check_ast(context=good_context) == []
```

3. **Testing Pattern Example (Multi-Faceted / Project Rule)**:
   ```python
   from pathlib import Path
   from rules.compliance.game.scene_persistence import ScenePersistenceRule
   from tools.ase_compliance.core.context import ProjectContext


   def test_scene_persistence_detects_missing_asset(tmp_path: Path):
       # Create synthetic workspace layout in tmp_path
       scenes_dir = tmp_path / "demo_game" / "assets" / "data" / "scenes"
       scenes_dir.mkdir(parents=True)
       (scenes_dir / "office.yaml").write_text("background:\n  image: images/missing_bg.png\n", encoding="utf-8")

       rule = ScenePersistenceRule(config={"scenes_dir": "demo_game/assets/data/scenes"})
       context = ProjectContext(workspace_root=tmp_path)

       violations = rule.check_project(context)
       assert len(violations) == 1
       assert "missing_bg.png" in violations[0].message
```

