---
id: TASK-098
title: Concept for Centralized ASE Rules Repository and Executable Guideline Architecture
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: Architectural concept and design specification for a centralized, reusable ASE Framework Rules Repository (ase-rules / pytest-ase) where compliance tests, rule metadata, and guideline generation form a single source of truth across multiple projects.
tags: [task, concept, architecture, ase-framework, compliance-rules, pytest-plugin, doc-generator]
conversation_id: "94e50578-3be3-4a4b-90a4-0ad6f64d07d3"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-098: Concept for Centralized ASE Rules Repository and Executable Guideline Architecture

## metadata
- **Status:** PLANNED
- **Task Type:** FEATURE_IMPLEMENTATION (Conceptual & Architectural Design)
- **References:**
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `94e50578-3be3-4a4b-90a4-0ad6f64d07d3`
  - **Design & Thought Log:** [TASK-098-thoughts.md](../../../scratch/TASK-098-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-098-logs.zip](./TASK-098-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Design an architectural concept for managing ASE Framework engineering rules, compliance tests, and documentation across multiple repositories from a single, centralized source of truth (`ase-rules` repository / package). 

In this architecture, **each rule is defined as an executable Python module** containing:
1. **Structured Metadata:** Rule ID, Title, Category, Enforcement Type (`tool`, `test`, `agent_judge`), Description, Good/Bad Examples, and Rationale.
2. **Deterministic Check / Compliance Test:** The actual Pytest test function, AST visitor, or file scanner verifying the rule.
3. **Documentation Generator:** Method/schema to automatically render compliant Markdown files under `docs/engineering/guidelines/` in consuming projects.

Consuming projects select rules/profiles via declarative configuration (e.g., in `pyproject.toml` or `ase_config.yaml`) without copying test code.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Core Abstraction & Rule Model:**
  - Define the base class/protocol `BaseRule` and data model `RuleMetadata` (ID, prefix, title, enforcement type, description, examples, tags).
  - Define standard interfaces for test execution (`rule.verify(project_context: ProjectContext)`) and documentation export (`rule.render_markdown()`).
- [ ] **Standardized Project Context Interface (`ProjectContext`):**
  - Define how consuming projects supply their repository structure to generic rules (e.g. `src_dir`, `docs_dir`, `architecture_layers`, `coverage_thresholds`).
- [ ] **Pytest Discovery & Plugin Mechanism:**
  - Define how `pytest` in consuming projects automatically discovers and executes active rules from the centralized package without boilerplate test files.
- [ ] **CLI Documentation Synchronizer:**
  - Specify the CLI command (e.g. `ase-cli sync-guidelines` or `ase generate-docs`) that scans enabled rules and renders synchronized Markdown files under `docs/engineering/guidelines/`.
- [ ] **Packaging, Versioning & Profiles:**
  - Specify standard rule profiles (e.g. `python-core`, `clean-architecture`, `markdown-docs`, `agent-safety`).
  - Define the dependency model (e.g. `poetry add git+https://github.com/org/ase-rules.git@v1.0.0`).

### 3. Architecture & Design Specification (The "Design-Freeze")

#### A. Central Rule Definition Pattern (`ase_rules.core.BaseRule`)
```python
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Protocol

class EnforcementType(str, Enum):
    TOOL = "tool"
    TEST = "test"
    AGENT_JUDGE = "agent_judge"

@dataclass(frozen=True, kw_only=True)
class RuleMetadata:
    id: str
    title: str
    prefix: str
    enforcement: EnforcementType
    description: str
    rationale: str
    good_example: str
    bad_example: str
    tags: list[str]

class ComplianceRule(Protocol):
    metadata: RuleMetadata
    
    def verify(self, *, context: "ProjectContext") -> list[str]:
        """Execute compliance check and return list of violation messages."""
        ...
        
    def render_markdown(self) -> str:
        """Render standard guideline markdown section."""
        ...
```

#### B. Project Configuration in Consuming Repositories (`pyproject.toml`)
```toml
[tool.ase]
profiles = [
    "python-strict",
    "clean-architecture",
    "markdown-frontmatter"
]
enabled_rules = [
    "COD-PYT-004",  # Keyword-only arguments
    "CDE-TST-005",  # Multi-level coverage
    "DOC-GEN-002",  # YAML Frontmatter
]
disabled_rules = []

[tool.ase.context]
src_root = "src/pacframework"
docs_root = "docs"
min_total_coverage = 90.0
min_module_coverage = 80.0
layers = ["core", "presentation", "rendering", "cli"]
```

#### C. Two-Way Execution Flow
1. **Verification Phase (`pytest` / `run_qa.py`):**
   - The `pytest-ase` plugin reads `[tool.ase]` and dynamically generates parameterized test cases for all enabled rules against the active workspace.
2. **Documentation Sync Phase (`ase sync-docs`):**
   - A CLI tool reads all active rule definitions and writes/updates `docs/engineering/guidelines/<category>/<rule_name>.md` to keep documentation 100% in sync with code checks.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Concept & Documentation Deliverables
- [ ] **Architecture Specifications**
  - [NEW] `docs/product/architecture/adr/ADR-010-centralized-ase-rules-and-executable-guidelines.md` (Optional)
- [ ] **Prototype / Scaffold Example**
  - Conceptual layout for `ase-rules` repository structure.

### 3. Execution Log / Notes
*(To be populated during execution)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] Review of conceptual interfaces and compliance with ASE Framework principles.

### 2. Compliance Check
- [ ] Adheres to Ubiquitous Language and standard guideline structures.

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation logs to `TASK-098-logs.zip`.
- [ ] Update `Execution Logs Archive` link in metadata.
- [ ] User manual review and commit.
