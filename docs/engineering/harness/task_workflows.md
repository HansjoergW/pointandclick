---
id: HRN-TSK-001
title: Type-Specific Task Workflows and Compliance Gates
type: general
status: active
description: Canonical specification of ASE task types, Common Invariants, 6-Dimension Lifecycle Matrix, and exact machine-parseable contracts for deterministic task governance.
tags: [harness, task-workflow, governance, compliance, lifecycle]
---

# Type-Specific Task Workflows & Compliance Gates

This document is the **Single Source of Truth** for how ASE tasks are created, reviewed, implemented, verified, audited, and archived across all `task_type` categories.

- **Human & Agent Contract:** Defines the 6-Dimension Matrix and phase-specific expectations.
- **Deterministic Enforcement:** Implemented by `tools/ase_compliance/` (`DOC-TSK-001` & `DOC-SPC-002` backed by `tools/ase_compliance/governance/`), invoked via `poetry run python -m tools.ase_compliance check --stage <draft|ready|qa|archive>` by `run_qa.py`, `review-task`, and `finalize_task.py`.
- **Scaffolding:** Implemented by `.agents/skills/create-task/scripts/create_task.py`, composing a shared base template + type-specific overlays.
- **Lifecycle Skills:** `create-task`, `review-task`, `implement-task`, `retro-task`, and `finalize-task` reference this document and define only phase-specific flows (no duplicated matrix).

---

## 1. Supported `task_type` Taxonomy

Every task file under `docs/engineering/tasks/` MUST declare one of the following values in YAML frontmatter (`task_type:`):

| `task_type` | Intended Scope |
| :--- | :--- |
| `FEATURE_IMPLEMENTATION` | New or updated user-facing product functionality defined via Specification documents under `docs/product/specs/` (**Spec-First mandatory**). |
| `BUG_FIX` | Correcting unintended defects or regressions, always starting with a failing reproduction test (`WP1`). |
| `REFACTORING` | Purely structural enhancement of architecture or code without changing observable behavior. |
| `HARNESS_OPTIMIZATION` | Developer tooling, agent skills, prompt constitutions (`AGENTS.md`), compliance rules, or QA/governance scripts. |
| `GENERAL` | Untyped work items that do not fit the 4 specialized categories (e.g., ad-hoc chores, research, standalone docs). |

---

## 2. 3-Tier Phase-Gated Validation Model

Deterministic validation is executed by one shared validator:

```bash
poetry run python -m tools.ase_compliance check --stage <draft|ready|archive> <task_file>
```

| Stage | Trigger Point | Target Location | Enforcement Scope |
| :--- | :--- | :--- | :--- |
| **`draft`** | `run_qa.py` (`TaskWorkflowIntegrityRule` / `MarkdownFrontmatterRule`) | `docs/engineering/tasks/planned/` | Frontmatter schema + 5 top-level sections. Keeps lightweight reminder drafts friction-free. |
| **`ready`** | End of `review-task` (before `READY_TO_IMPLEMENT`) AND `run_qa.py` (`TaskWorkflowIntegrityRule`) | `docs/engineering/tasks/active/` | All `draft` checks + Common & Type-Specific **Section I (WHAT)** contracts. |
| **`archive`** | `finalize_task.py` (hard pre-archive gate) | Task being archived | All `ready` checks + Common & Type-Specific **Section II (HOW)** & **Section III (QA)** completion proofs. |
| **Historical** | `docs/engineering/tasks/archive/` | Existing archived tasks | Exempt from new type-specific structural checks (existing frontmatter rules still apply). |

---

## 3. Common Invariants (Mandatory for ALL `task_type` Values)

Every task—regardless of `task_type`, including `GENERAL`—MUST satisfy these invariants:

