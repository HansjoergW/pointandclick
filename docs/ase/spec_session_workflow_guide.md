---
id: GUIDE-SPEC-SESSION-WORKFLOW
title: "Specification Process & SpecSession Workflow Guide"
type: userguide
status: active
description: "User and Agent operational guide explaining Context-Bounded Specification Documents, the SpecSession lifecycle, specialized skills, hashing and staleness audits, and interplay with the ASE Task workflow."
tags: [ase, userguide, specifications, spec_session, workflow, skills]
---

# Specification Process & SpecSession Workflow Guide

This guide describes how specifications are defined, reviewed, versioned, and verified in the **Agentic Software Engineering (ASE)** environment of the Point & Click Adventure Engine project.

---

## 1. Overview & Core Philosophy

In an **Agentic-First** engineering environment, requirements and architectural specifications must be:
1. **Machine-Readable & Unambiguous:** Free of conversational fluff and conflicting requirements.
2. **Context-Bounded:** Segmented by cohesive functional subsystems rather than sprawling monolithic requirement documents.
3. **Traceable & Test-Verified:** Directly correlated with automated test cases via explicit pytest markers (`@pytest.mark.feature`, `@pytest.mark.constraint`).
4. **Resistant to Reward-Hacking:** Protecting tests from being trivially edited or outdated without conscious review.

Specifications live under `docs/product/specs/` across three bounded domains:
- `docs/product/specs/dsn/`: Scene Designer desktop application (`DSN-*`).
- `docs/product/specs/fw/`: Core Framework and Engine runtime (`FW-*`).
- `docs/product/specs/game/`: Narrative scripting, puzzles, and demo game application (`GAME-*`).

---

## 2. Anatomy of a Specification Document

Every specification document adheres to `DOC-SPC-001`, `DOC-SPC-002`, and `DOC-SPC-003` (defined in `docs/engineering/guidelines/document/specification_guideline.md`).

### 2.1 File Location & Frontmatter
The filename matches the uppercase `context_id` with `.md`:
```yaml
---
id: SPEC-DSN-CANVAS
context_id: DSN-CANVAS
title: "Scene Designer Canvas System"
status: ACTIVE
last_updated: 2026-10-18
tags: [specification, designer, canvas]
---
```

### 2.2 Features & Constraints Structure
A specification contains an introductory **Context Story** (UserStory or SystemStory), followed by Features and optional Constraints:

```markdown
### F-DSN-CANVAS-001: Foreground Layer Visibility Toggle
- **Status:** DEFINED
- **Tested:** false
- **Hash:** `a1b2c`
- **References:** [Ref: Canvas Layers](#ref-canvas-layers)

The designer canvas allows toggling foreground layer visibility to inspect underlying walkboxes and actors.

| ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CANVAS-001-C-001` | Visibility state must persist across canvas redraws | `DEFINED` | `false` | `d4e5f` |
```

#### Lifecycle Statuses:
- `DRAFT`: Under active discussion or incomplete definition.
- `DEFINED`: Fully specified, hashed, and frozen for implementation.
- `IMPLEMENTED`: Functionality is in place and verified by tests (`tested: true`).
- `RETIRED`: Deprecated or replaced.

---

## 3. The SpecSession Lifecycle

Creating, majorly updating, or restructuring specification documents occurs in a **SpecSession**. This isolates requirements engineering from implementation churn.

```
 docs/engineering/specs/
   ├── planned/   -> SPEC-SESSION-XXX-<slug>.md (Draft or planned session)
   ├── active/    -> SPEC-SESSION-XXX-<slug>.md (Under active elaboration/review)
   └── archive/   -> SPEC-SESSION-XXX-<slug>.md (Archived session with zipped logs)
