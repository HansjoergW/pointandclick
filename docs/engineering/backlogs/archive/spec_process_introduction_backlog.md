---
id: BKL-SPEC-PROCESS
title: Specification Process and Document Formalization Backlog
type: general
status: completed
description: Backlog for formalizing context-bounded specification documents, spec sessions, and traceability.
tags: [backlog, specification, requirements, engineering]
---

# Backlog: Specification Process & Document Formalization

This backlog coordinates the introduction of the context-bounded **Specification Document** standard, its **Lifecycle Process (`SpecSession`)**, automated **Testing & Traceability Markers**, and its integration into the **ASE Framework**.

---

## Overview & Goals

- **Deprecate & Replace Phase-Bound Requirements:** Phase-oriented requirements (e.g. `REQ-DSN3-*`) are rigid and do not scale with iterative feature refinement. They will be superseded by context-bounded specification documents under `docs/product/specs/`.
- **Structured Specification Documents:** Specifications are partitioned by cohesive context domains, defining Features (`F-<ContextID>-<Seq>`) and refining Constraints (`<FeatureID>-C-<Seq>`) with clear status tracking and verifiable `tested` attributes.
- **Formalized Specification Process (`SpecSession`):** Mirrored after the ASE task lifecycle (`planned/` -> `active/` -> `archive/`), ensuring that every specification refinement, addition, or retirement is tracked, documented, and archived with raw conversation logs.
- **Automated Traceability & Compliance:** Pytest markers connect test functions to features and constraints, enabling automated verification of the `tested` flag via compliance checks.

---

## Epic 1: Specification Document (Format, Structure, Storage)

### 1.1 Document Structure & Schemas
- **Storage & Directory Structure:**
  - Standard top-level domain subfolders under `docs/product/specs/`:
    - `docs/product/specs/dsn/` — Scene Designer & Editor specifications.
    - `docs/product/specs/fw/` — Engine & Core Framework specifications.
    - docs/product/specs/game/ - Game-specific narrative/puzzle specifications (demo_game).
  - Flat within domain folder (no arbitrarily deep subfolders like `specs/fw/audio/...`).
  - *Clean Directory Principle:* All files under docs/product/specs/ are active specifications. Templates are stored strictly in skill resources (e.g. .agents/skills/create-spec-doc/resources/spec_template.md).
- **Filename Convention:**
  - Filename matches the `context_id` exactly in **uppercase**: `<CONTEXT_ID>.md`
  - Examples:
    - `docs/product/specs/dsn/DSN-CANVAS.md`
    - `docs/product/specs/dsn/DSN-INSPECTOR.md`
    - `docs/product/specs/fw/FW-AUDIO-EMITTER.md`
    - `docs/product/specs/fw/FW-SCENE-RUNTIME.md`
    - docs/product/specs/game/GAME-MANOR-PUZZLE.md
- **ContextID Definition & Rules:**
  - Format: Uppercase, alphanumeric with hyphens (e.g. `DSN-CANVAS`, `FW-AUDIO-EMITTER`).
  - Mandatory Domain Prefix:
    - `DSN-` for Scene Designer contexts.
    - `FW-` for Framework/Runtime contexts.
  - Suffix / Domain: Concise domain identifier (e.g. `CANVAS`, `INSPECTOR`, `AUDIO-EMITTER`).
  - Strict Scope Rule: All Features inside the same specification document MUST use the exact same `context_id` declared in the document frontmatter and filename (e.g. all features in `DSN-CANVAS.md` start with `F-DSN-CANVAS-001`).
- **Frontmatter:**
  ```yaml
  id: SPEC-<CONTEXT_ID>
  context_id: <CONTEXT_ID>
  title: <Context Specification Title>
  status: DRAFT | ACTIVE | DEPRECATED
  last_updated: YYYY-MM-DD
  tags: [specification, <domain>]
  ```
