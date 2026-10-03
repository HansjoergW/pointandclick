---
id: TASK-149
title: Update Communication and Chat Language Policy for Token Efficiency
type: task
status: COMPLETED
task_type: FEATURE_IMPLEMENTATION
description: Formalize the chat language policy in AGENTS.md allowing user prompts in German while mandating agent responses in English to optimize token consumption and latency, aligning relevant agent skills.
tags: [task, documentation, compliance, language-policy, token-efficiency]
conversation_id: "1e09b4de-c5f7-4105-abcc-8c9e0b8169f9"
references:
  requirement: null
  bug_report: null
  adr: null
  guidelines: docs/engineering/guidelines/document/general_guideline.md
---

# TASK-149: Update Communication and Chat Language Policy for Token Efficiency

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: null
  - Bug Report: null
  - ADR: null
  - Active Guidelines: [docs/engineering/guidelines/document/general_guideline.md](../../../engineering/guidelines/document/general_guideline.md)
  - Notes Reference: [notes.txt](../../../notes.txt)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** "1e09b4de-c5f7-4105-abcc-8c9e0b8169f9"
  - **Design & Thought Log:** null
  - **Execution Logs Archive:** [TASK-149-logs.zip](./TASK-149-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures.
- 🔒 **Zero Positional Arguments Policy:** Enforce keyword-only arguments.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md`.
- 🧪 **Test-First & QA Gate:** Pass `poetry run python run_qa.py`.

---

## I. WHAT (Definition & Scope)

### 1. Goal
Modern LLM tokenizers (BPE/WordPiece) require ~35% to 55% more tokens per word in German than English due to compounding, affixes, and umlaut segmentation. While user input prompts represent a negligible portion (<1%) of the total task token budget, conversational agent responses (status reports, summaries, Q&A) compound substantially across iterative multi-turn sessions.

This task updates `.agents/AGENTS.md` (Section 5) to formalize that:
1. User prompts may remain in German (or English) for user ergonomics.
2. Agent responses must always be in English (token-optimized, precise, technical).
3. Associated local agent skills (`init-session`, `query-task-history`, `analyze-task-efficiency`) are aligned to mandate English response structures.

### 2. Functional & Technical Acceptance Criteria
- [x] **Agent Constitution Alignment:** `.agents/AGENTS.md` Section 5 updated with:
  `- **Chat language**: User prompts in German (or English); Agent responds in English (token-optimized, precise, technical).`
- [x] **Skill Instruction Alignment:** Skills defining report/summary output formats (`init-session`, `query-task-history`, `analyze-task-efficiency`) updated to instruct output in English.
- [x] **Documentation & Compliance:** Preflight check and compliance tests pass cleanly without regressions.

---

## II. HOW (Architecture & Implementation Log)

### 1. File Modifications
- **`.agents/AGENTS.md`**: Updated Section 5 Communication & Language Policy.
- **`.agents/skills/init-session/SKILL.md`**: Updated output format instruction to English.
- **`.agents/skills/query-task-history/SKILL.md`**: Updated response structure instruction to English.
- **`.agents/skills/analyze-task-efficiency/SKILL.md`**: Updated response structure instruction to English.
- **`notes.txt`**: Marked token efficiency question as resolved and referenced TASK-149.

---

## III. QA (Verification & Quality Gate)

### 1. Preflight Verification
- `poetry run python run_qa.py --preflight` -> PASS (Ruff format, Ruff lint, Pyright).
