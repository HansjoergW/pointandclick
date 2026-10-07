---
name: query-task-history
description: Investigate past task implementations, design decisions, architectural rationale, and historical conversation context. Searches archived/planned/active task markdown files and zipped conversation logs (transcript.jsonl) to reconstruct why a decision was made (by user or agent), what other changes were introduced in a task, or how a feature evolved. Trigger when the user asks "warum haben wir X so gemacht", "wie wurde Y implementiert", "wer hat X entschieden", "was wurde in Task Z noch alles gebaut", "finde heraus warum", "query task history", or "search task logs".
---

# Query Task History & Decision Forensics

This skill enables the agent to investigate past tasks and archived conversation transcripts to answer questions regarding:
1. **Design & Architectural Decisions:** Why something was built a certain way (and whether it was explicitly requested by the user or chosen by the agent).
2. **Feature Scope & Side Effects:** What else was created or changed during a specific task.
3. **Historical Evolution & Context:** How a feature, requirement, or guideline evolved over time across multiple tasks.

---

## 1. Fast Investigation Workflow

When the user asks about past decisions or previous task implementations, follow these steps:

### Step 1: Run the History Search Script

Use the bundled script `scripts/search_task_history.py` via `run_command`:

```powershell
# Search for keywords across all tasks (both Markdown docs and zipped logs):
python .agents/skills/query-task-history/scripts/search_task_history.py "<keyword1>" "<keyword2>"

# Search within a specific task:
python .agents/skills/query-task-history/scripts/search_task_history.py "<keyword>" --task TASK-090

# Search only User requests in a task:
python .agents/skills/query-task-history/scripts/search_task_history.py "<keyword>" --task TASK-090 --user-only
```

### Step 2: Read Task Markdown & Metadata

If a relevant task is identified (e.g. in `docs/engineering/tasks/archive/`):
- Read **Section I (WHAT)** to see the frozen requirements, goal, and acceptance criteria.
- Read **Section II (HOW)** to see the implementation logs, architectural decisions, and modified files.
- Note the `Conversation ID` in the frontmatter/metadata.

### Step 3: Analyze Conversation Transcripts (if deeper context is required)

If the Markdown document does not fully explain *why* a specific option was chosen:
- The script in Step 1 automatically extracts matching transcript steps from `docs/engineering/tasks/archive/TASK-XXX-logs.zip`.
- If you need full multi-line context around a specific step (e.g. Step 25 or Step 59), run a quick Python one-liner to inspect the exact surrounding lines from the zip in-memory without unzipping to disk.

### Step 4: Check Operational Lessons Learned
- Cross-reference questions against `docs/engineering/lessons_learned.md` to see if a pattern, rule, or hurdle was documented or escalated in the central operational knowledge base.

---

## 2. Response Structure

Provide a clear, structured summary in **English** (following the communication policy) containing:

1. **Summary (Direct Answer):**
   - Direct, precise answer to the user's question (Why X was solved this way / Who decided it / What changes were introduced).

2. **Decision Origin & Context:**
   - **User-Specified / Requested:** If formulated directly by the user in chat/prompt (including short quote or step reference).
   - **Agent-Proposed / Architectural Decision:** If proposed by the agent within the design/framework context and approved by the user.

3. **Relevant Tasks & Evidence:**
   - Linked tasks: e.g. [TASK-090](file:///c:/ieu/projects/pointAndClick/docs/engineering/tasks/archive/TASK-090-implement-save-and-load-game-state-system.md)
   - Affected files / modules (if asked about the scope of changes).
