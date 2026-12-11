# ASE Compliance Framework: Detailed Architecture Document

## 1. Executive Summary & Design Vision

`ase-compliance` is an extensible, token-optimized static analysis engine designed specifically for Agentic Software Engineering (ASE) environments. 

In an agentic coding workflow, LLM agents repeatedly execute verification suites (pre-flight checks, quality gates, formatters, linters) to reach clean states. Traditional testing frameworks like `pytest` introduce severe inefficiencies when applied to static guidelines:
- Verbose test harness tracebacks and fixture setups obscure the real source location.
- Assertions consume hundreds to thousands of context tokens without actionable advice.
- Execution speed is throttled by test discovery, runtime fixture collection, and Python process imports.

`ase-compliance` solves this by introducing a **single-pass, contextual static analysis engine** combined with a **standardized compiler diagnostic output** (`file:line:col: [RULE-ID] (severity) message -> Suggestion: ...`).

Furthermore, `ase-compliance` formalizes the **Guideline-as-Code** pattern: every compliance rule is the canonical machine-readable single source of truth for its guideline ID, title, description, category, verification checks, and Markdown documentation (`render_as_markdown()`).

---

## 2. System Architecture & Components

```mermaid
flowchart TD
    subgraph Config["Configuration Layer"]
        Pyproject["pyproject.toml\n[tool.ase-compliance]"]
        CLIArgs["CLI Invocation Flags\n(--rule, --category, paths)"]
    end

    subgraph CoreEngine["Core Compliance Engine"]
        ConfigParser["Config & Registry Loader"]
        RuleRegistry["Rule Registry\n(Builtin + Project Custom)"]
        FileWalker["Target File Walker\n(Path matching & excludes)"]
        ContextFactory["Context Factory\n(Single-Pass AST & Text Cache)"]
        RuleRunner["Rule Execution Coordinator\n(Phase 1: File Hooks, Phase 2: Project Hooks)"]
    end

    subgraph RuleModel["Rule Hierarchy & Lifecycle Hooks"]
        RuleMeta["RuleMetadata & CheckItem\n(ID, Name, Description, Checks)"]
        BaseRule["BaseRule\n(check_text, check_ast, check_project,\nrender_as_markdown, to_dict)"]
        ConvenienceHelpers["Convenience Specializations\n(ASTFileRule, TextFileRule, ProjectRule)"]
    end

    subgraph Output["Output & Formatter Layer"]
        Formatter["Diagnostic Formatter"]
        TextOut["Compiler-style Stdout\n(Agent Actionable)"]
        JSONOut["Machine-readable JSON"]
        DocGen["Guideline Markdown Generator\n(ase-compliance docs)"]
    end

    Pyproject --> ConfigParser
    CLIArgs --> ConfigParser
    ConfigParser --> RuleRegistry
    ConfigParser --> FileWalker
    RuleRegistry --> BaseRule
    BaseRule -.-> ConvenienceHelpers
    RuleMeta --> BaseRule
    FileWalker --> ContextFactory
    RuleRegistry --> RuleRunner
    ContextFactory --> RuleRunner
    RuleRunner --> Formatter
    Formatter --> TextOut
    Formatter --> JSONOut
    RuleMeta --> DocGen
```

### 2.1 Component Responsibilities

1. **Configuration & Discovery Layer (`core/config.py`)**:
   - Parses `[tool.ase-compliance]` from `pyproject.toml` (or fallback config files).
   - Resolves target inclusions, global exclusions (e.g. `archive/**`, `build/**`), severity overrides, and rule configurations.
   - Dynamically discovers and loads project-specific rule classes from configured paths (e.g. `rules/compliance/`).

2. **Rule Registry (`core/registry.py`)**:
   - Manages known categories (built-in baseline: `architecture`, `code`, `docs`, `tests`, `project`, plus user-defined categories).
   - Registers rules by their globally unique `rule_id` (e.g., built-in `CDE-PYT-018`, project-specific `P-DES-ARC-001`) and enforces the `PROJECT_RULE_PREFIX = "P-"` namespace contract (`InvalidRuleIdNamespaceError` if a project rule omits `P-` or a built-in rule uses `P-`, checked across both `RuleMetadata.id` and all `CheckItem.id`s).
   - Introspects implemented hooks on each registered rule (`check_text`, `check_ast`, `check_project`) to plan optimal dispatch.
   - Filters active rules according to CLI filters (`--category`, `--rule`, `--rules`, `--severity`).