- **Context Section:**
  - Scope and boundary definition (what belongs here, what does not).
  - Optional narrative framing: **User Story** (user-facing workflow: "As a designer, I want...") or **System Story** (internal engine/framework mechanism: "As the scene engine, when transitioning...").
- **Feature Hierarchy & Visual Representation:**
  - **Feature Representation (Section / Chapter):** Each feature is represented as a distinct Markdown heading (e.g. `### F-<ContextID>-<Seq:000>: <Title>`).
    - **Header Metadata / Badges:** Status (`DRAFT` | `DEFINED` | `IMPLEMENTED`), Tested (`true` | `false`).
    - **Description:** Concise specification (max 3–4 sentences).
    - **Direct References:** Explicit links to items in the document's References section (e.g. `References: [Mockup Canvas Guides](#ref-mockup-01), [ADR-042](../../architecture/adr/ADR-042-*.md)`).
  - **Constraints Representation (Table under the Feature):**
    - Rendered as a clean Markdown table directly underneath the Feature description:
      | Constraint ID | Description | Status | Tested |
      | :--- | :--- | :--- | :--- |
      | `<FeatureID>-C-001` | Precise constraint statement (max 3 sentences). | `DEFINED` | `false` |
      | `<FeatureID>-C-002` | Precise constraint statement (max 3 sentences). | `IMPLEMENTED` | `true` |
    - *Independence Principle:* A feature can be `IMPLEMENTED` even if some constraints remain `DRAFT` or `DEFINED` (constraints can evolve and be appended over time).
- **References Section:**
  - Anchored section at the end of the document (e.g. `# References` with sub-anchors like `### Ref: REF-CANVAS-01`).
  - Architecture diagrams (Mermaid, embedded SVG).
  - UI mockups / screenshots.
  - Linked ADRs and external documents.

### 1.2 Engineering Guidelines & Tooling
- Define new engineering guideline rules (e.g. `DOC-SPC-001`: Specification Document Structure, `DOC-SPC-002`: Feature and Constraint ID Formatting).
- Create compliance test `tests/compliance/test_specification_documents.py` to validate:
  - Document frontmatter contains `id` and `context_id` matching file naming.
  - All Features in a document share the identical `context_id` as declared in frontmatter.
  - Feature & constraint ID formatting and uniqueness (strictly ascending IDs, but numbering gaps are allowed to prevent brittle renumbering on deletions/retirements).
  - Status values restricted to `DRAFT`, `DEFINED`, `IMPLEMENTED`, `RETIRED`.
  - Constraints table is optional: a Feature can exist without constraints if clear on its own.
  - Status/Tested integrity: If status is IMPLEMENTED, then `tested` MUST be `true` (and at least one matching @pytest.mark.feature / @pytest.mark.constraint must exist in `tests/`). DRAFT and DEFINED items with `tested: false` are ignored.
  - Feature direct references resolve to valid anchors in the References section or project paths.
  - Quality guideline: Focus on concise, fluff-free technical descriptions rather than rigid automated sentence counting.

---

## Epic 2: Specification Process (`SpecSession` Lifecycle & Skills)

### 2.1 Directory Structure & Lifecycle
- Directory structure:
  - `docs/engineering/specs/planned/`
  - `docs/engineering/specs/active/`
  - `docs/engineering/specs/archive/`
- SpecSession document format: `SPEC-SESSION-<Seq:000>-<slug>.md`
  - **Frontmatter:** `id`, `session_id`, `status` (`PLANNED`, `ACTIVE`, `COMPLETED`), `created_at`, `conversation_ids`, `execution_logs_archive`.
  - **Section I: Context:** Scope and objectives of the specification session.
  - **Section II: Requirements & Features Delta:**
    - Created Features/Constraints.
    - Modified Features/Constraints.
    - Retired / Deprecated Features/Constraints.
  - **Section III: Decisions & Architectural Alignment:**
    - Key design decisions made during the session.
    - References to new or updated ADRs.
    - Impact on existing guidelines or domain rules.
  - **Section IV: Affected Specification Documents:** List of target spec files modified.

