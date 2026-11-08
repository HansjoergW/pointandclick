# ASE Compliance CLI & Framework: User & Developer Guide

## 1. Introduction

`ase-compliance` is a dedicated static analysis tool and guideline verification framework for Agentic Software Engineering. It behaves similarly to modern linters (`ruff`, `pyright`, `eslint`), offering:
- Sub-second feedback loops.
- Actionable, token-efficient compiler diagnostics: `path:line:col: [RULE-ID] (severity) message -> Suggestion: ...`.
- Native support for configuration via `pyproject.toml`.
- Extensible custom rule authoring with composable lifecycle hooks and auto-generated documentation.

---

## 2. Installation & Configuration

### 2.1 Installation
`ase-compliance` is integrated as a project dependency (or local dev tool):
```bash
poetry add --group dev ase-compliance
```
*(Or during local prototyping: available directly via `poetry run python -m tools.ase_compliance` or CLI script entrypoint).*

### 2.2 Configuration in `pyproject.toml`
Configure global settings, paths to custom rules, exclusions, and per-rule options directly in `pyproject.toml` under `[tool.ase-compliance]`:

```toml
[tool.ase-compliance]
# Extra directories containing project-specific custom rule classes
rule_paths = ["rules/compliance", "tools/ase_compliance/builtin_rules"]

# Optional custom category definitions extending framework defaults (architecture, code, docs, tests, project)
categories = [
    { id = "game", description = "Point & Click narrative, scene schema, and asset rules" },
    { id = "designer", description = "PySide6 PAC Designer specific guidelines" }
]

# File patterns to exclude from scanning
exclude = [
    "build/**",
    ".git/**",
    "demo_game/assets/**",
    "docs/engineering/tasks/archive/**",
    "tests/fixtures/**"
]

# Default output format: "text" | "json" | "sarif"
format = "text"

# Global severity threshold for exit code: "error" (default) or "warning"
fail_on = "error"

# Per-Rule Configurations & Parameter Overrides
[tool.ase-compliance.rules]
# Builtin code rules
"CDE-PYT-018" = { enabled = true, severity = "error", max_lines = 400 }
"CDE-TST-011" = { enabled = true, severity = "error", max_lines = 400 }

# Builtin doc rules
"DOC-TSK-001" = { enabled = true, severity = "error" }

# Project-specific custom rules
"DES-ARC-001" = { enabled = true, severity = "error" }
"DES-ARC-003" = { enabled = true, severity = "error", scenes_dir = "demo_game/assets/data/scenes" }
"ARC-LAY-005" = {
    enabled = true,
    severity = "error",
    allowed_dependencies = {
        "pacframework.core" = ["pacframework.exceptions"],
        "pacframework.presentation" = ["pacframework.core", "pacframework.exceptions"],
        "pacframework.cli" = ["pacframework.core", "pacframework.presentation"]
    }
}
```

---

## 3. CLI Usage

The CLI provides commands for checking files, exploring rules, and exporting documentation.

### 3.1 Running Compliance Checks

#### Full Project Scan
```bash
poetry run ase-compliance check
```

#### Scan Specific Files or Directories
When scanning a single file, only file-level hooks (`check_text` and `check_ast`) run, returning feedback in **< 10ms**:
```bash
poetry run ase-compliance check src/pacframework/
poetry run ase-compliance check src/pacframework/core/scene/scene_manager.py
```

#### Filter by Rule Category
Scan only architectural or documentation rules:
```bash
poetry run ase-compliance check --category architecture
poetry run ase-compliance check --category code,docs
```

#### Filter by Specific Rule IDs
```bash
poetry run ase-compliance check --rule CDE-PYT-018
poetry run ase-compliance check --rules CDE-PYT-018,ARC-LAY-005,DES-ARC-001
```

#### Combine Target Paths and Rules
```bash
poetry run ase-compliance check src/pacframework/core/ --rule ARC-LAY-005
```

---

### 3.2 Discovering Rules

List all discovered rules, their categories, descriptions, and enablement status:
```bash
poetry run ase-compliance list-rules
```

Filter list by category:
```bash
poetry run ase-compliance list-rules --category designer
```

