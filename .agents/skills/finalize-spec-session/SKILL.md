---
name: finalize-spec-session
description: Finalizes and archives an active SpecSession, running compliance verification, regenerating specification overview documentation and dependency diagrams, archiving raw conversation logs to SPEC-SESSION-<Seq>-logs.zip, moving the session document to docs/engineering/specs/archive/, and committing changes. Trigger when the user mentions "finalize spec session", "schliesse spec session ab", or "archive spec session".
---

# Finalize SpecSession Skill

This skill automates the closing and archiving of a `SPEC-SESSION-*.md` document.

> [!IMPORTANT]
> **Strict Language Directive:** All agent interactions, thought processes, status reports, and commits MUST be conducted strictly in **English**, regardless of whether the user prompts in German or English. Never mirror the prompt language to German.

---

## 1. Prerequisites & Strict User-Invocation Rule
 
 > [!CAUTION]
 > **Strict User Invocation Only:** The agent MUST NEVER run `finalize_spec_session.py` or trigger `/finalize-spec-session` autonomously. It may ONLY be executed when the user explicitly sends `/finalize-spec-session` or instructs to finalize and close the session.

Before running the finalization:
1. All modified specification documents in `docs/product/specs/` pass compliance checks:
   ```bash
   poetry run pytest -m spec_compliance
   ```
2. The working directory is clean or contains only the session changes.

---

## 2. Archiving Command

Execute the dedicated finalization script from the repository root:

```bash
poetry run python .agents/skills/finalize-spec-session/scripts/finalize_spec_session.py SPEC-SESSION-[ID]
```
*(Example: `poetry run python .agents/skills/finalize-spec-session/scripts/finalize_spec_session.py SPEC-SESSION-001`)*

By default, the script commits on the feature branch, pushes, merges `--no-ff` into `main`, and pushes `main`.

### Options:
- `--no-merge-to-main`: Retains the commit on the feature branch without merging into `main`.
- `--no-push`: Commits and merges locally without pushing to `origin`.

```bash
# Branch-only without merge to main:
poetry run python .agents/skills/finalize-spec-session/scripts/finalize_spec_session.py SPEC-SESSION-[ID] --no-merge-to-main

# Local-only (no push):
poetry run python .agents/skills/finalize-spec-session/scripts/finalize_spec_session.py SPEC-SESSION-[ID] --no-push
```

---

## 3. What the Script Automates Atomically

1. **Runs Specification Compliance Gate:** Executes `pytest -m spec_compliance`.
2. **Archives Raw Conversation Logs:** Compresses the IDE brain conversation log folder into `docs/engineering/specs/archive/SPEC-SESSION-[ID]-logs.zip`.
3. **Updates Session Frontmatter:** Sets `status: COMPLETED` and links the execution logs archive.
4. **Relocates Session File:** Moves the file from `active/` (or `planned/`) to `docs/engineering/specs/archive/`.
5. **Regenerates Spec Overviews:** Executes `poetry run python -m tools.ase_compliance.governance.spec.overview` to refresh multi-domain and domain-specific `README.md` catalogs with Mermaid dependency graphs.
6. **Git Commit & Push:** Stages the session file, zip archive, regenerated catalog `README.md` files, all modified specification documents under `docs/product/specs/`, and the backlog, commits with `docs(specs): archive SPEC-SESSION-[ID]-[slug] and update specifications`, and pushes unless `--no-push` is set.
