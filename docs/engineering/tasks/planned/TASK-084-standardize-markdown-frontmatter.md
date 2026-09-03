# TASK-084: Standardize Markdown Frontmatter Across Docs

## metadata
- **Status:** READY_TO_IMPLEMENT
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `02ba704a-18f5-49ed-baf2-fcebb918bace`
  - **Design & Thought Log:** [TASK-084-thoughts.md](../../../scratch/TASK-084-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-084-logs.zip](./TASK-084-logs.zip) (Created during archiving)

---

## I. WHAT (Definition & Scope)
<!--
To be filled out during the task planning phase and frozen after review. 
No modifications allowed during implementation without moving the task back to UNDER_REVIEW.
-->

### 1. Goal
Introduce a mandatory, minimal YAML frontmatter schema across all Markdown files under `docs/` to enable token-efficient discovery, automated compliance checks, and clear semantic indexing for AI agents and developers.

### 2. Functional & Technical Acceptance Criteria
- [ ] A formalized guideline rule defines the required YAML frontmatter structure for Markdown documents under `docs/` (e.g., `id`, `title`, `type`, `status`, `tags`, `description`).
- [ ] A dedicated compliance test in `tests/compliance/` verifies that 100% of `.md` files under `docs/` (including all active, planned, permanent docs, and archived tasks) adhere strictly to the frontmatter schema.
- [ ] An automated migration script converts all archived tasks (`docs/engineering/tasks/archive/*.md`) by extracting existing metadata and adding compliant YAML frontmatter.
- [ ] All existing markdown files under `docs/` (domain, engineering, product) are updated with compliant frontmatter metadata.
- [ ] Creation skills (`create-task`, `create-prd`, `create-requirement`, `create-guideline-rule`, etc.) generate matching frontmatter in their templates.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Frontmatter Architecture: Base Schema + Type Extensions:**
  - **1. Mandatory Base Schema (Applies to EVERY `.md` document under `docs/`):**
    ```yaml
    ---
    id: string            # Unique identifier (e.g. DOC-GLOS-001, RULE-DOC-001, TASK-084, PRD-001, REQ-001)
    title: string         # Clear, concise human-readable document title
    type: string          # Enum: [domain, guideline, architecture, prd, requirement, task, userguide, general]
    status: string        # Enum: [draft, planned, active, approved, completed, deprecated]
    description: string   # 1-2 sentences summarizing content & purpose for fast retrieval
    tags: list[string]    # Mandatory list of keywords/synonyms (e.g. [camera, letterbox, viewport])
    ---
    ```
  - **2. Optional / Type-Specific Extension Fields:**
    - **Guidelines (`type: guideline`):**
      - `enforcement: list[string]` — Enforcement levels, e.g. `[tool, test, agent]`.
    - **Architecture / Subsystem Specifications (`type: architecture`):**
      - `subsystem: string` — Subsystem name (e.g. `camera`, `inventory`, `narrative`).
      - `implements_requirements: list[string]` — List of requirement IDs (e.g. `[REQ-ARC-001]`).
      - `adr_references: list[string]` — List of linked ADR IDs (e.g. `[ADR-001]`).
    - **PRD & Requirements (`type: prd` | `type: requirement`):**
      - `version: string` — Document version (e.g. `"1.0"`).
      - `priority: string` — `low` | `medium` | `high` | `critical`.
      - `depends_on: list[string]` — List of prerequisite PRD/REQ IDs.
    - **Tasks (`type: task`):**
      - `task_type: string` — `FEATURE_IMPLEMENTATION` | `BUG_FIX` | `REFACTORING`.
      - `conversation_id: string` — Active Conversation UUID.
      - `references: dict` — Links to Requirement, Bug Report, or ADR.
    - **General / Cross-Cutting:**
      - `related: list[string]` — List of related document IDs or links.

- **Automated ID Generation Taxonomy:**
  - **Sequential (`PREFIX-NNN`):** Für Artefakte mit klarem Erstellungs-/Lebenszyklus:
    - Tasks: `TASK-[0-9]{3}` (z. B. `TASK-084`)
    - PRDs: `PRD-[0-9]{3}` (z. B. `PRD-001`)
    - Requirements: `REQ-[0-9]{3}` oder `REQ-[TOPIC]-[0-9]{3}` (z. B. `REQ-001`, `REQ-CAM-001`)
    - ADRs: `ADR-[0-9]{3}` (z. B. `ADR-001`)
  - **Deterministisch / Slug-basiert (`PREFIX-[TOPIC]-[SLUG]`):** Für inhaltliche Dokumente & Spezifikationen (abgeleitet aus Pfad & Thema):
    - Domain: `DOM-GLOS-[SLUG]`, `DOM-RULE-[SLUG]` (z. B. `DOM-GLOS-MAIN`, `DOM-RULE-CORE`)
    - Architecture: `ARC-[SUBSYSTEM]-[SLUG]` (z. B. `ARC-CAM-CONTROLLER`, `ARC-NAV-PATHFINDING`, `ARC-SYS-OVERVIEW`)
    - Guidelines: `GDL-[TOPIC]-[SLUG]` (z. B. `GDL-PYT-CODING`, `GDL-DOC-FRONTMATTER`)
    - Allgemein: `DOC-[SLUG]` (z. B. `DOC-USERGUIDE`)

- **Archived Tasks Migration:**
  - Automated migration via helper script `scripts/migrate_docs_frontmatter.py` to parse `## metadata` and goal statements from `docs/engineering/tasks/archive/*.md` into valid frontmatter with `type: task` and `status: completed`.

- **Compliance Enforcement:**
  - Automated pytest compliance test (`tests/compliance/test_docs_frontmatter_compliance.py`) parsing all `.md` files under `docs/` using `yaml` (PyYAML).
  - Validates that mandatory base fields exist and are non-empty, and type enums and ID patterns are valid across all active, planned, permanent, and archived docs.

- **Skill & Template Alignment:**
  - Update template definitions in `.agents/skills/` (`create-task`, `create-prd`, `create-requirement`, `create-guideline-rule`, etc.) so new files are created compliant by default.

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Guidelines, Scripts & Compliance
- [ ] **Guidelines & Tests**
  - [NEW] `docs/engineering/guidelines/doc_frontmatter_guidelines.md` (or rule in existing guideline)
  - [NEW] `scripts/migrate_docs_frontmatter.py`
  - [NEW] `tests/compliance/test_docs_frontmatter_compliance.py`

#### Docs Updates & Migration
- [ ] **Domain & Architecture Docs**
  - [MODIFY] `docs/domain/*.md`
  - [MODIFY] `docs/product/**/*.md`
  - [MODIFY] `docs/engineering/**/*.md`
  - [MODIFY] `docs/userguide.md`
- [ ] **Archived Tasks Migration**
  - [MODIFY] `docs/engineering/tasks/archive/*.md` (All historical tasks)

#### Skills & Templates
- [ ] **Skills**
  - [MODIFY] `.agents/skills/create-task/SKILL.md`
  - [MODIFY] `.agents/skills/create-prd/SKILL.md`
  - [MODIFY] `.agents/skills/create-requirement/SKILL.md`
  - [MODIFY] `.agents/skills/create-guideline-rule/SKILL.md`

### 3. Execution Log / Notes
*(To be populated during execution)*

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [ ] **Compliance Tests:** `poetry run pytest tests/compliance/test_docs_frontmatter_compliance.py`
- [ ] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] All `.md` files under `docs/` have valid YAML frontmatter.
- [ ] Compliance tests pass and code quality checks succeed without warnings.

### 3. Test & Verification Output
```bash
# Output of run_qa.py
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-084-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
