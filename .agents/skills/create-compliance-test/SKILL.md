---
name: create-compliance-test
description: Use this skill when creating or updating automated unit tests for ase-compliance rules under tests/tools/ase_compliance/ (built-in rules) or tests/tools/compliance_rules/ (project-specific P-* rules). Enforces isolated synthetic fixtures, namespace assertions, and fast targeted verification.
---

# Create Compliance Test Skill

This skill guides writing fast, isolated unit tests for `ase-compliance` rules. Compliance rules are tested against synthetic code/workspace fixtures (`tmp_path`, `FileContext`, `ASTContext`, `ProjectContext`) rather than scanning the live repository.

## 1. Test Directory Placement (Strict Mirroring with Rule Scope)

Never place compliance rule tests under `tests/functional/unit/` (which mirrors `src/` per `CDE-TST-001`). Use the exact directory matching the rule's scope:

| Rule Scope | Rule Location | Test Directory | ID Prefix |
| :--- | :--- | :--- | :--- |
| **Built-in Framework Rule** | `tools/ase_compliance/builtin_rules/<category>/` | `tests/tools/ase_compliance/` | No `P-` (e.g., `CDE-PYT-018`) |
| **Project-Specific Rule** | `rules/compliance/<category>/` | `tests/tools/compliance_rules/` | Mandatory `P-` (e.g., `P-DES-ARC-001`) |

All test files must use the `test_` prefix (e.g., `tests/tools/compliance_rules/test_designer_isolation_rule.py`).

## 2. Testing Pattern (Isolated Synthetic Fixtures)

Every compliance rule test suite must verify:
1. **Metadata & Namespace Contract:** Assert `rule.metadata.id` and `CheckItem.id`s match the expected built-in (no `P-`) or project (`P-*`) prefix, and verify `RuleRegistry.register_rule_class(..., is_builtin=...)` accepts the rule without raising `InvalidRuleIdNamespaceError`.
2. **Positive Case (Violation Detection):** Construct a minimal violating snippet/file in `tmp_path` and assert `len(violations) == 1`, exact `violations[0].rule_id`, line number, and diagnostic message.
3. **Negative Case (Compliant Code / No False Positives):** Construct a minimal compliant snippet/file and assert `violations == []`.

### Canonical Context Constructors
Use these exact signatures for synthetic test fixtures (verify any other helper signatures via `ast-inspector` MCP `ast_get_signature` before writing tests):
- `FileContext.from_file(file_path=path)`
- `ASTContext.from_file(file_path=path)`
- `ProjectContext(workspace_root=tmp_path, all_files=[])`

### Example Template (Project-Specific AST Rule)
```python
from pathlib import Path

from rules.compliance.architecture.designer_isolation import DesignerLayerIsolationRule
from tools.ase_compliance.core.context import ASTContext
from tools.ase_compliance.core.registry import RuleRegistry


def test_designer_isolation_catches_illegal_import(tmp_path: Path) -> None:
    registry = RuleRegistry()
    registry.register_rule_class(rule_cls=DesignerLayerIsolationRule, is_builtin=False)

    rule = DesignerLayerIsolationRule()
    assert rule.metadata.id == "P-DES-ARC-001"

    bad_file = tmp_path / "src" / "pacframework" / "core" / "scene.py"
    bad_file.parent.mkdir(parents=True)
    bad_file.write_text("from pacdesigner.canvas import CanvasWidget\n", encoding="utf-8", newline="\n")

    violations = rule.check_ast(context=ASTContext.from_file(file_path=bad_file))
    assert len(violations) == 1
    assert violations[0].rule_id == "P-DES-ARC-001"

    good_file = tmp_path / "src" / "pacframework" / "core" / "good.py"
    good_file.write_text("from pacframework.exceptions import EngineError\n", encoding="utf-8", newline="\n")
    assert rule.check_ast(context=ASTContext.from_file(file_path=good_file)) == []
```

## 3. Verification Commands
Run targeted tests and verify workspace rule discovery + guideline freshness:
```powershell
poetry run pytest tests/tools/compliance_rules/ tests/tools/ase_compliance/ -v
poetry run python -m tools.ase_compliance check --stage qa --rule DOC-GDL-001
```
