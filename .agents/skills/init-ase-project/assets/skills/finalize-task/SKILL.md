---
name: finalize-task
description: Use this skill to archive a completed task. This skill guides the agent to zip the raw conversation log folder, update the task metadata, change status to COMPLETED, and move the task markdown file and zipped logs to the archive folder. Use this skill when all QA checks pass and the task is ready to be closed.
---

# Finalize Task Skill

This skill automates the archiving and closing of a task to guarantee long-term traceability.

## Prerequisites
- The task **must** be in status `VALIDATING`.
- All checkboxes in Section III (QA) must be checked.
- Section III.3 (Test & Verification Output) must contain the actual terminal output of successful test runs (not the placeholder).

If any of these conditions are not met, do not proceed — inform the user and suggest running the `implement-task` skill to complete verification first.

## Archiving Procedure

### 1. Compress Session Logs
- Locate the current conversation directory containing the `transcript.jsonl` using the **Conversation ID** from the task metadata.
- Compress the log folder into a zip file named: `TASK-[ID]-logs.zip` (e.g. `TASK-002-logs.zip`).
- Place the zip file into the archive folder: `doc/engineering/tasks/archive/`.

### 2. Update Task File Metadata
- Set the `Status` in the task metadata block to `COMPLETED`.
- Update the `Execution Logs Archive` link in the metadata section to point relatively to the created zip file (e.g. `./TASK-[ID]-logs.zip`).

### 3. Archive the Task Document
- Move the task markdown file from `doc/engineering/tasks/planned/TASK-[ID]-[slug].md` to the archive directory: `doc/engineering/tasks/archive/TASK-[ID]-[slug].md`.

### 4. Commit to Git
- Stage and commit both the archived task markdown file and the zipped logs together with a descriptive commit message (e.g. `docs(tasks): archive TASK-[ID] [slug] with session logs`).