Display detailed inspection of a specific rule (including checks and examples):
```bash
poetry run ase-compliance show-rule DES-ARC-001
```

---

### 3.3 Documentation Synchronization & Generation

Each rule embeds its machine-readable metadata and checklist items. You can generate or verify guideline documentation automatically:

```bash
# Print Markdown documentation for all rules in a category
poetry run ase-compliance docs --category designer

# Generate or update markdown guidelines under docs/engineering/guidelines/
poetry run ase-compliance docs --write docs/engineering/guidelines/

# Verify that guidelines documentation matches rule implementations (CI check)
poetry run ase-compliance docs --verify docs/engineering/guidelines/
```

---

## 4. Authoring Rules: Composable Lifecycle Hooks

Rules implement `BaseRule`. Depending on what a guideline requires, you can implement one or more of the following lifecycle hooks:
- `check_text(context: FileContext)`: Runs on raw lines/strings across any file format (`.py`, `.md`, `.json`, `.yaml`).
- `check_ast(context: ASTContext)`: Runs on parsed syntax trees for `.py` files.
- `check_project(context: ProjectContext)`: Runs during the workspace pass for cross-file consistency, index sync, or cycles.

For simple single-purpose rules, convenience classes `TextFileRule`, `ASTFileRule`, and `ProjectRule` are also provided.

---

### 4.1 Example 1: Pure AST Rule (`DES-ARC-001` Layer & Package Isolation)

```python
"""Rule: DES-ARC-001 Layer & Package Isolation."""

import ast
from pathlib import Path
from tools.ase_compliance.core.context import ASTContext
from tools.ase_compliance.core.rule import ASTFileRule, CheckItem, RuleMetadata, Severity, Violation


class DesignerLayerIsolationRule(ASTFileRule):
    metadata = RuleMetadata(
        id="DES-ARC-001",
        title="Layer & Package Isolation",
        description="The pacdesigner package must remain strictly isolated from pacframework. pacframework and demo_game must NEVER import any symbol from pacdesigner.",
        category="designer",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="DES-ARC-001-C-01",
                description="No file in src/pacframework/ or demo_game/ imports pacdesigner.",
                check_type="Static",
                reference="DesignerLayerIsolationRule",
            ),
        ],
        rationale="Prevents circular dependencies and GUI framework leaks into the headless game engine.",
        bad_example="from pacdesigner.canvas import CanvasWidget",
        good_example="from pacframework.core.scene.scene_manager import SceneManager",
    )

    def applies_to(self, file_path: Path) -> bool:
        path_str = file_path.as_posix()
        return "src/pacframework/" in path_str or "demo_game/" in path_str

    def check_ast(self, context: ASTContext) -> list[Violation]:
        violations: list[Violation] = []

        for node in ast.walk(context.tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name.startswith("pacdesigner"):
                        violations.append(
                            Violation(
                                rule_id=self.metadata.id,
                                file_path=context.file_path,
                                line=node.lineno,
                                column=node.col_offset,
                                message="Illegal import of 'pacdesigner' inside framework/game code.",
                                severity=self.metadata.default_severity,
                                suggestion="Decouple logic using protocols or move designer-specific code to pacdesigner.",
                            )
                        )
            elif isinstance(node, ast.ImportFrom) and node.module:
                if node.module.startswith("pacdesigner"):
                    violations.append(
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset,
                            message=f"Illegal import from '{node.module}' inside framework/game code.",
                            severity=self.metadata.default_severity,
                            suggestion="Invert the dependency using an observer, event bus, or engine protocol.",
                        )
                    )

        return violations
```

---

### 4.2 Example 2: Combined Multi-Faceted Rule (`DES-ARC-003` Flow Coordinates & Scene Integrity)

This example demonstrates how a single rule checks multiple points from its guideline checklist using both `check_text` (formatting) and `check_project` (cross-file asset verification):