### `--stage draft`
1. **Valid YAML Frontmatter:** `id` (`TASK-XXX`), `title`, `type: task`, `status`, and `task_type` in `{BUG_FIX, FEATURE_IMPLEMENTATION, REFACTORING, HARNESS_OPTIMIZATION, GENERAL}`.
2. **Core Structure:** All 5 top-level sections exist verbatim:
   - `## I. WHAT (Definition & Scope)`
   - `## II. HOW (Implementation Log)`
   - `## III. QA (Validation & Quality Gate)`
   - `## IV. Retrospective & Efficiency Analysis`
   - `## V. Post-Implementation & Archiving`

### `--stage ready`
1. All `--stage draft` checks pass.
2. **Goal (`### 1. Goal`):** Non-empty and contains no unreplaced template placeholders (`[Brief description...]`).
3. **Acceptance Criteria (`### 2. Functional & Technical Acceptance Criteria`):** Contains at least 1 concrete checkbox item (`- [ ]` or `- [x]`) and no template placeholders (`Criterion 1`).
4. **Design-Freeze & Module Size Pre-Flight Check (`### 3. Architecture & Design Specification`):**
   - Contains the `Module Size Pre-Flight Check` table populated with real target source & test file paths and exact current LOC counts (no `...`, `src/...`, or `[To be populated...]` placeholders).
   - *Exception:* If a `GENERAL` or `HARNESS_OPTIMIZATION` task modifies zero Python files, a single row explicitly stating `N/A — docs/markdown only` is accepted.

### `--stage archive`
1. All `--stage ready` checks pass.
2. **Acceptance Criteria Completed:** Every checkbox under `### 2. Functional & Technical Acceptance Criteria` is ticked (`- [x]`).
3. **Implementation Logged (`## II. HOW`):** Contains at least 1 ticked implementation item (`- [x]`).
4. **Full QA Gate (`## III. QA` & `build/qa_last_run.json`):**
   - Contains a ticked `- [x]` checkbox referencing `poetry run python run_qa.py`.
   - `### 3. Test & Verification Output` contains non-empty recorded output (not just the template comment).
   - **Deterministic QA Stamp:** `run_qa.py` writes `build/qa_last_run.json` (`{ "mode": "full"|"preflight", "git_head": "<sha>", "content_hash": "<sha256>", "passed": true|false, "timestamp": "..." }`), where `content_hash` is a deterministic SHA-256 digest computed by `tools/ase_compliance/governance/task/qa_hash.py` over all non-exempt repository files (ignoring only `docs/engineering/tasks/`, `build/`, `docs/engineering/lessons_learned.md`, `notes.txt`, and `run_qa.py`-generated index/graph files under `docs/product/architecture/`). `finalize_task.py` (`--stage archive`) verifies that `build/qa_last_run.json` exists with `mode == "full"`, `passed == true`, and `compute_qa_content_hash(repo_root) == content_hash` (so committing already-tested working-tree files does not falsely invalidate the stamp, while any post-QA edit, addition, deletion, or rename of non-exempt files fails `TSK-ARCH-006`).
5. **Lessons Learned Audited:** `docs/engineering/lessons_learned.md` has been updated or explicitly audited for `TASK-XXX` (enforced by `finalize_task.py`).

---

## 4. 6-Dimension Lifecycle Matrix per `task_type`