```

### Phase 1: Planning / Scaffolding (`create-spec-doc`)
- **Trigger:** Prompt the agent to create a new specification document (e.g. `create spec doc for Scene Inspector`).
- **Skill:** `create-spec-doc`
  - Scaffolds a new spec document in `docs/product/specs/{dsn,fw,game}/<CONTEXT_ID>.md` from the standardized template.
  - Optionally initializes a planned `SPEC-SESSION-XXX` tracking document.

### Phase 2: Review & Refinement (`review-spec`)
- **Trigger:** Review, challenge, and stress-test the specification against domain language and edge cases.
- **Skill:** `review-spec`
  - Validates that Context IDs, Feature numbers, and Constraint tables adhere strictly to guidelines.
  - Generates deterministic 5-character hashes for all Feature and Constraint texts.
  - Transitions features from `DRAFT` to `DEFINED` when ready.

### Phase 3: Finalization & Archiving (`finalize-spec-session`)
- **Trigger:** Finalize and close the specification session.
- **Skill / Script:** `finalize-spec-session` (`poetry run python .agents/skills/finalize-spec-session/scripts/finalize_spec_session.py SPEC-SESSION-XXX`)
  - **Lightweight QA Gate:** Executes `poetry run pytest -m spec_compliance` (<2 seconds) validating document structures, frontmatters, language policy, and text-to-hash consistency without running heavy GUI/rendering tests.
  - Packages conversation logs into `SPEC-SESSION-XXX-logs.zip`.
  - Moves the session file from `active/` to `archive/` and commits the changes.

---

## 4. Content Hashing & Passive Staleness Audits

To ensure tests and specifications remain in lockstep without creating fragile, blocking CI failures or prompting agents to blindly "reward-hack" hashes:

### 4.1 Deterministic Hash Calculation
Feature and Constraint description texts are normalized and hashed:
1. Strip leading and trailing whitespace.
2. Convert text to lowercase.
3. Remove punctuation characters.
4. Collapse all whitespace into single spaces.
5. Take the first 5 hexadecimal characters of SHA-256 (`hashlib.sha256(text.encode("utf-8")).hexdigest()[:5]`).

### 4.2 Automated Compliance (`test_spec_feature_hashes.py`)
- Compliance tests enforce that the hash printed in markdown matches the actual text description.
- If a developer or agent edits the specification text, they must recalculate the hash in the markdown.

### 4.3 Test Marker Tracking
When functional, unit, or E2E tests are implemented, they record the spec hash:
```python
@pytest.mark.feature("F-DSN-CANVAS-001", hash="a1b2c")
@pytest.mark.constraint("F-DSN-CANVAS-001-C-001", hash="d4e5f")
def test_foreground_toggle_persists():
    ...
```

### 4.4 Passive Drift Audit (Anti-Reward-Hacking)
- Outdated hashes in test markers do **not** fail the main QA gate (`run_qa.py`).
- A dedicated audit rule (`poetry run python -m tools.ase_compliance check --stage qa --rule DOC-SPC-002`) scans all test markers against the active specifications.
- **Interplay during Task Planning (`create-task` / `review-task`):**
  When a task is planned or reviewed, the agent runs the drift check. If test drift is detected, the agent asks the user:
  > *"Test `test_foreground_toggle_persists` references hash `a1b2c`, but the specification was updated to `9f8e7`. Should adapting these tests be included in the task scope?"*
  This ensures that tests are intentionally updated alongside domain logic rather than having their markers blindly overwritten.

---

## 5. Interplay between Specs and the Task Process

The specification process and the code implementation process operate as complementary loops:

```
┌────────────────────────────────────────────────────────┐
│                  SpecSession Loop                      │
│                                                        │
│  [create-spec-doc] ──> [review-spec] ──> [finalize]   │
│           │                                    │       │
│           ▼                                    ▼       │
│      Draft Specs                         Defined Specs │
│                                           with Hashes  │
└──────────────────────────┬─────────────────────────────┘
                           │
                           ▼
┌────────────────────────────────────────────────────────┐
│                     Task Loop                          │
│                                                        │
│  [create-task] (Runs drift check & user query)         │
│         │                                              │
│         ▼                                              │
│  [review-task] (Design Freeze & Scoping)               │
│         │                                              │
│         ▼                                              │
│  [implement-task] (Code + Tests with @pytest markers)  │
│         │                                              │
│         ▼                                              │
│  [finalize-task] (Full QA Gate: `run_qa.py`)           │
└────────────────────────────────────────────────────────┘
```

1. **Specs precede implementation:** New capabilities are specified and reviewed in `docs/product/specs/` before creating implementation tasks.
2. **Tasks reference Specs:** The task document references the Feature/Constraint IDs under Section I (WHAT).
3. **Incremental refinement:** Minor constraint additions or clarifying adjustments can occur directly during task implementation, documented in Section II (HOW) of the active task.
4. **Completion:** Marking a Feature or Constraint as `IMPLEMENTED` with `tested: true` requires corresponding `@pytest.mark.feature` / `@pytest.mark.constraint` decorators in the codebase.
