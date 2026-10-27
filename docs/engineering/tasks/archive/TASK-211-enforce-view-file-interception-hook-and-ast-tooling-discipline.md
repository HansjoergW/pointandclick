---
id: TASK-211
title: enhance-anti-loop-hook-with-inspect-ast-advisories
type: task
status: COMPLETED
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-211: Enhance existing loop_detector.py with non-blocking inspect-ast advisories and broad-read warnings."
tags: [task, harness_optimization, antigravity, hooks, inspect_ast, efficiency]
---

# TASK-211: Enhance Anti-Loop Hook with inspect-ast Advisories and Broad-Read Warnings

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:**
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
  - Existing Hook: [.agents/hooks.json](../../../.agents/hooks.json)
  - Existing Script: [scripts/loop_detector.py](../../../scripts/loop_detector.py)
  - Existing Tests: [tests/scripts/test_loop_detector.py](../../../tests/scripts/test_loop_detector.py)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `162f74cb-0baf-492d-85c2-aeed51540dd8`
  - **Implementation Conversation ID:** `dad6ed8b-5903-4e62-b97b-803d2888d03e`
  - **Retrospective Conversation ID:** None
  - **Design & Thought Log:** None
  - **Execution Logs Archive:**
    - Preparation Logs: None
    - Implementation Logs: [TASK-211-logs.zip](./TASK-211-logs.zip)
    - Retrospective Logs: None

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts.
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` first to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation:** Map symbol signatures, bodies, inheritance, and test suites strictly via `inspect_ast.py` (`symbol`, `find`, `signature`, `tests`) or indices (`code_index.json`, `test_index.json`).
  3. **Targeted View Only:** Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited.
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
The repository already possesses an active PreToolUse hook (`.agents/hooks.json` -> `scripts/loop_detector.py`, created in TASK-159) that stops runaway loops by issuing a hard `deny` when an exact `view_file` call is repeated 3 times, or when a file is viewed $\ge 6$ times without intervening code modifications. 

However, before hitting the 6-call deny ceiling, agents frequently waste cycles paging through large Python files (>100 lines) or making multiple non-identical exploratory slices because they lack early guidance towards the new AST capabilities added in TASK-209 (`inspect_ast.py map`, `modules`, `body`, `impact`, `imports`). 

Rather than creating a redundant second hook that risks state conflicts, this task **harmonizes and enhances `scripts/loop_detector.py`**:
1. It introduces a non-blocking **Early Advisory Warning** on `allow` responses when broad reads (>100 lines) or repetitive reads ($\ge 3$ views on the same Python file) occur, proactively suggesting `inspect_ast.py` commands.
2. It preserves the existing emergency `deny` guardrail for true runaway loops (6+ unedited calls), but makes the warning message actionable with TASK-209 commands.

### 2. Functional & Technical Acceptance Criteria
- [x] Existing `scripts/loop_detector.py` and `.agents/hooks.json` are enhanced (no second hook script or duplicate config).
- [x] **Broad-Read Advisory (Non-Blocking, Allow with Hint):**
  - When an agent calls `view_file` on a Python file (`.py` under `src/` or `tests/`) where total LOC $>120$:
  - If `StartLine` or `EndLine` is omitted, or `(EndLine - StartLine) > 100`:
  - Hook permits the call (`{"decision": "allow", "systemMessage": ...}` or advisory notice) pointing to `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py map [pkg]` and `find <symbol>`.
- [x] **Early Anti-Paging Advisory (Non-Blocking, Allow with Hint):**
  - When the recent window contains $\ge 3$ views of the same Python file without an edit (before reaching the hard limit of 6):
  - Hook permits the call with an advisory notice pointing to `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py body <module> <func>` or `impact <symbol>`.
- [x] **Updated Hard Deny Guidance:**
  - When reaching $\ge 6$ file views (or 3 identical slices), the existing `deny` message explicitly mentions `inspect_ast.py` alternatives (`body`, `impact`, `modules`) instead of generic advice.
- [x] **Exemptions Preserved:**
  - Non-Python files (`.md`, `.txt`, `.yaml`, `.json`, docs) remain completely exempt from file thrashing checks.
  - Slices $\le 80$ lines remain completely silent.
- [x] **Test Suite Coverage:**
  - Unit and contract tests in `tests/scripts/test_loop_detector.py` updated to verify advisory output on broad reads, early advisory at 3 views, and hard deny at 6 views.
- [x] Preflight static checks (`poetry run python run_qa.py --preflight`) pass cleanly.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Hook Integration & Architecture:**
  - Directly edit `scripts/loop_detector.py`.
  - Maintain the existing history persistence format (`.tool_history_<id>.json` in `build/`).
  - PreToolUse contract:
    - If `decision == "deny"`, return `{"decision": "deny", "reason": ...}`.
    - If `decision == "allow"` and advisory triggered, return `{"decision": "allow", "systemMessage": advisory_text}` (or inject via standard hook response format).
- **Target Files & Work Packages:**
  - **WP1: Enhance `scripts/loop_detector.py` & Update Tests**
    - File: `scripts/loop_detector.py` (Current: 227 LOC, target: $\le 280$ LOC)
    - File: `tests/scripts/test_loop_detector.py` (Current: 195 LOC, target: $\le 260$ LOC)
    - Verification: `poetry run pytest tests/scripts/test_loop_detector.py`
  - **WP2: Documentation & Guidelines Alignment**
    - File: `docs/engineering/guidelines/document/task_workflow_guideline.md`
    - File: `.agents/AGENTS.md` (Update references in Section 5)
    - Verification: Full QA run (`run_qa.py`)
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `scripts/loop_detector.py` | Script | 227 | +40 | Module stays well under 300 LOC (limit 400 LOC) |
  | `tests/scripts/test_loop_detector.py` | Test | 195 | +45 | Test stays well under 260 LOC (limit 400 LOC) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed
- [x] `scripts/loop_detector.py`: Added `_is_python_file`, `_check_broad_view_advisory`, and early multi-view advisory detection in `evaluate_tool_call()`.
- [x] `tests/scripts/test_loop_detector.py`: Added `test_loop_detector_broad_view_advisory` and `test_loop_detector_early_multi_view_advisory`.
- [x] `docs/engineering/guidelines/document/task_workflow_guideline.md`: Document loop detector advisory mechanism in `DOC-TSK-004`.
- [x] `.agents/AGENTS.md`: Update orientation and anti-loop guidelines with explicit watchdog references.

### 3. Execution Log / Notes
- **WP1:** Implemented non-blocking early advisory checks in `scripts/loop_detector.py`. Verified that unconstrained broad views (>100 lines) and early multi-views (3+ times without edit) emit helpful AST hints without blocking tool execution. Added unit test cases to `tests/scripts/test_loop_detector.py` (9 tests passing). Preflight static checks cleanly passed. Committed in `feat(scripts): enhance loop detector with non-blocking AST advisories (WP1)`.
- **WP2:** Documented `DOC-TSK-004` (Anti-Loop Watchdog and Proactive AST Advisories) in `task_workflow_guideline.md` and updated Section 5 of `.agents/AGENTS.md`. Checked preflight static analysis and compliance.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] Unit Tests: `poetry run pytest tests/scripts/test_loop_detector.py`
- [x] Static Code Analysis: `poetry run python run_qa.py --preflight`

### 2. Live Hook Protocol & Scenario Verification Matrix
| Scenario | Tool Call Payload | Expected Behavior | Hook Output / Response | Status |
| :--- | :--- | :--- | :--- | :--- |
| **1. Targeted Slice ($\le 80$ LOC)** | `game_config.py` (L1–L50) | Silent pass (`decision: allow`, no advisory) | `{"decision": "allow"}` | Pass |
| **2. Broad Slice ($>100$ LOC)** | `game_config.py` (L1–L150) | Allow with targeted definition advisory | `{"decision": "allow", "advisory": "[ADVISORY: BROAD_VIEW] Broad line slice (150 lines) requested on large Python file. Consider querying specific definitions or bodies directly: 'poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py body <module> <func>'."}` | Pass |
| **3. Full File Unbounded Read** | `game_config.py` (no `StartLine`/`EndLine`) | Allow with architecture / symbol search advisory | `{"decision": "allow", "advisory": "[ADVISORY: BROAD_VIEW] Full file inspection requested on large Python file (254 LOC). If mapping architecture or symbols, consider targeted alternatives: 'poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py map [pkg]' or 'inspect_ast.py find <symbol>'."}` | Pass |
| **4. Markdown / Document Exemption** | `task_workflow_guideline.md` (L1–L140) | Completely exempt from file thrashing | `{"decision": "allow"}` | Pass |
| **5. Multi-View Early Advisory** | 4 different slices on `game_config.py` without edits | Slices 1–3 silent; Call 4 emits early non-blocking advisory | **Calls 1–3:** `{"decision": "allow"}`<br>**Call 4:** `{"decision": "allow", "advisory": "[ADVISORY: MULTI_VIEW] 'game_config.py' has been viewed 4 times in this session without edits. To inspect whole method bodies directly without paging, consider: 'poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py body <module> <func>' or proceed with code modifications."}` | Pass |
| **6. Emergency Hard Deny ($\ge 7$ views)** | Continuous reading on same file without edits | Reaching threshold blocks runaway loop with actionable AST hints | `{"decision": "deny", "reason": "[LOOP_PREVENTION_HOOK]: You have executed 'view_file' on 'src/pacframework/core/engine/game_config.py' 7 times without intervening code modifications. Execution is blocked to prevent runaway loops. Please use targeted AST tools: 'poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py body/map/impact', apply code edits, or request user feedback."}` | Pass |
| **7. Reset on Code Edit** | `replace_file_content` followed by `view_file` | Code edit clears history cache; subsequent view is silent | `Edit call: {"decision": "allow"}`<br>`View call after edit: {"decision": "allow"}` | Pass |
| **8. 3x Identical Line Slice** | 3x `game_config.py` (L10–L25) | Slices 1–2 allowed; 3rd identical slice blocked | **Slices 1–2:** `{"decision": "allow"}`<br>**Slice 3:** `{"decision": "deny", "reason": "[LOOP_PREVENTION_HOOK]: ... 3 times without intervening code modifications ... Please use targeted AST tools ..."}` | Pass |

### 3. Compliance Check
- [x] Standard Antigravity hook schema respected.

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **Turns & Steps:** TBD
- **Tool Distribution:** TBD
- **Code Churn:** TBD

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:** TBD
- **Inspection Loops:** TBD

### 3. Detected Recurrences & Lessons Evaluated
- TBD

### 4. Actionable Lessons Learned for Repository
- **Meta-Test Compliance Decoration for Harness Guidelines:** When defining new guideline rules of `Type: Test` (such as `DOC-TSK-004-C-01`), the compliance meta-test `test_guideline_coverage.py` strictly verifies that a test file under `tests/compliance/` contains the exact check ID marker `@pytest.mark.compliance("...")`. Script tests under `tests/scripts/` alone do not satisfy this meta-gate; always link or declare a companion compliance test under `tests/compliance/document/` or `tests/compliance/architecture/` upfront.
- **Two-Tier Anti-Loop Watchdog Architecture:** Designing harness hooks with early non-blocking advisories (`{"decision": "allow", "advisory": ...}`) at lower thresholds ($\ge 3$ views) paired with hard emergency denial (`decision: deny`) at higher thresholds ($\ge 6$ views) eliminates false-positive agent disruption during complex multi-method exploration while preserving the safety net against infinite loops.

---

## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-211-logs.zip`.
- [ ] Update the `Execution Logs Archive` link.
- [ ] Commit the completed task markdown file and the zipped logs archive.
