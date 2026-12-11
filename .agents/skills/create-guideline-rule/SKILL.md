---
name: create-guideline-rule
description: Use this skill when you need to create a new engineering compliance rule or update an existing rule in the ase-compliance Guideline-as-Code engine. Enforces the built-in vs. project-specific (P- prefix) namespace contract, semantic deduplication, CheckItem structure, and automated guideline Markdown regeneration under docs/engineering/guidelines/. Use this skill whenever a user mentions "create a guideline", "add a rule", or "define a coding standard".
---

# Create or Update Guideline Rule (Guideline-as-Code)

This skill guides creating and updating engineering rules in `ase-compliance`. Every rule is implemented as a Python `BaseRule` subclass that serves as the single source of truth for static checking and generated Markdown under `docs/engineering/guidelines/*.md` (`DOC-GDL-001`).

## 1. Built-in vs. Project-Specific Scope & Namespace Contract (Mandatory)

`RuleRegistry.register_rule_class()` mechanically enforces a strict namespace boundary via `PROJECT_RULE_PREFIX = "P-"` (`InvalidRuleIdNamespaceError`):

| Scope | Rule Location | Test Location | Rule ID & Check ID Prefix | Examples |
| :--- | :--- | :--- | :--- | :--- |
| **Built-in Framework Rule** (project-agnostic ASE rule) | `tools/ase_compliance/builtin_rules/<category>/` | `tests/tools/ase_compliance/` | **MUST NOT** start with `P-` | `CDE-PYT-023`, `CDE-PYT-023-C-01`, `DOC-TSK-001` |
| **Project-Specific Rule** (repo/domain-specific rule) | `rules/compliance/<category>/` | `tests/tools/compliance_rules/` | **MUST** start with `P-` | `P-DES-ARC-005`, `P-DES-ARC-005-C-01`, `P-ARC-LAY-015` |

- **Rule ID Schema:**
  - Built-in: `[CATEGORY]-[SUB]-[NNN]` (e.g., `CDE-PYT-018`, `DOC-GEN-003`, `ARC-LAY-007`)
  - Project-specific: `P-[CATEGORY]-[SUB]-[NNN]` (e.g., `P-DES-ARC-001`, `P-ARC-LAY-005`, `P-CDE-QT6-001`)
- **Check ID & Violation Consistency:** Every `CheckItem.id` in `RuleMetadata.checks` and every emitted `Violation.rule_id` must obey the same `P-` prefix rule as `RuleMetadata.id`.
- **Categories:** Built-in baseline (`architecture`, `code`, `docs`, `tests`, `spec`) plus project categories declared in `pyproject.toml` (`game`, `designer`).

## 2. Workflow

### Phase A: Scope, Deduplication & ID Allocation
1. Decide whether the rule is **project-agnostic** (built-in under `tools/ase_compliance/builtin_rules/`) or **project-specific** (under `rules/compliance/`).
2. Run `poetry run python -m tools.ase_compliance list-rules` to inspect all active rules, verify semantic uniqueness (never duplicate an existing rule—extend its checks or cross-reference instead), and pick the next sequential ID in the appropriate namespace.
3. Verify the target file stays within `CDE-PYT-018` size limits ($\le 500$ LOC green zone).

### Phase B: Implement the Rule Class (`BaseRule` / `ASTFileRule` / `TextFileRule` / `ProjectRule`)
Implement the rule with complete `RuleMetadata`:
- `id`: Globally unique ID obeying the `P-` namespace contract.
- `title`: Concise rule title.
- `description`: Max 2 sentences stating WHAT is required and WHY.
- `category`: Target category filename stem (e.g., `code`, `architecture`, `designer`, `game`, `docs`, `spec`, `tests`).
- `checks`: Concrete `CheckItem(id=..., description=..., check_type="Static", reference="<RuleClassName>")` list.
- `rationale`, `bad_example`, `good_example`: Token-efficient, specific examples (max 5 lines each; no generic text).
- All hooks (`applies_to`, `check_text`, `check_ast`, `check_project`) must enforce keyword-only arguments (`*`).

### Phase C: Unit Test & Regenerate Guidelines
1. Write isolated unit tests using synthetic fixtures (`tmp_path`, `ASTContext`, `FileContext`, `ProjectContext`) via the `create-compliance-test` skill.
2. Regenerate `docs/engineering/guidelines/*.md` (which automatically splits each category into `## Built-in Framework Rules` and `## Project-Specific Rules` subsections):
   ```powershell
   poetry run python -m tools.ase_compliance docs --output-dir docs/engineering/guidelines --split-categories
   ```
3. Verify zero namespace errors, zero collisions, and guideline freshness:
   ```powershell
   poetry run python -m tools.ase_compliance list-rules
   poetry run python -m tools.ase_compliance check --stage qa --rule DOC-GDL-001
   ```

### Phase D: Graduate Lessons Learned (If Applicable)
If this rule formalizes an active lesson in `docs/engineering/lessons_learned.md`:
- Run `poetry run python .agents/skills/manage-lessons-learned/scripts/manage_lessons.py graduate <LESSON-ID> <RULE-ID>`.

## 3. Constraints
- Never edit generated `docs/engineering/guidelines/*.md` files by hand; always regenerate via `ase_compliance docs --split-categories`.
- Never reuse a Rule-ID or Check-ID across built-in or project scopes (`DuplicateRuleIdError`).
- Never omit `P-` on project rules or add `P-` on built-in rules (`InvalidRuleIdNamespaceError`).
