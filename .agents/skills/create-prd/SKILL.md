---
name: create-prd
description: Use this skill to create a new PRD document group file or add a new PRD entry to an existing group file under doc/product/prd/. It ensures proper frontmatter configuration, ID sequential integrity, and templates.
---

# Create PRD Skill

This skill automates the creation and maintenance of Product Requirements Documents (PRDs) under `doc/product/prd/`.

## 1. Naming Convention
PRD group files must be stored in `doc/product/prd/` and named using lowercase, hyphenated slugs representing their domain topic (e.g., `refunds.md`, `payment-limits.md`).

## 2. YAML Frontmatter
Every PRD file must start with a YAML frontmatter block:
```yaml
---
id: PRD-[TOPIC] # Unique ID derived from topic code (e.g., PRD-REF, PRD-LIM)
title: "PRD: [Topic Title]"
type: prd
status: approved
description: "Business and product requirements for [Topic]"
tags: [prd, product, [topic-keywords]]
prefix: PRD-[TOPIC] # 3-4 uppercase characters topic code (e.g., PRD-REF, PRD-LIM)
---
```
Ensure that the `prefix` is globally unique across all files under `doc/product/prd/`.

## 3. Workflow for Creating a PRD Entry

### Step 1: File Selection
Identify if a PRD group file for this topic already exists (e.g., `doc/product/prd/refunds.md`).
- **If exists:** You will append the new entry to this file.
- **If not exists:** Create a new markdown file named `<topic-slug>.md` and write the YAML frontmatter first.

### Step 2: Next Sequential ID
Scan the file (or all PRD files if new) to determine the next sequential ID.
- IDs follow the pattern `PRD-[PREFIX]-[0-9]{3}` (e.g. `PRD-REF-001`).
- Suffixes start at `001` and increment by 1.

### Step 3: Write Entry
Use the standard entry template below. Verify that all terms align with [glossary.md](file:///c:/ieu/projects/ASE_Framework/example/doc/domain/glossary.md).

#### Entry Template:
```markdown
## [PRD-ID]: [Title]
* **Status:** Draft
* **Business Goal:** [Describe the business goal using Ubiquitous Language terms (e.g., Payment, Transaction, Sender, Recipient)]
* **Acceptance Criteria:**
  * [ ] [Business Criterion 1]
  * [ ] [Business Criterion 2]
```
