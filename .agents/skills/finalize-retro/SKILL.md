---
name: finalize-retro
description: Finalize the task retrospective phase. Archives the retrospective conversation logs to TASK-XXX-retro-logs.zip, records the Retrospective Conversation ID and retro archive link in the archived task metadata, and commits changes.
---

# Finalize Retro Skill

This skill marks the completion of Phase 3 (Retrospective). It records the retrospective session ID in the archived task document and archives the retro conversation logs as `TASK-XXX-retro-logs.zip`.

---

## 1. When to Use
Trigger this skill when:
- The retrospective synthesis (`retro-task`) has concluded.
- Any agreed updates to `docs/engineering/lessons_learned.md` have been applied.
- The retrospective session is being finalized.

---

## 2. Command Execution
Execute the dedicated retro finalization script from the repository root:

```powershell
poetry run python .agents/skills/finalize-retro/scripts/finalize_retro.py TASK-[ID]
```

*(Example: `poetry run python .agents/skills/finalize-retro/scripts/finalize_retro.py TASK-195`)*

### Optional Flags:
- `--conversation-id <ID>`: Explicitly provide the retrospective conversation ID if not detected automatically.
- `--no-commit`: Do not commit changes to git.

---

## 3. What the Script Automates Atomically
1. **Locate Archived Task File:** Finds `TASK-[ID]-*.md` under `docs/engineering/tasks/archive/`.
2. **Resolve Retrospective Conversation ID:** Reads the active conversation ID or accepts `--conversation-id`.
3. **Compress Retrospective Logs:**
   - Finds `.system_generated/logs/` for the conversation ID.
   - Compresses logs into `docs/engineering/tasks/archive/TASK-[ID]-retro-logs.zip`.
4. **Update Archived Task Metadata:**
   - Updates `Retrospective Conversation ID: <ID>`.
   - Updates `Retrospective Logs:` to `[TASK-[ID]-retro-logs.zip](./TASK-[ID]-retro-logs.zip)`.
5. **Git Staging & Commit:**
   - Stages the archived task file, `TASK-[ID]-retro-logs.zip`, and any modified `docs/engineering/lessons_learned.md`.
   - Commits with message: `docs(tasks): finalize retrospective phase for TASK-[ID]`.
