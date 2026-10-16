---
name: finalize-preparation-task
description: Finalize the task preparation phase (creation, elaboration, review). Archives the preparation conversation logs to TASK-XXX-preparation-logs.zip, records the Preparation Conversation ID and archive link in the task metadata, and leaves the task ready for implementation.
---

# Finalize Preparation Task Skill

This skill marks the completion of Phase 1 (Preparation: Task Creation, Elaboration, and Review). It captures and archives the preparation session logs to guarantee complete traceability of design decisions, requirement clarifications, and review discussions.

---

## 1. When to Use
Trigger this skill when:
- The task design and review in Section I (WHAT) are complete and the task is approved.
- The preparation session is ending (either before closing the session or handing over to implementation).
- The user asks to "finalize preparation", "archive preparation logs", or "wrap up task planning".

---

## 2. Command Execution
Execute the dedicated preparation finalization script from the repository root:

```powershell
poetry run python .agents/skills/finalize-preparation-task/scripts/finalize_preparation.py TASK-[ID]
```

*(Example: `poetry run python .agents/skills/finalize-preparation-task/scripts/finalize_preparation.py TASK-197`)*

### Optional Flags:
- `--conversation-id <ID>`: Explicitly provide the preparation conversation ID if not already recorded in the task metadata.

---

## 3. What the Script Automates Atomically
1. **Locate Task File:** Finds the target task in `docs/engineering/tasks/planned/` or `docs/engineering/tasks/active/`.
2. **Resolve Conversation ID:** Reads `Preparation Conversation ID:` from the task document, or uses the `--conversation-id` argument / active session ID.
3. **Compress Preparation Logs:**
   - Finds `.system_generated/logs/` for the conversation ID.
   - Compresses `transcript.jsonl` and `transcript_full.jsonl` into `docs/engineering/tasks/archive/TASK-[ID]-preparation-logs.zip`.
4. **Update Task Metadata:**
   - Populates `Preparation Conversation ID: <ID>`.
   - Updates `Preparation Logs:` to `[TASK-[ID]-preparation-logs.zip](./TASK-[ID]-preparation-logs.zip)`.
5. **Git Staging & Commit:**
   - Stages the task file and the generated `TASK-[ID]-preparation-logs.zip`.
   - Commits with message: `docs(tasks): finalize preparation phase for TASK-[ID]`.