### 2.2 Dedicated Agent Skills (Lean 3-Skill Toolset)
- **`create-spec-doc`:**
  - Scaffolds a new specification document under `docs/product/specs/dsn/` or `docs/product/specs/fw/` using the standardized template and valid uppercase ContextID.
  - Can optionally initialize a planned `SPEC-SESSION-*.md` under `docs/engineering/specs/planned/` when starting a larger conceptual session.
- **`review-spec`:**
  - Interactive refinement & alignment skill (analogous to `review-task` / `grill-with-docs`).
  - Evaluates specification completeness, challenges edge cases, verifies Ubiquitous Language against `docs/domain/glossary.md`, checks for concise formulation, and validates constraint tables before features move to `DEFINED`.
- **`finalize-spec-session`:**
  - Verifies that all affected spec docs pass compliance validation.
  - Archives conversation logs to `SPEC-SESSION-<Seq>-logs.zip`.
  - Updates frontmatter with archive link and timestamps.
  - Moves the session document to `docs/engineering/specs/archive/`.
  - Git commit & optional push.

### 2.3 Specification Adjustments in Implementation Tasks
- **In-Task Specification Refinement:**
  - While major spec creations and overhauls occur within a dedicated `SpecSession`, ordinary implementation tasks (e.g. during `review-task` or implementation) are explicitly permitted to refine or clarify existing Features/Constraints or append new Constraints in `docs/product/specs/`.
  - Traceability: When a task modifies a spec document outside a `SpecSession`, the changes must be logged in Section II (HOW) of the active Task document with rationale and exact references.

### 2.4 Task Dashboard Integration
- **Task Dashboard Visibility:**
  - Evaluate extending the Task Dashboard / Task Reporting scripts (e.g. `scripts/generate_task_dashboard.py` or similar tooling) to include a distinct section for `SpecSessions` (Planned, Active, Archived).
  - Note: SpecSessions do not track code implementation metrics (like test count delta or coverage diffs), but listing them alongside implementation tasks gives full visibility into ongoing specification work.

---

## Epic 3: Automated Test Marking & Traceability Verification

### 3.1 Test Marking Standard
- Introduce standard Pytest markers in `pyproject.toml`:
  - `feature(id)`: Marks a test as verifying a specific feature ID (e.g. `@pytest.mark.feature("F-CANVAS-001")`).
  - `constraint(id)`: Marks a test as verifying a specific constraint ID (e.g. `@pytest.mark.constraint("F-CANVAS-001-C-001")`).
- Multi-marker support: Tests may cover multiple constraints or features.

### 3.3 Specification Content Hashing & Passive Staleness Audit
- **Content Hashing Algorithm:**
  - Standardized normalization: lowercased, collapse whitespace, strip punctuation.
  - 5-character suffix from SHA-256: `hashlib.sha256(cleaned_text.encode("utf-8")).hexdigest()[:5]`.
- **Specification Document Integration:**
  - Features receive a `- **Hash:** <hash>` attribute in their header block.
  - Constraints table receives a dedicated `Hash` column:
    | Constraint ID | Description | Hash | Status | Tested |
    | :--- | :--- | :--- | :--- | :--- |
    | `F-DSN-CANVAS-001-C-001` | [Precise constraint description] | `7a1f2` | `IMPLEMENTED` | `true` |
- **Test Marker Hash Signature:**
  - Automated tests pin the version they verified: `@pytest.mark.constraint("F-DSN-CANVAS-001-C-001", hash="7a1f2")`.
- **Compliance Enforcement (Integrity Gate):**
  - Compliance check in `test_specification_documents.py` validates that the hash printed in markdown strictly matches the normalized description text.
