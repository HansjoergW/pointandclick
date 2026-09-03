---
name: create-requirement
description: Use this skill to create a new Requirement group file or add a new Requirement entry to an existing group file under doc/product/requirements/. It ensures proper frontmatter configuration, ID sequential integrity, and mandatory referencing of a PRD.
---

# Create Requirement Skill

This skill automates the creation and maintenance of Technical Requirements (Specifications) under `doc/product/requirements/`.

## 1. Naming Convention
Requirement files must be stored in `doc/product/requirements/` and named using lowercase, hyphenated slugs representing their domain topic (e.g., `refunds.md`, `payment-limits.md`).

## 2. YAML Frontmatter
Every Requirement file must start with a YAML frontmatter block:
```yaml
---
id: REQ-[TOPIC] # Unique ID derived from topic code (e.g., REQ-REF, REQ-LIM)
title: "Technical Requirements: [Topic Title]"
type: requirement
status: approved
description: "Technical specifications and requirements for [Topic]"
tags: [requirement, technical, [topic-keywords]]
prefix: REQ-[TOPIC] # 3-4 uppercase characters topic code (e.g., REQ-REF, REQ-LIM)
---
```
Ensure that the `prefix` is globally unique across all files under `doc/product/requirements/`.

## 3. Workflow for Creating a Requirement Entry

### Step 1: File Selection
Identify if a Requirement group file for this topic already exists (e.g., `doc/product/requirements/refunds.md`).
- **If exists:** You will append the new entry to this file.
- **If not exists:** Create a new markdown file named `<topic-slug>.md` and write the YAML frontmatter first.

### Step 2: Next Sequential ID
Scan the file (or all Requirement files if new) to determine the next sequential ID.
- IDs follow the pattern `REQ-[PREFIX]-[0-9]{3}` (e.g. `REQ-REF-001`).
- Suffixes start at `001` and increment by 1.

### Step 3: Reference PRD
A Requirement MUST reference at least one existing PRD ID (e.g., `PRD-REF-001`). Ensure that the PRD ID exists in one of the files under `doc/product/prd/`.

### Step 4: Write Entry
Use the standard entry template below. Ensure technical specifications align with the Ubiquitous Language terms where applicable.

#### Entry Template:
```markdown
## [REQ-ID]: [Title]
* **Status:** Draft
* **Type:** Functional # Or Non-Functional
* **References:** [PRD-ID] # Must be a valid PRD ID, or multiple comma-separated IDs
* **Technical Description:**
  [Describe the technical implementation details]
* **Technical Acceptance Criteria:**
  * [ ] [Testable Criteria 1]
  * [ ] [Testable Criteria 2]
```
