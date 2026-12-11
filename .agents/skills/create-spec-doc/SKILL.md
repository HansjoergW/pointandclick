---
name: create-spec-doc
description: Scaffolds a new context-bounded specification document under docs/product/specs/ (in dsn/, fw/, or game/ subfolder) from the standardized template, validating uppercase ContextID conventions and optionally initializing a planned SpecSession. Trigger when the user mentions "create spec", "neue spezifikation", "erstelle spec doc", "scaffold spec", or "define specification document".
---

# Create Specification Document Skill

This skill scaffolds a new specification document inside `docs/product/specs/` following the standardized structure (`P-DOC-SPC-001`, `DOC-SPC-002`, `P-DOC-SPC-003`).

> [!IMPORTANT]
> **Strict Language Directive:** All agent interactions, thought processes, status reports, and specifications MUST be written strictly in **English**, regardless of whether the user prompts in German or English. Never mirror the prompt language to German.

---

## 1. Domain Folders & ContextID Conventions

All specification documents live in dedicated domain subfolders under `docs/product/specs/`:
- `docs/product/specs/dsn/`: Scene Designer & Editor specifications (ContextID must start with `DSN-`, e.g. `DSN-CANVAS.md`).
- `docs/product/specs/fw/`: Framework & Core Engine specifications (ContextID must start with `FW-`, e.g. `FW-AUDIO-EMITTER.md`).
- `docs/product/specs/game/`: Demo Game narrative, puzzle, and scene content (ContextID must start with `GAME-`, e.g. `GAME-MANOR-PUZZLE.md`).

### Rules:
1. **Filename Rule:** `<DOMAIN>/<CONTEXT_ID>.md` where `<CONTEXT_ID>` is entirely uppercase.
2. **Clean Directory Principle:** No template or scratch files may be placed in `docs/product/specs/`. Only active, valid specifications belong there.
3. **Template Source:** Always copy from `.agents/skills/create-spec-doc/resources/spec_template.md`.

---

## 2. Execution Workflow

When invoked:
1. **Determine Domain & ContextID:**
   - Ask the user or deduce from intent: Which domain (`dsn`, `fw`, `game`)?
   - Formulate the uppercase ContextID (e.g. `DSN-TIMELINE` or `FW-DIALOGUE-SYSTEM`).
   - Target file: `docs/product/specs/<domain>/<CONTEXT_ID>.md`.
2. **Check for Existing Spec:**
   - Verify the file does not already exist. If it exists, inform the user and ask whether to update/append.
3. **Instantiate Template:**
   - Read `.agents/skills/create-spec-doc/resources/spec_template.md`.
   - Replace placeholders:
     - `[CONTEXT_ID]` with the concrete uppercase ContextID.
     - `[Specification Title]` with the human-readable title.
     - `[domain_tag]` with `designer`, `framework`, or `game`.
     - `YYYY-MM-DD` with the current date.
4. **Draft Initial Feature & Compute Hashes:**
   - Populate `F-[CONTEXT_ID]-001` with the initial scope description.
   - Set status to `DRAFT` or `DEFINED` and `tested: false`.
   - Compute the 5-character SHA-256 hash of the normalized description text using `poetry run python -c "from scripts.spec_hash import compute_spec_hash; print(compute_spec_hash(text='<description>'))"` and record it as `- **Hash:** \`<hash>\``.
   - For every constraint in the Constraints table, compute its hash and populate the `Hash` column.
5. **Verify Compliance:**
   - Run `poetry run pytest -m spec_compliance` to ensure the new document conforms to `P-DOC-SPC-001`, `DOC-SPC-002`, and `P-DOC-SPC-003`.