- **Passive Staleness Audit (During Task Planning & Review):**
  - Tooling script `scripts/check_spec_drift.py` compares hashes pinned in test markers against current spec hashes.
  - Integrated into `create-task` and `review-task`: if stale tests exist, the agent reports the drift and uses `ask_question` to ask the user whether adapting those tests should be included in the task scope.

### 3.4 Spec-Session Targeted Compliance Marker (`spec_compliance`)
- **Fast Lightweight QA Gate for Specifications:**
  - Introduce `@pytest.mark.spec_compliance` for tests validating specification documents, frontmatter, and markdown integrity.
  - Avoid running heavy engine/gameplay test suites (~70s) during pure specification work.
  - Pinned tests:
    - `tests/compliance/document/test_specification_documents.py` (including the new hash-matching check)
    - `tests/compliance/document/test_docs_frontmatter_compliance.py`
    - `tests/compliance/document/test_language_policy.py`
  - Integrated into `finalize_spec_session.py`: executes `poetry run pytest -m spec_compliance` for an instantaneous (<2s) verification gate.

---

## Epic 4: Migration & Framework Integration

### 4.1 Migration of Existing Requirements & E2E Use Cases
- Audit existing documents under `docs/product/requirements/` (e.g. `REQ-DSN1-*.md` through `REQ-DSN4-*.md`) and `docs/product/usecases/` (e.g. `UC-DSN-001-*`).
- Partition legacy requirements and use cases by coherent context domains into new spec docs in `docs/product/specs/dsn/`:
  - `DSN-SHELL`: Window shell, docks, Menu bar and Toolbar action dispatch.
  - `DSN-CANVAS`: Canvas viewport, layer visibility, guides, selection handles, interaction tools.
  - `DSN-COMMAND-UNDO`: Undo/Redo stack integration, atomic action batching, dirty state management.
  - `DSN-INSPECTOR`: Property panels (Drawing, Hotspot, Walkbox, Movement), two-tier inputs, bidirectional sync.
  - `DSN-HIERARCHY`: Scene hierarchy tree view, node selection synchronization, reordering.
  - `DSN-PREVIEW-RUNNER`: Subprocess game preview launch, configuration model, run/debug dialog.
  - `DSN-PROJECT-IO`: Project workspace resolution, custom YAML formatting, flow sequences, dirty tracking.
- Clarify use case integration: Determine whether E2E Use Cases remain separate action-state DSL documents linked in the spec's References/Context, or whether they integrate into the spec's Context section as Narrative User Stories.
- Translate existing acceptance criteria and technical rules into Features (`F-<ContextID>-<Seq>`) and Constraints (`<FeatureID>-C-<Seq>`) with computed content hashes.
- Deprecate and remove legacy requirement documents once migrated.

### 4.2 Retroactive Test Marking
- Identify existing unit, functional, and E2E tests for migrated features.
- Add `@pytest.mark.feature(...)` and `@pytest.mark.constraint(...)` decorators to established tests to validate `tested: true`.

### 4.3 Automated Specification Overview & Dependency Diagram Generation
- Implement an automated generator script (e.g. `scripts/generate_spec_overview.py`) that parses frontmatter, `context_id`, and `related_specs` from all specification markdown documents under `docs/product/specs/`.
- Generate `docs/product/specs/specs_overview.md` with:
  - Summary table of all specifications across domains (`dsn`, `fw`, `game`) with status and feature counts.
  - Embedded Mermaid dependency/relationship graph visualizing context boundaries and cross-specification links.
- Integrate the overview generator into the pre-flight checks and `finalize_spec_session.py`.

### 4.4 ASE Framework & Agent Orientation Integration
- Update `.agents/AGENTS.md`:
  - Add `docs/product/specs/` and `docs/engineering/specs/` to Hierarchy of Truth and Directory Mapping.
  - Document the SpecSession workflow alongside the Task workflow.
  - Define rules for feature and constraint evolution.
- Update `init-session` skill:
  - Display active and planned SpecSessions during onboarding alongside implementation tasks.