3. **AST & File Cache (`core/context.py`)**:
   - Reads files once and maintains cached AST structures and line index maps to prevent repetitive disk I/O.
   - Instantiates contextual objects:
     - `FileContext`: Raw text, path, lines, encoding, line offsets.
     - `ASTContext`: Inherits `FileContext`, parsed `ast.AST` tree, visitor utilities.
     - `ProjectContext`: Complete file tree, module dependency graph, index files, task repositories.

4. **Execution Coordinator (`core/engine.py`)**:
   - **Phase 1 (File Pass)**: Dispatches `check_text` (all files) and `check_ast` (`.py` files) on target files. When targeting a single file via CLI, only Phase 1 runs, providing millisecond-level turnaround.
   - **Phase 2 (Project Pass)**: Dispatches `check_project` across whole-project structures (cross-file references, cycles, index files).
   - Accumulates `Violation` instances.

5. **Diagnostic & Documentation Formatter (`core/reporter.py`)**:
   - Produces agent-optimized compiler diagnostics format:
     `{file}:{line}:{column}: [{rule_id}] ({severity}) {message} -> Suggestion: {suggestion}`
   - Supports export to JSON and SARIF for CI/CD integrations.
   - Provides a documentation generation command (`ase-compliance docs`) that calls `render_as_markdown()` on all registered rules to synchronize or verify `docs/engineering/guidelines/`.

---

## 3. The Hook-Based Rule Lifecycle (Multi-Faceted Checks)

Engineering guidelines rarely test only a single dimension. A single guideline (e.g. `P-DES-ARC-003` Scene Persistence) may require verifying:
1. Text formatting (YAML compact flow sequence `[x, y]`).
2. Schema consistency (YAML validates against `scene.schema.json`).
3. Cross-file / Project integrity (every sprite asset path referenced in the YAML exists in `assets/`).

Rather than forcing developers to split a single conceptual guideline into disconnected rule classes, `ase-compliance` uses a **Composable Hook Model**.

```mermaid
classDiagram
    class CheckItem {
        +str id
        +str description
        +str check_type
        +str reference
    }

    class RuleMetadata {
        +str id
        +str title
        +str description
        +str category
        +Severity default_severity
        +list~CheckItem~ checks
        +list~str~ tags
        +str rationale
        +str good_example
        +str bad_example
    }

    class BaseRule {
        +RuleMetadata metadata
        +dict config
        +applies_to(path: Path) bool
        +check_text(context: FileContext) list~Violation~
        +check_ast(context: ASTContext) list~Violation~
        +check_project(context: ProjectContext) list~Violation~
        +render_as_markdown() str
        +to_dict() dict
    }

    class ASTFileRule {
        +check_ast(context: ASTContext) list~Violation~
    }

    class TextFileRule {
        +check_text(context: FileContext) list~Violation~
    }

    class ProjectRule {
        +check_project(context: ProjectContext) list~Violation~
    }

    BaseRule <|-- ASTFileRule : Convenience
    BaseRule <|-- TextFileRule : Convenience
    BaseRule <|-- ProjectRule : Convenience
    BaseRule *-- RuleMetadata
    RuleMetadata *-- CheckItem
```

### 3.1 Data Structures & Hook Protocol