| Dimension | `BUG_FIX` | `FEATURE_IMPLEMENTATION` (Spec-Driven) | `REFACTORING` | `HARNESS_OPTIMIZATION` | `GENERAL` (Untyped) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Template (Sec I & III)** | **Sec I:** `Bug Reproduction & Root Cause`, `WP1` = failing test.<br>**Sec III:** Reproduction before/after checkbox + Full QA. | **Sec I:** `Spec Traceability Matrix` (`F-*` / `C-*` IDs) + WPs.<br>**Sec III:** Checked-off matrix (`Implemented`, `Tested`, `Spec Synced`) + subagent audit checkbox + `drift == 0` + Full QA. | **Sec I:** `Behavior-Preservation Invariants` + target modules.<br>**Sec III:** Behavior-preservation checkbox + subagent audit checkbox + LOC/complexity check + Full QA. | **Sec I:** `Target Friction / Governance Scope` (`LL-*`, rule, skill, tool).<br>**Sec III:** Skill/rule/script verification checkbox + subagent audit checkbox + Full QA. | **Sec I:** Goal, Acceptance Criteria, WPs.<br>**Sec III:** Full QA Run. |
| **2. Compliance Gate (`--stage draft/ready`)** | `WP1` exists & references a test path; `Bug Reproduction & Root Cause` non-empty. | **Spec-First:** Non-empty `Spec Traceability Matrix` & all referenced `F-*`/`C-*` IDs resolve in `docs/product/specs/`. | `Behavior-Preservation Invariants` non-empty (>= 1 bullet). | `Target Friction / Governance Scope` non-empty. | Common Invariants only. |
| **3. Archive Gate (`--stage archive`)** | `WP1` checked; before/after reproduction checkbox ticked. | All matrix rows `[x]` (`Implemented`, `Tested`, `Spec Synced`); subagent audit checkbox ticked; `DOC-SPC-002` drift == 0. | Behavior-preservation & subagent audit checkboxes ticked. | Skill/rule/script verification & subagent audit checkboxes ticked. | Common Invariants only. |
| **4. Implement Flow (`implement-task`)** | **TDD-first:** Write `WP1` test -> confirm fail -> implement fix in `WP2+` -> confirm pass. | **Spec-driven:** Implement per WP -> write mirrored tests -> sync spec status/markers (`@pytest.mark.spec`) -> independent `research` subagent audit against Spec Matrix. | **Safety-first:** Verify baseline tests pass (add characterization tests if needed) -> AST-first refactor -> independent `research` subagent audit against invariants. | **Rule-first:** Update guideline/compliance test first -> update skill/script -> dry-run/verify -> independent `research` subagent audit against target spec/guideline. | **Standard:** Execute WPs sequentially -> log in Sec II -> run QA. |
| **5. Review Focus (`review-task`)** | Bug clearly reproducible? `WP1` minimal & fast (Unit > Integration > E2E)? + `--stage ready`. | All `F-*`/`C-*` items captured? Test paths mirrored (`CDE-TST-001`)? + `--stage ready`. | Invariants clear? Scope strictly structural (no hidden features)? + `--stage ready`. | Avoids duplicating skills/rules? Checks deterministic? + `--stage ready`. | Goal, ACs, target files clear & bounded? + `--stage ready`. |
| **6. Retro Focus (`retro-task`)** | Why wasn't the bug caught earlier? Missing test coverage or missing guideline? | Was there spec ambiguity or drift? Did estimation match WP breakdown? | Did AST tooling work cleanly, or were there manual friction points? | Did the harness change measurably reduce friction/tokens? | Standard efficiency, hotspot, and tool-usage analysis. |

---

## 5. Exact Machine-Parseable Contracts per `task_type`

`create_task.py` MUST emit these exact headings/tables/checkboxes, and `tools/ase_compliance/` (`DOC-TSK-001`) MUST validate them deterministically.

### 5.1 `FEATURE_IMPLEMENTATION` (Spec-First)
- **Section I.3 Required Block:**
  ```markdown
  #### Spec Traceability Matrix
  | Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
  | :--- | :--- | :--- | :---: | :---: | :---: |
  | `<SPEC-ID>` | Feature / Constraint | <Concise summary> | [ ] | [ ] | [ ] |
  ```
- **Section III Required Checkbox:**
  ```markdown
  - [ ] Independent read-only subagent audit completed against target spec/invariants/guideline
  ```