- Update `module_map.md` and related architecture documentation.

---

## Implementation Work Packages (Execution Order)

1. [x] **WP-1 (Spec Document Standard & Guideline):**
   - [x] Create template under `.agents/skills/create-spec-doc/resources/spec_template.md`.
   - [x] Create domain subdirectories: `docs/product/specs/dsn/`, `docs/product/specs/fw/`, `docs/product/specs/game/`.
   - [x] Add engineering guideline `docs/engineering/guidelines/document/specification_guideline.md` (`DOC-SPC-001`, `DOC-SPC-002`, `DOC-SPC-003`).
   - [x] Implement compliance test `tests/compliance/document/test_specification_documents.py`.
2. [x] **WP-2 (Traceability Markers & Tested-Flag Verification):**
   - [x] Register pytest markers `feature` and `constraint` in `pyproject.toml`.
   - [x] Implement compliance check verifying `tested: true` matches marked tests (`test_tested_items_have_matching_pytest_markers`).
3. [x] **WP-3 (SpecSession Lifecycle & Skills):**
   - [x] Create directories `docs/engineering/specs/{planned,active,archive}`.
   - [x] Implement lean skill set:
     - [x] `create-spec-doc` (`.agents/skills/create-spec-doc/SKILL.md`)
     - [x] `review-spec` (`.agents/skills/review-spec/SKILL.md`)
     - [x] `finalize-spec-session` (`.agents/skills/finalize-spec-session/SKILL.md`)
     - [x] `finalize_spec_session.py` automated script (`.agents/skills/finalize-spec-session/scripts/finalize_spec_session.py`)
     - [x] Unit test suite `tests/skills/test_finalize_spec_session.py`.
4. [x] **WP-4 (Framework & Orientation Integration):**
   - [x] Update `.agents/AGENTS.md` (Directory Mapping with `docs/product/specs/` and `docs/engineering/specs/`).
   - [x] Update `init-session` skill with Step 2b for Specs & SpecSessions.
5. [x] **WP-5 (Specification Content Hashing, Staleness Audit & Spec Compliance Gate):**
   - [x] Define standardized text normalization and 5-char hash helper function.
   - [x] Update `spec_template.md` and `specification_guideline.md` with Hash column/property.
   - [x] Implement compliance check in `test_spec_feature_hashes.py` verifying markdown hashes match text.
   - [x] Register `@pytest.mark.spec_compliance` in `pyproject.toml` and decorate all spec-related compliance tests.
   - [x] Update `finalize_spec_session.py` to run targeted `pytest -m spec_compliance` (<2s QA gate).
   - [x] Create `scripts/check_spec_drift.py` to detect differences between spec hashes and test marker hashes.
   - [x] Integrate drift check into `create-task` and `review-task` skills with interactive user question.
6. [x] **WP-6 (Designer Context Boundaries & Specification Scaffolding):**
   - [x] Refine `spec_template.md` and `specification_guideline.md` to include `related_specs` frontmatter/context and boundary demarcation (`In Scope`, `Out of Scope`).
   - [x] Define the relation/integration model between E2E Use Cases (`docs/product/usecases/`) and Specifications (DSL-driven workflow tests vs. atomic feature/constraint contracts).
   - [x] Scaffold the 7 Scene Designer specification files under `docs/product/specs/dsn/` with clean frontmatter, scopes, out-of-scope boundaries, and mutual links:
     - `DSN-SHELL.md`
     - `DSN-CANVAS.md`
     - `DSN-COMMAND-UNDO.md`
     - `DSN-INSPECTOR.md`
     - `DSN-HIERARCHY.md`
     - `DSN-PREVIEW-RUNNER.md`
     - `DSN-PROJECT-IO.md`
   - [x] Implement `scripts/generate_spec_overview.py` to generate `docs/product/specs/README.md` and domain overviews (e.g. `docs/product/specs/dsn/README.md`) with Mermaid diagrams.
