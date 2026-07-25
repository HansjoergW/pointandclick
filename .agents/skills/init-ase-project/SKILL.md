---
name: init-ase-project
description: Initialize or migrate an existing codebase to follow the Agentic Software Engineering (ASE) Framework. Use this skill when a user wants to set up a project according to ASE principles, initialize the ASE directory layout, create task/adr/requirement/glossary templates, set up the AGENT.md file, or provision local ASE loop automation skills.
---

# Initialize ASE Project Skill

This skill automates the setup of the Agentic Software Engineering (ASE) Framework in any repository or directory. It creates standard folder structures, copies templates, provisions local task loop skills, and initializes configuration files.

## Workflow Instructions

Follow these steps sequentially when triggered:

### 1. Project Configuration & Scoping
- **Determine the Target Directory:** Ask the user for the absolute path to the project root directory. If none is specified, default to the current active workspace root.
- **Collect Project Metadata:** Ask the user for the **Project Name** and **Primary Programming Language** (e.g. Python, JavaScript, TypeScript, Go).
- **Determine target test framework:** Ask the user what testing framework is used (e.g. pytest, jest, vitest, cargo test).

### 2. Create Directory Structure
Within the target project directory, create the following subdirectories if they do not exist:
- `doc/`
- `doc/domain/` (for glossary and domain rules)
- `doc/product/` (for product requirements, vision)
- `doc/product/requirements/`
- `doc/engineering/`
- `doc/engineering/guidelines/`
- `doc/engineering/adr/` (for Architectural Decision Records)
- `doc/engineering/tasks/`
- `doc/engineering/tasks/planned/`
- `doc/engineering/tasks/archive/`
- `tests/`
- `tests/compliance/` (for architecture compliance, guidelines enforcement)
- `tests/functional/` (for functional acceptance criteria tests)
- `.agents/`
- `.agents/skills/`
- `.rules/`

### 3. Deploy Configuration & Rule Files
Copy and customize these core agent configuration files from the skill's assets:
- **`AGENT.md` (Project Root):**
  - Use [agent_template.md](file:///c:/ieu/projects/ASE_Framework/.agents/skills/init-ase-project/assets/templates/agent_template.md) as the source.
  - Replace placeholders (`[Project Name]`, language specifics, file structure paths) to match the target project.
- **`.rules/global_rules.md`:**
  - Copy [rules_template.md](file:///c:/ieu/projects/ASE_Framework/.agents/skills/init-ase-project/assets/templates/rules_template.md).
  - This establishes the strict German-for-communication, English-for-artifacts policy, plus the boot sequence routine.

### 4. Deploy Base Templates & Seeds
Copy the following template files from the skill's assets to their designated directories:
- **Glossary:** Copy [glossary_template.md](file:///c:/ieu/projects/ASE_Framework/.agents/skills/init-ase-project/assets/templates/glossary_template.md) to `doc/domain/glossary.md`.
- **Domain Rules:** Copy [domain_rules.md](file:///c:/ieu/projects/ASE_Framework/.agents/skills/init-ase-project/assets/templates/domain_rules.md) to `doc/domain/domain_rules.md`.
- **Task Template:** Copy [task_template.md](file:///c:/ieu/projects/ASE_Framework/.agents/skills/init-ase-project/assets/templates/task_template.md) to `doc/engineering/tasks/task_template.md`.
- **Requirement Template:** Copy [requirement_template.md](file:///c:/ieu/projects/ASE_Framework/.agents/skills/init-ase-project/assets/templates/requirement_template.md) to `doc/product/requirements/requirement_template.md`.
- **ADR Template:** Copy [adr_template.md](file:///c:/ieu/projects/ASE_Framework/.agents/skills/init-ase-project/assets/templates/adr_template.md) to `doc/engineering/adr/adr_template.md`.
- **Seed Task (TASK-000):** Copy [task_000_bootstrap.md](file:///c:/ieu/projects/ASE_Framework/.agents/skills/init-ase-project/assets/templates/task_000_bootstrap.md) to `doc/engineering/tasks/archive/TASK-000-bootstrap.md`.

### 5. Provision Local Automation Skills
To enable the task loop automation immediately, copy the core skills from this skill's `assets/skills/` directory into the target project's `.agents/skills/` directory:
- `create-task`
- `review-task`
- `implement-task`
- `finalize-task`
- `compliance-check`

Ensure the copied skills' paths and instructions are adjusted if they contain any hardcoded references.

### 6. Verify and Report
- Confirm that all files are created and placed correctly.
- Provide a summary report to the user in German, showing the tree structure of the generated files and instructions on how to run tests or begin the first task.
