---
name: finalize-task
description: Use this skill to archive a completed task. This skill executes the deterministic archiving script to zip the raw conversation logs, update task metadata, change status to COMPLETED, move the task file to archive/, commit, push, and optionally merge into main. Use this skill when all QA checks pass and the task is ready to be closed.
---

# Finalize Task Skill

This skill automates the archiving and closing of a task to guarantee deterministic and consistent long-term traceability.

---

## 1. Prerequisites & Mandatory Retrospective Synthesis

Before running the finalization script, complete the following steps in sequence:

1. **Verify Quality Gate & Deterministic Archive Gate (`HRN-TSK-001`):**
   - The task is in status `VALIDATING` or `READY_TO_IMPLEMENT`.
   - All QA checks in Section III (QA Gate) have passed (`poetry run python run_qa.py`).
   - `finalize_task.py` enforces `tools.task_governance.validator --stage archive` (per `docs/engineering/harness/task_workflows.md`) as a hard pre-archive gate, including verifying the deterministic `build/qa_last_run.json` stamp (`mode == "full"`, `passed == true`, and no non-task code changes since `git_head`), plus all Common Invariants and type-specific proofs (`BUG_FIX` `WP1` + reproduction checkbox; `FEATURE_IMPLEMENTATION` all Spec Matrix rows `[x]` + subagent audit checkbox + `0` spec drift; `REFACTORING` behavior-preservation + subagent audit checkboxes; `HARNESS_OPTIMIZATION` verification + subagent audit checkboxes).
   - The working tree contains no unrelated uncommitted changes.

2. **Mandatory Retrospective Synthesis & Lessons Learned Review (Non-Negotiable):**
   - Run the efficiency analysis for the active conversation or task:
     ```bash
     python .agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py --task TASK-[ID]
     ```
   - Evaluate friction points from the current session (e.g. repeated file inspections, test retries, orientation overhead, or shell issues).
   - Update `docs/engineering/lessons_learned.md`:
     - If an existing entry explains the friction, increment its counter:
       ```bash
       poetry run python .agents/skills/manage-lessons-learned/scripts/manage_lessons.py increment LL-[CAT]-[NUM] TASK-[ID]
       ```
     - If an actionable new pitfall or architectural pattern emerged, add a new entry to `docs/engineering/lessons_learned.md`.
     - If the task completed smoothly with zero friction or new learnings, explicitly record the audit:
       ```bash
       poetry run python .agents/skills/manage-lessons-learned/scripts/manage_lessons.py audit TASK-[ID]
       ```
   - Record the concrete, actionable findings under **Section IV.4 (Actionable Lessons Learned for Repository)** in the active task document. `finalize_task.py` will automatically preserve these custom bullet points when computing quantitative metrics.
   - *Note: `finalize_task.py` enforces a hard quality gate; if `lessons_learned.md` was not updated or audited for `TASK-[ID]`, finalization will fail.*

---

## 2. Archiving Command

Execute the dedicated finalization script from the repository root:

### Standard Finalization (Commit, Push & Merge into Main by Default)
```bash
poetry run python .agents/skills/finalize-task/scripts/finalize_task.py TASK-[ID]
```
*(Example: `poetry run python .agents/skills/finalize-task/scripts/finalize_task.py TASK-101`)*

### Branch-Only Finalization (Without Merging into Main)
```bash
poetry run python .agents/skills/finalize-task/scripts/finalize_task.py TASK-[ID] --no-merge
```

---

## 3. What the Script Automates Atomically
 
0. **Commit Implementation Artifacts (Pre-Archive Step):**
   - Scans the working tree for uncommitted implementation files (source code, tests, configs, documentation).
   - If uncommitted changes exist, stages them (excluding the task file itself) and creates an atomic Conventional Commit (`feat: <Title>`, `fix: <Title>`, etc.).
1. **Compress Session Logs:**
   - Reads `conversation_id` from the task document.
   - Compresses `.system_generated/logs/` (`transcript.jsonl`, `transcript_full.jsonl`) into `docs/engineering/tasks/archive/TASK-[ID]-logs.zip`.
2. **Update Task Metadata:**
   - Changes `status` in frontmatter and markdown body to `COMPLETED`.
   - Links `TASK-[ID]-logs.zip` in the metadata section.
3. **Move Document to Archive:**
   - Moves the markdown file from `docs/engineering/tasks/active/` or `planned/` to `docs/engineering/tasks/archive/`.
4. **Update Efficiency Index, Growth Table & Interactive Dashboard:**
   - Parses the newly generated archive zip to extract all efficiency and churn metrics.
   - Measures the codebase snapshot (`src/` and `tests/functional/`).
   - Atomically records the entry into `docs/engineering/reports/task_efficiency_index.json`, updates `task_efficiency_table.md`, and generates `task_efficiency_dashboard.html`.
5. **Git Commit & Push (Archive Step):**
   - Stages the archived markdown file, the zip archive, and the updated efficiency reports (index JSON, table MD, and dashboard HTML).
   - Commits with message `docs(tasks): archive TASK-[ID] with session logs`.
   - Pushes the feature branch to `origin`.
6. **Git Merge into Main (`--merge` flag):**
   - Switches to `main`, pulls latest changes, merges feature branch (`--no-ff`), and pushes `main` to `origin`.