7. [x] **WP-7 (Scene Designer Specification Migration & PRD Realignment):**
   - [x] **7.1: PRD Realignment & Architecture Decoupling (Completed in TASK-202):**
     - Refactor `docs/product/prd/scene-editor.md` to strictly represent the Stakeholder / User / Product Manager perspective (Vision, user personas, high-level capabilities, value roadmap).
     - Remove low-level code implementation details (e.g. concrete PySide6 package trees like `src/pacdesigner/app`, class lists, internal dispatch plumbing).
     - Cross-reference `docs/product/architecture/subsystems/scene_designer.md` and `ADR-009` as the authoritative architectural blueprints.
     - Validate that `scene_designer.md` comprehensively documents all current architectural patterns (7 subpackages, Qt signals, `DocumentContext`, `QUndoStack`, coordinate inversion, and canvas tool architecture).
   - [x] **7.2: Specification Migration Group A — Shell & Project I/O (Completed in SPEC-SESSION-001) (DSN-SHELL, DSN-PROJECT-IO, DSN-PREVIEW-RUNNER):**
     - [x] Migrate Phase 1 & 2 requirements from `REQ-DSN1` (Window Layout, Toolbar, Scene Selector) and `REQ-DSN2` (Subprocess Preview Launcher, Play Button, Temp Overrides).
     - [x] Map existing capabilities to `IMPLEMENTED` features (`F-*`) and constraints (`*-C-*`) with calculated content hashes.
     - [x] Map planned capabilities (e.g. recent files menu, state injection presets) to `DEFINED` features/constraints (`tested: false`).
     - [x] Link related E2E use cases and ADRs in the `Context` and `References` sections.
     - [x] Validate via `poetry run pytest -m spec_compliance` and update spec overview.
    - [x] **7.3: Specification Migration Group B — Canvas & Command History (Completed in SPEC-SESSION-002) (DSN-CANVAS, DSN-COMMAND-UNDO):**
      - [x] Migrate Phase 1 & 3 requirements from `REQ-DSN1` (Walkbox / Hotspot manipulation, 1:1 inverted coordinate mapping, zoom/pan navigation) and `REQ-DSN3` (`QUndoStack`, atomic batching, static/stationary drawables, trajectory gizmos).
      - [x] Incorporate upcoming planned requirements from `notes.txt` and `TASK-198` (3-tier guide visibility modes: off / neutral / editable, multi-walkbox visual aids) as `DEFINED` features/constraints (`tested: false`).
      - [x] Map established behavior to `DEFINED` features/constraints (`tested: false`) with calculated content hashes.
      - [x] Link `UC-DSN-001` (multi-vertex drag undo) in `DSN-COMMAND-UNDO.md` context references.
      - [x] Validate via `poetry run pytest -m spec_compliance` and update spec overview.
   - [x] **7.4: Specification Migration Group C — Hierarchy & Property Inspectors (Completed in SPEC-SESSION-003) (`DSN-HIERARCHY`, `DSN-INSPECTOR`):**
     - [x] Migrate requirements from `REQ-DSN1` (SceneTreeModel, QTreeView, selection synchronization) and `REQ-DSN3` (Drawing inspector, Hotspot inspector, Walkbox inspector, Movement gizmo properties, two-tier input spinners).
     - [x] Map planned capabilities (e.g. tree drag-and-drop reordering, individual entity canvas visibility toggles) to `DEFINED` features/constraints (`tested: false`).
     - [x] Map established behavior to `DEFINED` features/constraints (`tested: false`) with calculated content hashes.
     - [x] Validate via `poetry run pytest -m spec_compliance` and update spec overview.
   - [x] **7.5: Retroactive Test Traceability Marking (Completed in TASK-203):**
     - [x] Audit existing unit, functional, and E2E tests under `tests/functional/pacdesigner/` and `tests/functional/e2e/pacdesigner/`.
     - [x] Decorate test functions with `@pytest.mark.feature(..., hash=...)` and `@pytest.mark.constraint(..., hash=...)`.
     - [x] Execute compliance rule `test_tested_items_have_matching_pytest_markers` to verify that 100% of items marked `tested: true` have matching verified test markers.
   - [x] **7.6: Legacy Requirement Deprecation & Deletion:**
     - [x] Delete `docs/product/requirements/REQ-DSN1-scene-designer-phase1.md` through `REQ-DSN4-scene-designer-phase4.md` as all requirements and test traceability are 100% captured under `docs/product/specs/dsn/`.
     - [x] Update referencing documents (`scene_designer.md`, `TASK-198`) to link directly to context specifications.