```python
"""Rule: DES-ARC-003 Flow Coordinates Persistence & Scene Asset Integrity."""

import re
from pathlib import Path
import yaml
from tools.ase_compliance.core.context import FileContext, ProjectContext
from tools.ase_compliance.core.rule import BaseRule, CheckItem, RuleMetadata, Severity, Violation


class ScenePersistenceRule(BaseRule):
    metadata = RuleMetadata(
        id="DES-ARC-003",
        title="Flow Coordinates Persistence & Scene Integrity",
        description="Scene YAML coordinate lists must use compact flow sequences, and referenced background assets must exist on disk.",
        category="designer",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="DES-ARC-003-C-01",
                description="Coordinate lists in YAML use compact flow sequence style [x, y].",
                check_type="Static",
                reference="ScenePersistenceRule.check_text",
            ),
            CheckItem(
                id="DES-ARC-003-C-02",
                description="Background images referenced in scene files exist in demo_game/assets/.",
                check_type="Static",
                reference="ScenePersistenceRule.check_project",
            ),
        ],
        rationale="Keeps scene definitions human-readable and prevents runtime asset loading errors.",
        bad_example="waypoints:\n  - 100\n  - 200",
        good_example="waypoints:\n  - [100, 200]",
    )

    def applies_to(self, file_path: Path) -> bool:
        return file_path.suffix in {".yaml", ".yml"} and "scenes" in file_path.as_posix()

    # --- Check 1: Text-level inspection (Flow format regex) ---
    def check_text(self, context: FileContext) -> list[Violation]:
        violations: list[Violation] = []
        # Detect multiline block-sequence coordinates like:
        # - x
        #   y
        multiline_coord_pattern = re.compile(r"^\s*-\s*\d+\s*$", re.MULTILINE)

        for line_no, line in enumerate(context.lines, start=1):
            if multiline_coord_pattern.match(line):
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=line_no,
                        column=1,
                        message="Coordinate item appears as multiline block sequence instead of flow format '[x, y]'.",
                        severity=self.metadata.default_severity,
                        suggestion="Use flow sequence format '[<x>, <y>]'.",
                    )
                )
        return violations

    # --- Check 2: Project-level inspection (Asset cross-reference) ---
    def check_project(self, context: ProjectContext) -> list[Violation]:
        violations: list[Violation] = []
        scenes_dir = context.workspace_root / self.config.get(
            "scenes_dir", "demo_game/assets/data/scenes"
        )
        assets_dir = context.workspace_root / "demo_game/assets"

        if not scenes_dir.exists():
            return []

        for scene_file in scenes_dir.glob("*.yaml"):
            try:
                data = yaml.safe_load(scene_file.read_text(encoding="utf-8"))
            except Exception:
                continue

            bg = data.get("background", {}).get("image")
            if bg:
                expected_asset = assets_dir / bg
                if not expected_asset.exists():
                    violations.append(
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=scene_file,
                            line=1,
                            column=1,
                            message=f"Referenced background asset '{bg}' does not exist under {assets_dir}.",
                            severity=self.metadata.default_severity,
                            suggestion=f"Verify that '{bg}' is placed in {assets_dir}.",
                        )
                    )
        return violations
```

---

## 5. Output Interpretation & Agent Best Practices

When `ase-compliance` finds issues, it outputs standard single-line diagnostics:

```text
src/pacframework/core/scene/scene_manager.py:18:1: [DES-ARC-001] (error) Illegal import of 'pacdesigner' inside framework/game code. -> Suggestion: Decouple logic using protocols or move designer-specific code to pacdesigner.
demo_game/assets/data/scenes/office.yaml:45:3: [DES-ARC-003] (error) Coordinate item appears as multiline block sequence instead of flow format '[x, y]'. -> Suggestion: Use flow sequence format '[<x>, <y>]'.
```

### Tips for AI Coding Agents:
1. **Jump Directly to File and Line**: Fix the issue at the designated line rather than inspecting test harnesses or test assertion files.
2. **Follow the Suggestion**: The `-> Suggestion:` clause gives immediate architectural guidance on the intended remediation.
3. **Run Targeted Verification**: When addressing a single failure, rerun only that rule on the affected file to confirm the fix within milliseconds:
   ```bash
   poetry run ase-compliance check src/pacframework/core/scene/scene_manager.py --rule DES-ARC-001
   ```
