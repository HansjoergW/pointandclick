---
name: analyze-task-efficiency
description: Audit archived task conversation logs (transcript.jsonl in TASK-XXX-logs.zip) to calculate execution metrics, tool distribution, file inspection hotspots, and orientation friction, generating concrete optimization recommendations. Trigger when the user asks "analysiere task-effizienz", "wie effizient war task X", "prüfe token-verbrauch", "finde wiederholte datei-inspektionen", "audit task efficiency", or "analyze task logs".
---

# Analyze Task Efficiency & Conversation Log Audit

This skill allows an agent to systematically analyze completed tasks and archived conversation transcripts (`TASK-XXX-logs.zip`) to detect cognitive overhead, token waste, redundant file inspections, and potential areas for modularization or new skills.

---

## 1. Quick Execution Workflow

Run the analysis script `.agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py` via `run_command`.

### Common Commands:

```powershell
# Analyze a specific archived task:
python .agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py --task TASK-119

# Analyze the last N archived tasks:
python .agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py --recent 5

# Analyze all archived tasks:
python .agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py --all

# Output raw JSON for machine processing:
python .agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py --recent 3 --json

# Save report directly to file:
python .agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py --recent 5 --output-file docs/engineering/reports/efficiency_audit.md

# Synchronize SQLite database and render Markdown table:
python .agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py --sync-table

# Bootstrap or rebuild SQLite database from archive logs / existing index:
python .agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py --bootstrap-db

# Query file inspection hotspots across tasks:
python .agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py --query-hotspots

# Query aggregate tool distribution by task type:
python .agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py --query-tools

# Generate interactive visual HTML dashboard:
python .agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py --dashboard
# or run the dedicated generator script:
python .agents/skills/analyze-task-efficiency/scripts/generate_efficiency_dashboard.py
```

### Relational Database Schema & Reference:
The metrics storage and analytical query interface are documented in detail under:
- [Database Schema Reference](references/database_schema.md)

---

## 2. Interpreting Key Metrics

1. **Total Steps & Turns:**
   - Evaluates ratio of User prompts to Agent turns.
   - High turn counts (>30 turns) indicate iterative refinement, ambiguous requirements, or missing pre-flight validation.

2. **Tool Distribution:**
   - Highlights the balance between exploration (`view_file`, `grep_search`, `list_dir`) and action (`replace_file_content`, `run_command`).
   - If `view_file` exceeds 50% of all tool calls, investigate whether cognitive indices or cheat sheets would streamline onboarding.

3. **Orientation Overhead:**
   - Measures the number of exploratory tool calls executed before the first code modification tool (`replace_file_content`, `write_to_file`).
   - High orientation overhead (>12 calls) suggests missing module indices or unclear entry points.

4. **File Inspection Hotspots:**
   - Identifies files read 4 or more times in a single session.
   - Points to monolithic components that would benefit from decomposition, cleaner public interfaces, or targeted architecture guidelines.

5. **Failed Commands:**
   - Detects test failures, syntax issues, or typecheck retries. Repeated failures signal missing pre-execution verification or environment assumptions.

6. **Codebase & Test Index Utilization:**
   - Measures how many times `code_index.json` and `test_index.json` were inspected during the task.
   - Detects tasks with high orientation friction that failed to consult the architectural indices.

7. **Token Efficiency & Tooling Adoption:**
   - **Skill Consultations:** Detects lookups under `.agents/skills/<skill-name>/`, especially token-efficiency skills (`inspect-ast`, `refactor-symbol`, `query-task-history`).
   - **Efficiency Script Invocations:** Detects CLI executions of `inspect_ast.py`, `refactor_symbol.py`, and index update scripts (`update_code_index.py`, `update_test_index.py`).
   - **AST-to-View Ratio:** $\frac{\text{inspect\_ast Aufrufe}}{\text{view\_file Aufrufe}}$. Target: $>0.20$ for exploration/inspection-heavy tasks.
   - **Targeted Inspection Ratio:** $\frac{\text{inspect\_ast Aufrufe} + \text{Index Lookups}}{\text{view\_file Aufrufe}}$. Target: $>0.30$. Higher ratios demonstrate disciplined, token-efficient orientation over monolithic file reading.

8. **Code Churn & Output Volume:**
   - **Lines Added / Deleted / Net Change:** Aggregated across `replace_file_content`, `multi_replace_file_content`, and `write_to_file`.
   - **Modified Files:** Number of distinct files modified during the task.

9. **Context-to-Impact & Effort Ratios:**
   - **Read-to-Write Ratio:** $\frac{\text{Inspected Lines (via view\_file)}}{\text{Lines Added} + \text{Lines Deleted}}$. High ratios (>25:1) indicate extensive context reading for minor code adjustments.
   - **Effort-to-Churn Ratio:** $\frac{\text{Total Tool Calls}}{\text{Total Churn Lines}} \times 100$. Measures how many tool operations were required per 100 modified lines.

10. **Modification Precision & Thrashing (Rework):**
    - **File Re-Edit Thrashing:** Number of files modified across $\ge 2$ separate agent turns. Highlights trial-and-error edits or lack of an upfront edit plan.
    - **Failed Edits:** Count of failed edit attempts (mismatched `TargetContent` or syntax issues).

11. **AI Model Selection Tracking:**
    - Detects and reports the AI model configuration used during the task (e.g. Gemini 3.8 Flash, Pro, etc.) to evaluate efficiency and tool usage patterns across different models.

---

## 3. Response Structure

When reporting results to the user, present the findings in **English** (adhering to communication guidelines), formatted clearly:

```markdown
### 📊 Task Efficiency Analysis (TASK-XXX)

**Core Metrics:**
- **Turns / Steps:** Total X (User: Y, Agent: Z)
- **Tool Calls:** N Total
- **Orientation Overhead:** K calls prior to first write operation
- **Failed Commands:** M

**Code Churn & Precision:**
- **Modified Files:** N distinct files
- **Line Churn:** +A / -B (Net: +/-C, Total Churn: D)
- **Read-to-Write Ratio:** X.X:1 (Read lines vs. modified lines)
- **Effort-to-Churn Ratio:** Y.Y Tools / 100 churn lines
- **File Re-Edit Thrashing:** Z files edited in $\ge 2$ separate turns
- **Failed Edits:** E

**Index & Token Efficiency:**
- `code_index.json`: A inspections
- `test_index.json`: B inspections
- **Consulted Skills:** `inspect-ast` (X), `compliance-check` (Y)
- **Efficiency Scripts:** `inspect_ast.py` (K), `refactor_symbol.py` (L)
- **AST-to-View Ratio:** 0.XX
- **Targeted Inspection Ratio:** 0.YY

**Most Frequent Tools:**
- `view_file`: X%
- `replace_file_content`: Y%
- ...

**Hotspot Files (Repeated Inspections):**
- `filename.py`: N accesses (Root cause / context)

**Recommendations & Optimization Opportunities:**
- [Recommendation 1: Module splitting / Skill requirement / Indexing]
- [Recommendation 2: Model allocation / Churn optimization]
```
