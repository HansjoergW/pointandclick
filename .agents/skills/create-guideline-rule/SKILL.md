---
name: create-guideline-rule
description: Use this skill when you need to create a new engineering guideline file or add a new rule to an existing guideline in the doc/engineering/guidelines/ directory. This skill ensures consistent ID naming (e.g., COD-PYT-001), prefix uniqueness, and a standardized Markdown structure with linked Good/Bad examples and a verifiable checklist. Use this skill whenever a user mentions "create a guideline", "add a rule", or "define a coding standard".
---

# Create or Update Guideline Rule

This skill automates the creation and maintenance of engineering guidelines. It ensures that every rule is uniquely identifiable, well-documented with examples, and verifiable.

## 1. Directory Structure and Categories
Guidelines are stored in `doc/engineering/guidelines/` under the following categories:
- `architecture/` (Global Category: **ARC**)
- `code/` (Global Category: **CDE**)
- `test/` (Global Category: **TST**)
- `document/` (Global Category: **DOC**)

## 2. Prefixes
Every guideline file MUST have a **Full Prefix** defined in its YAML frontmatter.
- **Full Prefix Schema:** `[CATEGORY]-[SUB-PREFIX]` (e.g., `CDE-PYTEXC`).
- **Sub-Prefix:** A 3-4 letter code representing the specific topic or technology. Avoid overly generic prefixes (like `PYT`) for specific topics (like `Exceptions`) to prevent collisions with core guidelines.

## 3. Workflow

### Phase A: Identification & Validation
1. Determine the category based on the directory.
2. Check if the task is to **CREATE** a new file or **UPDATE** an existing rule.
3. **If NEW file:**
    - Propose a 3-4 letter Sub-Prefix.
    - **MANDATORY:** Scan all existing `.md` files in `doc/engineering/guidelines/` to ensure the **Full Prefix** is globally unique.
4. **If UPDATING existing rule/file:**
    - Read the file and identify the specific Rule-ID to modify.
    - If adding a new rule, scan the file to find the next running number for the ID (e.g., if `CDE-PYT-002` exists, the next is `003`).
5. **MANDATORY — Semantic Deduplication Check:**
    - Before creating or adding any rule, read **all** existing `.md` files across **all** categories in `doc/engineering/guidelines/`.
    - For each existing rule, compare its intent with the proposed new rule.
    - If an existing rule already covers the same concern (even under a different prefix or category), do **NOT** create a duplicate. Instead:
      - Add a cross-reference (`see also [EXISTING-ID]`) if the scopes differ slightly, or
      - Propose extending the existing rule with an additional checklist item.
    - Report any overlap found to the user before proceeding.

### Phase B: Verification Context
1. Read `doc/product/architecture/tech_stack.md` to identify available tools (Linter, Test-Frameworks).
2. Use this context to determine the `Check Type`.

### Phase C: Generation / Modification
Construct or update the rule using the following template.

### Phase D: Graduate Lessons Learned (If Applicable)
If this guideline rule formalizes or resolves an operational lesson from `docs/engineering/lessons_learned.md`:
- Run `poetry run python .agents/skills/manage-lessons-learned/scripts/manage_lessons.py graduate <LESSON-ID> <RULE-ID>`
- This marks the entry as `[GRADUATED -> <RULE-ID>]` in `docs/engineering/lessons_learned.md` and retires it from active prompt warnings.

**Token-Efficiency Constraints** (these guidelines are loaded into LLM context for every task — brevity is critical):
- **Description:** Maximum 2 sentences. State WHAT is required and WHY. No filler words.
- **Good/Bad examples:** Maximum 5 lines of code each. Show only the essential pattern, not full files.
- **Callout text:** Must be specific to the rule. Generic text like `"Proper implementation."` or `"Violating implementation."` is **forbidden** — describe the concrete pattern or violation instead.

#### Rule Template:
```markdown
## [ID] Rule Title
**Description:** [Max 2 sentences: WHAT is required and WHY.]

### Examples
#### Good
> [!TIP]
> [Specific description of the correct pattern — not generic text.]
```[language]
# Max 5 lines showing the correct pattern
```

#### Bad
> [!WARNING]
> [Specific description of what violation looks like — not generic text.]
```[language]
# Max 5 lines showing the violation
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| [ID]-C-01 | Precise description of what to check. | [Type] | [Tool Rule ID or Script Path] |
```

## 4. Checklist Definitions
- **Tool:** For static analysis (e.g., Pylint, Ruff, Mypy). Provide the specific Rule-ID if possible.
- **Test:** For automated tests (e.g., Pytest scripts).
- **Agent:** For logic or structural checks that require an LLM (Quality-Gate-Agent).
- **Human:** Only if the check cannot be automated.

## 5. Constraints
- Never reuse a Rule-ID or Check-ID within the project.
- Never create a rule that semantically duplicates an existing rule (see Phase A, step 5).
- Description: max 2 sentences. Examples: max 5 lines each. No generic callout text.
- Checklist References must be concrete: a specific test function name, a tool rule ID (e.g., `ruff T201`), or a precise Agent check criterion. Never use bare `"pytest"` or `"ruff"` without specifics.
- Always include/update the YAML frontmatter:
```yaml
---
id: GDL-[FULL-PREFIX]
title: "Guidelines for [Topic]"
type: guideline
status: approved
description: "Guidelines for [Topic]"
tags: [guidelines, engineering, [topic-keywords]]
prefix: "[FULL-PREFIX]"
enforcement: [tool, test, agent]
---
```
