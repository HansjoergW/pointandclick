# Task Efficiency SQLite Database Schema Reference

This reference documents the relational schema, column definitions, index strategy, and query recipes for the Task Efficiency Database (`build/task_efficiency.db`) managed by the `analyze-task-efficiency` skill.

---

## 1. Architectural Overview & Configuration

- **Storage Engine:** Standard library `sqlite3` (no third-party dependencies).
- **Default Database Location:** `build/task_efficiency.db` (gitignored, fast local cache).
- **Pragmas Configured on Connect:**
  - `PRAGMA journal_mode = WAL;` (Concurrent reads/writes without lock contention)
  - `PRAGMA foreign_keys = ON;` (Referential integrity enforcement)
  - `PRAGMA synchronous = NORMAL;` (High performance SSD write durability)

---

## 2. Table Definitions

### Table: `tasks`
Stores comprehensive per-task execution metrics, step counts, turn counts, code churn, and efficiency ratios.

| Column | Type | Nullable | Description |
| :--- | :--- | :---: | :--- |
| `task_id` | `TEXT` | ❌ | **PRIMARY KEY**. Standardized task identifier (e.g. `TASK-166`). |
| `task_title` | `TEXT` | ❌ | Human-readable title of the task. |
| `task_type` | `TEXT` | ❌ | Standardized task type (e.g. `FEATURE_IMPLEMENTATION`, `BUG_FIX`, `HARNESS_OPTIMIZATION`). |
| `commit_hash` | `TEXT` | ❌ | Full or short Git commit hash of the task implementation. |
| `commit_timestamp` | `TEXT` | ❌ | ISO-8601 completion timestamp for chronological sorting. |
| `total_steps` | `INTEGER` | ❌ | Total step count from conversation logs. |
| `user_turns` | `INTEGER` | ❌ | Number of explicit user turns/prompts. |
| `planner_turns` | `INTEGER` | ❌ | Number of agent reasoning and tool invocation turns. |
| `total_tool_calls` | `INTEGER` | ❌ | Total number of tool invocations. |
| `failed_commands_count` | `INTEGER` | ❌ | Count of command execution failures (`run_command` exit != 0). |
| `failed_edits_count` | `INTEGER` | ❌ | Count of failed edit attempts (mismatches, syntax issues). |
| `orientation_tool_calls_before_first_edit` | `INTEGER` | ❌ | Exploratory tool calls prior to first file write. |
| `prep_tool_calls` | `INTEGER` | ❌ | Tool calls performed during the task preparation/review phase. |
| `impl_tool_calls` | `INTEGER` | ❌ | Tool calls performed during the implementation phase. |
| `prep_user_turns` | `INTEGER` | ❌ | User turns in the preparation phase. |
| `impl_user_turns` | `INTEGER` | ❌ | User turns in the implementation phase. |
| `prep_orientation_calls` | `INTEGER` | ❌ | Orientation calls during the preparation phase. |
| `impl_orientation_calls` | `INTEGER` | ❌ | Orientation calls during the implementation phase. |
| `prep_failed_commands_count` | `INTEGER` | ❌ | Failed commands in the preparation phase. |
| `impl_failed_commands_count` | `INTEGER` | ❌ | Failed commands in the implementation phase. |
| `prep_failed_edits_count` | `INTEGER` | ❌ | Failed edit calls in the preparation phase. |
| `impl_failed_edits_count` | `INTEGER` | ❌ | Failed edit calls in the implementation phase. |
| `has_separate_prep_log` | `INTEGER` | ❌ | `1` if separate prep/review session log was merged, `0` otherwise. |
| `lines_added` | `INTEGER` | ❌ | Total source lines added across edits. |
| `lines_deleted` | `INTEGER` | ❌ | Total source lines deleted across edits. |
| `net_lines_changed` | `INTEGER` | ❌ | Net line change (`lines_added - lines_deleted`). |
| `modified_files_count` | `INTEGER` | ❌ | Distinct files modified during the task. |
| `inspected_lines_count` | `INTEGER` | ❌ | Total line count viewed across all `view_file` calls. |
| `read_to_write_ratio` | `REAL` | ❌ | Ratio of inspected lines to churned lines. |
| `effort_to_churn_ratio` | `REAL` | ❌ | Tool operations per 100 modified lines. |
| `re_edited_files_count` | `INTEGER` | ❌ | Files edited in $\ge 2$ separate agent turns (rework thrashing). |
| `code_index_inspections` | `INTEGER` | ❌ | Number of inspections targeting `code_index.json`. |
| `test_index_inspections` | `INTEGER` | ❌ | Number of inspections targeting `test_index.json`. |
| `module_map_inspections` | `INTEGER` | ❌ | Number of inspections targeting `module_map.md`. |
| `ast_inspection_count` | `INTEGER` | ❌ | Number of AST-based symbol/method queries. |
| `ast_to_view_ratio` | `REAL` | ❌ | Ratio of AST queries to raw `view_file` calls. |
| `targeted_inspection_ratio` | `REAL` | ❌ | Ratio of AST + Index queries to `view_file` calls. |
| `models_used_json` | `TEXT` | ❌ | JSON array of LLM models used during the session. |
| `recommendations_json` | `TEXT` | ❌ | JSON array of actionable heuristics generated for this task. |
| `inspection_loops_json` | `TEXT` | ❌ | JSON array of detected repeated file read loops. |