- **`--stage draft`:** Table may contain placeholder row or be empty.
- **`--stage ready`:** Table MUST contain >= 1 real data row (no `<SPEC-ID>` placeholder), and every `Spec ID` MUST exist in `docs/product/specs/`.
- **`--stage archive`:**
  1. Every row in `#### Spec Traceability Matrix` MUST have `[x]` in `Implemented`, `Tested`, and `Spec Synced`.
  2. The Section III independent subagent audit checkbox MUST be ticked (`- [x]`).
  3. `poetry run python -m tools.ase_compliance check --stage archive --rule DOC-SPC-002 --format json` MUST report `0` drifted items.

### 5.2 `BUG_FIX`
- **Section I.3 Required Block:**
  ```markdown
  #### Bug Reproduction & Root Cause
  - **Observed Behavior:** ...
  - **Expected Behavior:** ...
  - **Root Cause Hypothesis:** ...
  ```
- **Section I.3 Work Package Rule:** `WP1` MUST be dedicated to reproduction tests and reference at least one test path (`tests/...` or `demo_game/tests/...`).
- **Section III Required Checkbox:**
  ```markdown
  - [ ] Reproduction test confirmed failing before fix and passing after fix
  ```
- **`--stage ready`:** `#### Bug Reproduction & Root Cause` non-empty (no bare `...` placeholders) AND `WP1` references a test path.
- **`--stage archive`:** `WP1` checked (`- [x]`) AND the Section III reproduction checkbox is ticked (`- [x]`).

### 5.3 `REFACTORING`
- **Section I.3 Required Block:**
  ```markdown
  #### Behavior-Preservation Invariants
  - ...
  ```
- **Section III Required Checkboxes:**
  ```markdown
  - [ ] Existing test suite passes without relaxed assertions (behavior preserved)
  - [ ] Independent read-only subagent audit completed against target spec/invariants/guideline
  ```
- **`--stage ready`:** `#### Behavior-Preservation Invariants` contains >= 1 non-placeholder bullet.
- **`--stage archive`:** Both Section III checkboxes are ticked (`- [x]`).

### 5.4 `HARNESS_OPTIMIZATION`
- **Section I.3 Required Block:**
  ```markdown
  #### Target Friction / Governance Scope
  - **Source / Trigger:** [LL-XXX / Guideline Rule / Workflow Gap]
  - **Affected Skills / Scripts / Rules:** ...
  ```
- **Section III Required Checkboxes:**
  ```markdown
  - [ ] Modified skill, rule, or governance script verified via test or dry-run
  - [ ] Independent read-only subagent audit completed against target spec/invariants/guideline
  ```
- **`--stage ready`:** `#### Target Friction / Governance Scope` is non-empty and free of placeholders.
- **`--stage archive`:** Both Section III checkboxes are ticked (`- [x]`).

### 5.5 `GENERAL`
- No additional type-specific blocks required beyond the **Common Invariants** (Section 3).

---

## 6. Lifecycle Skill Responsibilities

All 5 lifecycle skills remain single-skill-per-phase and key their behavior off `task_type`:
1. **`create-task`:** Invokes `.agents/skills/create-task/scripts/create_task.py --type <TASK_TYPE> --title "<Title>"` to guarantee exact base + overlay composition.
2. **`review-task`:** Performs all common review gates (Design-Freeze, Layer Boundaries, Module Size Pre-Flight Check, Bi-Directional Test Mirroring), applies the type-specific **Review Focus** (Section 4), and MUST execute `poetry run python -m tools.ase_compliance check --stage ready <task_file>` before transitioning status to `READY_TO_IMPLEMENT`.
3. **`implement-task`:** Follows the type-specific **Implement Flow** (Section 4) and updates Section I/II/III checkboxes as work progresses.
4. **`retro-task`:** Applies the type-specific **Retro Focus** (Section 4) in addition to standard efficiency/hotspot analysis.
5. **`finalize-task`:** Runs `ase_compliance` `--stage archive` validation inside `finalize_task.py` as a hard pre-archive gate before committing, zipping logs, and moving the task to `archive/`.