8. [x] **WP-8 (ASE Specification User Guide & How-To):**
   - [x] Provision dedicated `docs/ase/` guide directory for ASE methodology workflows and user manuals.
   - [x] Author comprehensive user guideline (`docs/ase/spec_session_workflow_guide.md`) detailing:
     - End-to-end SpecSession lifecycle (Planned -> Active -> Archive).
     - Specialized skills: `create-spec-doc`, `review-spec`, `finalize-spec-session`.
     - Lightweight QA gate with `@pytest.mark.spec_compliance`.
     - Hash-based change detection, drift audits, and interplay with task planning (`create-task`, `review-task`, `implement-task`).


---

## Notes & Informal Ideas

> The following ideas, user input, and discussion points are preserved for reference:
>
> - **Context Description Flexibility:**
>   - A specification document context does not have to be pure descriptive text.
>   - It can be framed as a **UserStory** (for user-facing tools like Scene Designer: "As a designer, I want...") or a **SystemStory** (for framework/runtime mechanics: "As the scene engine, when transitioning...").
> - **ContextID Scope & Granularity:**
>   - Recommended 1 to 2 tiers (e.g. `CANVAS` or `DSN-CANVAS`).
>   - Strictly single ContextID per document: every Feature within the document must inherit and match this exact ContextID.
> - **Feature & Constraint Layout:**
>   - Features as chapters/sections (`### F-<ContextID>-<Seq>`) with direct reference links.
>   - Constraints as a markdown table directly underneath the Feature description for crisp scannability.
> - **Specification Updates in Regular Tasks:**
>   - While new specs or major overhauls use `SpecSession`, regular implementation tasks (e.g. in `review-task` or during implementation) are allowed to refine existing Features or add Constraints directly, logging changes in Section II (HOW).
> - **Task Dashboard Inclusion:**
>   - Open question / idea: Display SpecSessions (Planned, Active, Archived) at the bottom or in a dedicated section of the Task Dashboard, even without code/test metrics, to maintain high-level visibility.
> - **Incremental Constraints Lifecycle:**
>   - Features can be marked `IMPLEMENTED` as soon as their core functionality works and is tested, even if secondary constraints are still `DEFINED` or `DRAFT`.
>   - Constraints can be incrementally added in future SpecSessions without resetting the feature status.
> - **Visual Reference Section:**
>   - Keep diagram/mockup links in a dedicated anchor section at the end of the spec doc so features focus on concise, verifiable text while visual aids provide reference.
> - **Specification Content Hashing & Passive Staleness Audit:**
>   - Each Feature and Constraint contains a 5-char hash derived from cleaned/normalized text (`sha256(normalized_text)[:5]`).
>   - Compliance tests strictly verify that the hash in the markdown document matches the text.
>   - Tests record the verified hash in `@pytest.mark.constraint(..., hash="...")`.
>   - Instead of breaking automated CI with hard blockers, `create-task` and `review-task` proactively detect stale hashes between tests and specs, interactively asking the user via `ask_question` whether adapting those tests should be included in the task scope.
> - **Deprecation Strategy:**
>   - Do not rush deletion of `docs/product/requirements/`. Run both in parallel during the migration phase, marking old requirement files as superseded once their corresponding spec docs are active.