---

### Table: `tool_usage`
Tracks the frequency of every tool used during each task.

| Column | Type | Nullable | Description |
| :--- | :--- | :---: | :--- |
| `task_id` | `TEXT` | ❌ | Foreign key referencing `tasks(task_id)` ON DELETE CASCADE. |
| `tool_name` | `TEXT` | ❌ | Name of the tool (e.g. `view_file`, `replace_file_content`, `run_command`). |
| `call_count` | `INTEGER` | ❌ | Total number of calls for this tool in the task. |

**Primary Key:** `(task_id, tool_name)`

---

### Table: `file_inspections`
Tracks all file inspection counts to surface hot-spots and friction patterns.

| Column | Type | Nullable | Description |
| :--- | :--- | :---: | :--- |
| `task_id` | `TEXT` | ❌ | Foreign key referencing `tasks(task_id)` ON DELETE CASCADE. |
| `file_path` | `TEXT` | ❌ | Canonical repository-relative path of the inspected file. |
| `inspection_count` | `INTEGER` | ❌ | Number of times the file was viewed during the task. |

**Primary Key:** `(task_id, file_path)`

---

### Table: `codebase_snapshots`
Stores codebase size measurements captured at task completion.

| Column | Type | Nullable | Description |
| :--- | :--- | :---: | :--- |
| `task_id` | `TEXT` | ❌ | **PRIMARY KEY**. Foreign key referencing `tasks(task_id)` ON DELETE CASCADE. |
| `src_files` | `INTEGER` | ❌ | Total python files under `src/`. |
| `src_lines` | `INTEGER` | ❌ | Total lines of code under `src/`. |
| `src_avg_lines_per_module` | `REAL` | ❌ | Average lines per module in `src/`. |
| `test_files` | `INTEGER` | ❌ | Total python files under `tests/functional/`. |
| `test_lines` | `INTEGER` | ❌ | Total lines of code under `tests/functional/`. |
| `test_avg_lines_per_module` | `REAL` | ❌ | Average lines per module in tests. |
| `total_code_lines` | `INTEGER` | ❌ | Sum of `src_lines` + `test_lines`. |
| `test_to_code_ratio` | `REAL` | ❌ | Ratio of test lines to src lines. |

---

## 3. Indexes

To guarantee sub-millisecond query execution on analytical views:
- `idx_tasks_type`: `tasks(task_type)`
- `idx_file_inspections_path`: `file_inspections(file_path)`
- `idx_tool_usage_tool`: `tool_usage(tool_name)`

---

## 4. Analytical SQL Query Recipes

### Top 20 Inspected Hotspot Files Across All Tasks
```sql
SELECT file_path, SUM(inspection_count) AS total_inspections, COUNT(DISTINCT task_id) AS task_count
FROM file_inspections
GROUP BY file_path
ORDER BY total_inspections DESC
LIMIT 20;
```

### Tool Distribution Aggregated by Task Type
```sql
SELECT t.task_type, u.tool_name, SUM(u.call_count) AS total_calls
FROM tasks t
JOIN tool_usage u ON t.task_id = u.task_id
GROUP BY t.task_type, u.tool_name
ORDER BY t.task_type, total_calls DESC;
```

### High-Friction Tasks with Significant Rework Thrashing
```sql
SELECT task_id, task_title, re_edited_files_count, failed_edits_count, failed_commands_count
FROM tasks
WHERE re_edited_files_count >= 3 OR failed_edits_count >= 2
ORDER BY re_edited_files_count DESC;
```
