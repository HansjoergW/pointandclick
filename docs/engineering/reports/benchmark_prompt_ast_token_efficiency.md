---
id: DOC-PROMPT-EXPERIMENT-AST-TOKEN-EFFICIENCY
title: Empirical Benchmark - Specific vs. Unspecific Prompts on AST & Token Efficiency
type: general
status: approved
description: Comparative benchmark evaluating the actual impact of explicit AST-first prompt constraints against standard unspecific prompts on token usage, tool selection, and answer fidelity.
tags: [documentation, engineering, report, benchmark, token-efficiency, ast-inspection, prompt-engineering, empirical-data]
---

# Empirical Benchmark: Specific vs. Unspecific Prompts on AST & Token Efficiency

## Executive Summary

To evaluate whether token-efficiency tooling (`code_index.json`, `test_index.json`, and `inspect_ast.py` via [inspect-ast](file:///c:/ieu/projects/pointAndClick/.agents/skills/inspect-ast/SKILL.md)) genuinely reduces token consumption and context accumulation, two parallel test runs were executed against the same complex architectural query regarding hotspot interaction dispatching:
1. **Specific Prompt Run** (with explicit AST/Token guardrail instruction): Backed by raw logs [specific_prompt.zip](file:///c:/ieu/projects/pointAndClick/docs/engineering/reports/specific_prompt.zip).
2. **Unspecific Prompt Run** (standard prompt without guardrail reminder): Backed by raw logs [unspecific_prompt.zip](file:///c:/ieu/projects/pointAndClick/docs/engineering/reports/unspecific_prompt.zip).

---

## 1. Test Query & Protocol

Both runs were presented with the following question regarding hotspot interactions and ActionLists in `pacframework`:
1. *Which classes and methods in `pacframework` are primarily responsible for hotspot action dispatching and execution?*
2. *What is the exact signature and docstring of the central dispatcher method?*
3. *Which concrete action types or step handlers currently exist?*
4. *Which unit and compliance tests cover this subsystem?*

### Prompt Variants:
- **Variant A (Unspecific Prompt):** Standard prompt containing only questions 1 to 4.
- **Variant B (Specific Prompt):** Standard prompt appended with the ASE token guardrail directive:
  > *"IMPORTANT: Adhere strictly to the ASE Token Policy from AGENTS.md. Do not load large source files (>200 lines) exploratively with view_file; instead, primarily use the codebase index and AST inspection tooling (.agents/skills/inspect-ast) to pinpoint signatures and symbol hierarchies."*

---

## 2. Empirical Benchmark Results

| Metric | Specific Prompt (`specific_prompt.zip`) | Unspecific Prompt (`unspecific_prompt.zip`) | Delta / Improvement |
|---|---|---|---|
| **Archive Size (`.zip`)** | **33,043 Bytes** | **49,013 Bytes** | **-32.6% smaller** |
| **Transcript Size (`transcript.jsonl`)** | **73,148 Bytes** (full: 78,778) | **117,277 Bytes** (full: 125,624) | **-37.6% smaller** |
| **Total Interaction Steps** | **91 steps** | **123 steps** | **-26.0% fewer turns** |
| **Total Tool Invocations** | **42 calls** | **58 calls** | **-27.6% fewer calls** |
| **`view_file` Invocations** | **3 calls** *(docs & notes only!)* | **10 calls** *(source code modules loaded)* | **-70.0% fewer file reads** |
| **Python Source Files Opened** | **0 files** | **4 files (multiple line ranges)** | **100% eliminated** |
| **`grep_search` Invocations** | **0 calls** | **3 calls** | Unfocused searching eliminated |
| **`code_index.json` Consultations** | **3 queries** | **6 queries** | Focused lookups |
| **`test_index.json` Consultations** | **1 query** | **6 queries** | Focused lookups |
| **`inspect_ast.py` Invocations** | **10 calls** | **7 calls** | **+42.8% AST adoption** |

---

## 3. Key Findings

### 1. Token Reduction is Real, Not Theoretical
- In the **unspecific run**, the agent called `view_file` repeatedly across `hotspot_action.py` (lines 1–60, 190–285), `models.py` (lines 15–60, 61–115), and `cutscene_handlers.py`, dumping thousands of source code tokens directly into the LLM context window.
- In the **specific run**, the agent read **zero** Python source files via `view_file`. It extracted exact AST symbol nodes (e.g. only the 5-line signature and docstring of `HotspotActionRegistry.dispatch`).
- The conversation log volume dropped from **117 KB to 73 KB (-37.6%)**, drastically reducing prompt caching footprint and token generation costs.

### 2. Search & Orientation Friction Eliminated
- Without the directive, the agent performed multiple shell-based `grep_search` and trial scripts to locate modules.
- With the directive, the agent immediately queried `code_index.json` as a map and used `inspect_ast.py` to pinpoint symbols, resolving the query in 26% fewer steps.

### 3. Response Accuracy & Completeness
- Both agents correctly identified [`InteractionCoordinator`](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/coordinators/interaction_coordinator.py), [`HotspotActionRegistry`](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/registries/hotspot_action.py), the exact signature of `dispatch(...)`, and the test suites (`test_hotspot_action.py`, `test_interaction_coordinator.py`, `test_cutscene_handlers.py`).
- The specific prompt produced a slightly sharper architectural summary, explicitly highlighting [`HotspotActionContext`](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/registries/hotspot_action.py) and clean architecture decoupling.

---

## 4. Architectural Decision & Permanent Integration

Because explicit prompt instructions reliably steer agent behavior and yield a **~38% token reduction**, the directive was permanently embedded into the project infrastructure:
1. **System Guardrail:** Added a strict negative constraint to [.agents/AGENTS.md](file:///c:/ieu/projects/pointAndClick/.agents/AGENTS.md) forbidding exploratory `view_file` on Python files >200 lines.
2. **Tool-Level Definition:** Upgraded [.agents/skills/inspect-ast/SKILL.md](file:///c:/ieu/projects/pointAndClick/.agents/skills/inspect-ast/SKILL.md) description with mandatory trigger markers.
3. **Session Onboarding:** Embedded active token policy in [.agents/skills/init-session/SKILL.md](file:///c:/ieu/projects/pointAndClick/.agents/skills/init-session/SKILL.md).
4. **Task Lifecycle:** Enforced symbol pre-mapping in [create-task](file:///c:/ieu/projects/pointAndClick/.agents/skills/create-task/SKILL.md), [review-task](file:///c:/ieu/projects/pointAndClick/.agents/skills/review-task/SKILL.md), and [implement-task](file:///c:/ieu/projects/pointAndClick/.agents/skills/implement-task/SKILL.md).
