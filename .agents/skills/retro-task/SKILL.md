---
name: retro-task
description: Conduct a structured retrospective on an archived or completed task. Analyzes task efficiency metrics using /analyze-task-efficiency, evaluates friction points, file inspection hotspots, and tool usage, presents clear conclusions, and recommends actionable improvements (lessons learned, guidelines, or new skills). Trigger when the user mentions "retro task", "mache eine retro", "retrospektive für task X", or "conduct retrospective".
---

# Retro Task Skill

This skill guides the agent through Phase 3 (Retrospective) of the ASE task lifecycle. It performs a comprehensive analysis of the archived task session logs and synthesizes actionable learnings before closing out the retrospective phase with `finalize-retro`.

---

## 1. Objectives
1. **Analyze Task Efficiency:** Run `analyze_task_efficiency.py` against the target task to calculate execution metrics, phase breakdowns, and file inspection hotspots.
2. **Evaluate Friction & Loops:** Identify repeated file views, command failures, edit thrashing, or orientation overhead.
3. **Formulate Concrete Actions:**
   - **Lessons Learned:** Identify existing lessons in `docs/engineering/lessons_learned.md` to increment or new patterns to record.
   - **Guideline Escalations:** Check if any active lesson reached $\ge 3$ occurrences and needs escalation to `docs/engineering/guidelines/`.
   - **Tooling & Skills:** Propose new automated skills, helper scripts, or index additions if manual friction was detected.
4. **Present Retrospective Synthesis:** Deliver a clear, token-optimized report to the user for review.

---

## 2. Retrospective Workflow Steps

### Step 1: Run Efficiency Analysis
Execute the analytical script against the archived task:

```powershell
python .agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py --task TASK-[ID]
```

### Step 2: Query Active Lessons Learned
Check current active friction patterns and escalation candidates:

```powershell
poetry run python .agents/skills/manage-lessons-learned/scripts/manage_lessons.py list --active
```

### Step 2b: Apply Type-Specific Retrospective Focus (`HRN-TSK-001`)
In addition to standard efficiency metrics, evaluate the type-specific focus area from `docs/engineering/harness/task_workflows.md` (Section 4):
- **`BUG_FIX`:** Why wasn't the bug caught earlier? Missing test coverage or missing guideline?
- **`FEATURE_IMPLEMENTATION`:** Was there spec ambiguity or drift? Did estimation match the WP breakdown?
- **`REFACTORING`:** Did AST tooling (`refactor-symbol` / `inspect-ast`) work cleanly, or were there manual friction points?
- **`HARNESS_OPTIMIZATION`:** Did the harness change measurably reduce friction, tokens, or error rates?
- **`GENERAL`:** Standard efficiency, hotspot, and tool-usage analysis.

### Step 3: Synthesize Findings & Propose Improvements
Present the retrospective findings in English, following this structure:

```markdown
### 🔄 Task Retrospective: TASK-[ID]

**1. Quantitative Performance:**
- **Turns & Tool Calls:** User: X | Agent: Y | Total Tools: N
- **Code Churn & Precision:** +A / -B (Net: +/-C across D files) | Failed Edits: E
- **Orientation & Indexing:** Overhead calls: K | AST-to-View Ratio: 0.XX

**2. Identified Hotspots & Friction:**
- [List top inspected files with >= 4 views and root cause]
- [List failed commands or test failures encountered]

**3. Actionable Recommendations & Proposals:**
- **Lessons Learned:** [Increment LL-XXX or create new LL-YYY]
- **Guideline / Architecture:** [Escalate to guideline or update module map]
- **Harness & Tooling:** [Propose new skill, CLI helper, or test automation]
```

### Step 4: Next Action
After alignment with the user on any updates to `docs/engineering/lessons_learned.md`, run:
```powershell
poetry run python .agents/skills/finalize-retro/scripts/finalize_retro.py TASK-[ID]
```
to archive the retrospective conversation logs as `TASK-[ID]-retro-logs.zip`.
