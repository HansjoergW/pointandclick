---
name: finalize-task
description: Use this skill to archive a completed task. This skill executes the deterministic archiving script to zip the raw conversation logs, update task metadata, change status to COMPLETED, move the task file to archive/, commit, push, and optionally merge into main. Use this skill when all QA checks pass and the task is ready to be closed.
---

# Finalize Task Skill

This skill automates the archiving and closing of a task to guarantee deterministic and consistent long-term traceability.

---

## 1. Prerequisites

Before running the finalization script, verify that:
- The task is in status `VALIDATING` or `READY_TO_IMPLEMENT`.
- All QA checks in Section III (QA Gate) have passed (`poetry run python run_qa.py`).
- The working tree contains no unrelated uncommitted changes.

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
