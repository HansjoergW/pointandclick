---
id: TASK-151
title: Enforce High-Confidence Action Bias and Anti-Over-Exploration Directive
type: task
status: completed
area: harness
task_type: HARNESS_OPTIMIZATION
description: Establish a binding rule in AGENTS.md mandating immediate targeted edits on high-confidence diagnostic leads and forbidding redundant exploratory loops or scratch reproduction scripts.
tags: [task, harness, agent-constitution, agents-md, efficiency, anti-over-exploration]
conversation_id: "e2b69930-655c-4ca3-b278-9516fd4870ac"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-151: Enforce High-Confidence Action Bias and Anti-Over-Exploration Directive

## metadata
- **Status:** COMPLETED
- **Area:** Harness (⚙️)
- **Task Type:** HARNESS_OPTIMIZATION
- **References:**
  - Active Guidelines: [doc/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `e2b69930-655c-4ca3-b278-9516fd4870ac`
  - **Execution Logs Archive:** [TASK-151-logs.zip](./TASK-151-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
When diagnostic leads, compaction summaries, or clear failure mechanics already identify the root cause with high confidence (>80%), agents must avoid analysis paralysis. This task incorporates an explicit directive into `.agents/AGENTS.md` requiring immediate targeted edits on known leads, prohibiting scratch reproduction scripts for existing test coverage, and capping pre-edit exploratory tool calls.

### 2. Acceptance Criteria
- [x] `.agents/AGENTS.md` Section 5 contains the **High-Confidence Action Bias & Anti-Over-Exploration** rule.
- [x] Full QA checks (`poetry run python run_qa.py`) pass.

---

## II. HOW (Implementation Tracking)

### 1. Structural Changes
- [MODIFY] `.agents/AGENTS.md`: Added rule under Section 5.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] Pre-flight checks pass: `poetry run python run_qa.py --preflight`.