```python
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any


class Severity(str, Enum):
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


@dataclass(frozen=True)
class CheckItem:
    """Represents an atomic verification checklist entry from a guideline."""

    id: str  # e.g. "P-DES-ARC-003-C-01"
    description: str  # e.g. "Coordinate lists in YAML use compact flow sequence style."
    check_type: str = "Static"  # "Static", "Test", "Agent", "Tool"
    reference: str = ""  # Rule class or compliance test reference


@dataclass(frozen=True)
class RuleMetadata:
    """Canonical specification and metadata for a compliance rule."""

    id: str  # e.g. "P-DES-ARC-003"
    title: str  # e.g. "Flow Coordinates Persistence"
    description: str
    category: str  # "architecture", "code", "docs", "designer", etc.
    default_severity: Severity = Severity.ERROR
    checks: list[CheckItem] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    rationale: str = ""
    good_example: str = ""
    bad_example: str = ""


@dataclass(frozen=True)
class Violation:
    """Concrete violation detected during inspection."""

    rule_id: str
    file_path: Path
    line: int
    column: int
    message: str
    severity: Severity = Severity.ERROR
    suggestion: str | None = None

    def to_cli_string(self) -> str:
        s = f"{self.file_path}:{self.line}:{self.column}: [{self.rule_id}] ({self.severity.value}) {self.message}"
        if self.suggestion:
            s += f" -> Suggestion: {self.suggestion}"
        return s


class BaseRule:
    """Base interface for all compliance rules supporting composable lifecycle hooks."""

    metadata: RuleMetadata

    def __init__(self, config: dict[str, Any] | None = None) -> None:
        self.config = config or {}

    def applies_to(self, file_path: Path) -> bool:
        """Determines if this rule should inspect the given file path."""
        return True

    # --- Composable Lifecycle Hooks (Default to No-Op) ---

    def check_text(self, context: "FileContext") -> list[Violation]:
        """Hook 1: Inspect raw file content (runs on any file: .py, .md, .json, .yaml)."""
        return []

    def check_ast(self, context: "ASTContext") -> list[Violation]:
        """Hook 2: Inspect parsed Python AST (only runs if file is .py and syntax is valid)."""
        return []

    def check_project(self, context: "ProjectContext") -> list[Violation]:
        """Hook 3: Inspect whole-project graph, index files, or cross-file references."""
        return []

    def render_as_markdown(self) -> str:
        """Renders the rule into canonical Markdown for guidelines documentation."""
        meta = self.metadata
        md = [
            f"## {meta.id} {meta.title}",
            f"**Description:** {meta.description}",
        ]
        if meta.rationale:
            md.extend(["", f"**Rationale:** {meta.rationale}"])

        if meta.checks:
            md.extend(
                [
                    "",
                    "### Checklist",
                    "| ID | Description | Type | Reference |",
                    "| :--- | :--- | :--- | :--- |",
                ]
            )
            for c in meta.checks:
                md.append(f"| {c.id} | {c.description} | {c.check_type} | {c.reference} |")

        if meta.bad_example or meta.good_example:
            md.extend(["", "### Examples"])
            if meta.bad_example:
                md.extend(["❌ **Incorrect:**", "```python", meta.bad_example.strip(), "```"])
            if meta.good_example:
                md.extend(["✅ **Correct:**", "```python", meta.good_example.strip(), "```"])

        return "\n".join(md)
```

---

## 4. Why Different Contexts & Convenience Specializations?

The distinction between `FileContext`, `ASTContext`, and `ProjectContext` is rooted in **data scope** and **execution lifecycle**:

1. **`FileContext` (Raw Content & Text Metrics)**:
   - Contains path, text lines, line count, encoding.
   - Available for *all* files (`.py`, `.md`, `.json`, `.yaml`).
   - Zero parsing overhead.

2. **`ASTContext` (Python Syntax Trees)**:
   - Inherits `FileContext`, adds `ast.AST` parse tree, docstring parser, and node visitor dispatchers.
   - Only constructed for `.py` files with valid syntax.
   - Shared across all AST rules via single-pass composite visitors.

3. **`ProjectContext` (Workspace Graph & Index Cache)**:
   - Contains the workspace file tree, dependency graph, index cache (`code_index.json`, `test_index.json`), and task manifests.
   - Executed once in an aggregated phase after file-level scanning.

### Convenience Base Classes
For simple rules that only ever check one specific phase, thin convenience base classes simplify authoring:
- `TextFileRule`: Override `check_text` only.
- `ASTFileRule`: Override `check_ast` only.
- `ProjectRule`: Override `check_project` only.

For **composite rules** that combine multiple checks (e.g. text formatting + cross-file asset validation), developers inherit directly from `BaseRule` and implement multiple hooks under the **same rule ID**.

---

## 5. Execution Lifecycle & Performance Optimization

