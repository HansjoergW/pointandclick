---
name: finalize-spec-session
description: Finalizes and archives an active SpecSession, running compliance verification, archiving raw conversation logs to SPEC-SESSION-<Seq>-logs.zip, moving the session document to docs/engineering/specs/archive/, and committing changes. Trigger when the user mentions "finalize spec session", "schliesse spec session ab", or "archive spec session".
---

# Finalize SpecSession Skill

This skill automates the closing and archiving of a `SPEC-SESSION-*.md` document.

> [!IMPORTANT]
> **Strict Language Directive:** All agent interactions, thought processes, status reports, and commits MUST be conducted strictly in **English**, regardless of whether the user prompts in German or English. Never mirror the prompt language to German.

---

## 1. Prerequisites

Before running the finalization:
1. All modified specification documents in `docs/product/specs/` pass compliance checks:
   ```bash
   poetry run pytest tests/compliance/document/test_specification_documents.py
   ```
2. The working directory is clean or contains only the session changes.

---

## 2. Archiving Workflow

1. **Verify Compliance:** Ensure all specifications under `docs/product/specs/` are compliant (`DOC-SPC`).
2. **Archive Conversation Logs:**
   - Locate the conversation log folder under AppData brain logs.
   - Zip logs to `docs/engineering/specs/archive/SPEC-SESSION-[ID]-logs.zip`.
3. **Update Frontmatter:**
   - Set `status: COMPLETED`.
   - Update `execution_logs_archive` with link to zip.
4. **Move Session File:**
   - Move from `docs/engineering/specs/active/` to `docs/engineering/specs/archive/`.
5. **Git Commit:**
   - Stage archived session and modified specs.
   - Commit with message: `docs(specs): archive SPEC-SESSION-[ID]-[slug]`.
