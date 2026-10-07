---
name: manage-lessons-learned
description: Query, increment, record, and graduate operational lessons learned in docs/engineering/lessons_learned.md. Trigger when inspecting active friction patterns, recording new pitfalls, checking recurring issues, or graduating lessons into engineering guidelines.
---

# Manage Lessons Learned

This skill manages the fast-cycle operational knowledge base under `docs/engineering/lessons_learned.md`.

---

## 1. Structure & Lifecycle

Lessons Learned are structured into 4 lifecycle stages:
1. **Task Creation & Scoping:** Pitfalls in Section I.1 / I.2 / I.3 planning and pre-flight checks.
2. **Task Review & Architecture Freeze:** Gaps in design freezes, missing ADRs, or unmapped symbols.
3. **Implementation & Verification:** Coding hurdles, test fixture paths, framework gotchas.
4. **Tooling & Agent Execution:** Windows shell friction, anti-loop limits, AST tooling adoption.

### Status Transitions & Escalation
- `[ACTIVE]`: Operational lesson to be consulted by agents during execution.
- `[ESCALATE]`: Automatically triggered when **Occurrences >= 3**. Signals that passive textual warnings are ineffective at preventing the issue and it must be escalated into an automated compliance check or hard guideline rule.
- `[GRADUATED -> <RULE-ID>]`: Codified into a formal guideline rule (e.g. `CDE-TST-012`). Retired from active prompt warnings.

---

## 2. CLI Usage

Run the management script via `run_command`:

```powershell
# List all active/escalating lessons:
poetry run python .agents/skills/manage-lessons-learned/scripts/manage_lessons.py list --active

# List items that need guideline escalation (occurrences >= 3):
poetry run python .agents/skills/manage-lessons-learned/scripts/manage_lessons.py list --escalate

# Increment occurrence counter when a task hits an existing learning:
poetry run python .agents/skills/manage-lessons-learned/scripts/manage_lessons.py increment LL-IMP-001 TASK-168

# Graduate a learning into a formal guideline rule:
poetry run python .agents/skills/manage-lessons-learned/scripts/manage_lessons.py graduate LL-IMP-001 CDE-TST-012
```