```mermaid
sequenceDiagram
    autonumber
    participant CLI as CLI / run_qa.py
    participant Coord as Execution Coordinator
    participant Cache as File & AST Cache
    participant Rule as Registered Rules
    participant Rep as Reporter

    CLI->>Coord: Run check(targets, filters)
    Coord->>Coord: Discover matching files
    
    rect rgb(240, 245, 255)
        Note over Coord,Rule: Phase 1: File-Level Hooks (check_text, check_ast)
        loop For each target file
            Coord->>Cache: Load FileContext
            loop Rules with check_text
                Coord->>Rule: check_text(FileContext)
                Rule-->>Coord: Violations
            end
            opt If file is .py
                Coord->>Cache: Load ASTContext (parsed once)
                loop Rules with check_ast (Composite Visitor)
                    Coord->>Rule: check_ast(ASTContext)
                    Rule-->>Coord: Violations
                end
            end
        end
    end

    rect rgb(245, 255, 240)
        Note over Coord,Rule: Phase 2: Project-Level Hooks (check_project)
        opt If running full or multi-file scan
            Coord->>Cache: Build ProjectContext (Cross-file graph)
            loop Rules with check_project
                Coord->>Rule: check_project(ProjectContext)
                Rule-->>Coord: Violations
            end
        end
    end

    Coord->>Rep: Format accumulated violations
    Rep-->>CLI: Actionable compiler diagnostics (exit code)
```

### 5.1 Single-Pass AST Visiting
Running 50 independent AST visitors across 200 files would result in 10,000 AST traversals. `ase-compliance` employs a **Composite AST Visitor** per file:
1. All active rules implementing `check_ast` for a target file are registered with a composite visitor.
2. A single composite `ast.NodeVisitor` walks the file's AST once, dispatching relevant nodes to listening rules.
3. This achieves $\mathcal{O}(N_{\text{files}} \times \text{Nodes})$ complexity, scanning hundreds of files in < 500 ms.

### 5.2 Single-File Instant Turnaround
When an agent or developer edits a single file, invoking:
```bash
ase-compliance check src/pacframework/core/scene/scene_manager.py
```
only executes Phase 1 file hooks (`check_text` and `check_ast`) for that specific file. It completely bypasses whole-project graph generation, giving an immediate response in **< 10 milliseconds**.


---

## 6. Future Capabilities Roadmap

While the initial prototype focuses on fast detection, token-optimized diagnostics, and Guideline-as-Code metadata, two advanced static analysis capabilities are planned for upcoming iterations:

### 6.1 In-File Suppression (`# ase-compliance: disable=RULE-ID`)

In mature linter ecosystems, developers occasionally require targeted local exceptions for legacy code or exotic constructs (similar to `# noqa: E501` in Ruff or `# type: ignore` in Pyright).

#### Architecture & Safety Guardrails
- **Syntax**: Comment-based directive with mandatory rule ID:
  ```python
  # ase-compliance: disable=CDE-PYT-018
  # ase-compliance: disable=P-DES-ARC-001 reason="Temporary bridge during refactoring"
  ```
- **Context Filtering**: During the Phase 1 file pass, the `FileContext` scans line comments for suppression directives and builds a per-line suppression map. Any violation emitted for a suppressed line/rule is filtered out before reporting.
- **Agent Safety Policy (Anti-Circumvention)**:
  - In an autonomous agent environment, unconstrained suppression creates a risk that an agent adds suppression comments rather than fixing violations.
  - Therefore, the configuration will support `allow_inline_suppression = false` (or require an audit flag) to prevent unauthorized suppressions in agentic pipelines.

### 6.2 Automated Fixes (`ase-compliance check --fix`)

Similar to `ruff check --fix`, deterministic rule violations can be safely resolved automatically.

#### Architecture
- **Fix Provider Protocol**:
  Rules that support automated remediation implement an optional `fix()` hook or return an atomic `Replacement` dataclass alongside the `Violation`:
  ```python
  @dataclass(frozen=True)
  class Fix:
      file_path: Path
      start_line: int
      start_col: int
      end_line: int
      end_col: int
      replacement_text: str


  @dataclass(frozen=True)
  class Violation:
      # ...
      fix: Fix | None = None
```
- **Application Engine**:
  When invoked with `--fix`, the engine sorts replacements in reverse file-offset order and applies edits atomically, re-verifying file syntax before writing changes to disk.
- **Ideal Candidate Rules for Autofix**:
  - `P-DES-ARC-003`: Automatically converting block-sequence YAML coordinates into flow sequence `[x, y]`.
  - `DOC-TSK-001`: Auto-populating missing frontmatter metadata keys in planned tasks.
  - `CDE-PYT-005`: Rewriting `os.path.join` calls to Pathlib `/` operators.
