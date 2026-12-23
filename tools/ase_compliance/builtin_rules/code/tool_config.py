"""Rule CDE-PYT-020: Tooling configuration compliance for Ruff, Pyright, and metrics."""

import tomllib
from pathlib import Path

from tools.ase_compliance.core.context import FileContext
from tools.ase_compliance.core.rule import (
    CheckItem,
    RuleMetadata,
    Severity,
    TextFileRule,
    Violation,
)


class ToolingConfigComplianceRule(TextFileRule):
    """Enforces that pyproject.toml correctly configures Ruff lint/format, Pyright, and metrics limits."""

    metadata = RuleMetadata(
        id="CDE-PYT-020",
        title="Tooling Configuration Compliance",
        description="Verify tool configurations in pyproject.toml against engineering guidelines.",
        category="code",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-PYT-020-C-01",
                description="Ruff lint configuration enforces mandatory rules without shadowed ignores.",
                check_type="Static",
                reference="ToolingConfigComplianceRule",
            ),
            CheckItem(
                id="CDE-PYT-020-C-02",
                description="Ruff format configuration adheres to 120 line length and double quotes.",
                check_type="Static",
                reference="ToolingConfigComplianceRule",
            ),
            CheckItem(
                id="CDE-PYT-020-C-03",
                description="Pyright configuration is defined with extraPaths and dev dependency.",
                check_type="Static",
                reference="ToolingConfigComplianceRule",
            ),
            CheckItem(
                id="CDE-PYT-006-C-06",
                description="Ruff complexity rules and metrics thresholds configured (McCabe <= 12, max-args = 0).",
                check_type="Static",
                reference="ToolingConfigComplianceRule",
            ),
        ],
        rationale=(
            "Guarantees that static analysis, linters, and formatting remain strictly configured across branches."
        ),
        bad_example="pyproject.toml with missing PLR rules or relaxed complexity limits",
        good_example="pyproject.toml with strictly enforced McCabe and Ruff metrics rules",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        return file_path.as_posix() == "pyproject.toml"

    def _check_lint_limits(
        self,
        *,
        file_path: Path,
        lint_table: dict[str, object],
        violations: list[Violation],
    ) -> None:
        mccabe_table = lint_table.get("mccabe", {})
        if isinstance(mccabe_table, dict) and mccabe_table.get("max-complexity", 999) > 12:
            violations.append(
                Violation(
                    rule_id=self.metadata.id,
                    file_path=file_path,
                    line=1,
                    column=1,
                    message="[CDE-PYT-006-C-06] tool.ruff.lint.mccabe.max-complexity must be <= 12.",
                )
            )

        pylint_table = lint_table.get("pylint", {})
        if not isinstance(pylint_table, dict):
            return
        limit_checks: tuple[tuple[str, bool, str], ...] = (
            (
                "max-positional-args",
                pylint_table.get("max-positional-args", -1) != 0,
                "[CDE-PYT-006-C-06] tool.ruff.lint.pylint.max-positional-args must be 0.",
            ),
            (
                "max-branches",
                pylint_table.get("max-branches", 999) > 12,
                "[CDE-PYT-006-C-06] tool.ruff.lint.pylint.max-branches must be <= 12.",
            ),
            (
                "max-statements",
                pylint_table.get("max-statements", 999) > 50,
                "[CDE-PYT-006-C-06] tool.ruff.lint.pylint.max-statements must be <= 50.",
            ),
            (
                "max-nested-blocks",
                pylint_table.get("max-nested-blocks", 999) > 4,
                "[CDE-PYT-006-C-06] tool.ruff.lint.pylint.max-nested-blocks must be <= 4.",
            ),
        )
        for _key, is_invalid, msg in limit_checks:
            if is_invalid:
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=file_path,
                        line=1,
                        column=1,
                        message=msg,
                    )
                )

    def check_text(self, *, context: FileContext) -> list[Violation]:
        violations: list[Violation] = []
        try:
            pyproject = tomllib.loads(context.content)
        except Exception as e:
            violations.append(
                Violation(
                    rule_id=self.metadata.id,
                    file_path=context.file_path,
                    line=1,
                    column=1,
                    message=f"Failed to parse pyproject.toml: {e}",
                )
            )
            return violations

        tool_table = pyproject.get("tool", {})
        ruff_table = tool_table.get("ruff", {})
        lint_table = ruff_table.get("lint", {})

        # Preview mode
        if lint_table.get("preview") is not True:
            violations.append(
                Violation(
                    rule_id=self.metadata.id,
                    file_path=context.file_path,
                    line=1,
                    column=1,
                    message="[CDE-PYT-020-C-01] tool.ruff.lint.preview must be true to enforce PLR1702.",
                )
            )

        select_set = set(lint_table.get("select", []))
        mandatory_select_rules = {
            "E",
            "F",
            "W",
            "I",
            "UP",
            "B",
            "SIM",
            "RUF",
            "complex-structure",
            "too-many-branches",
            "too-many-statements",
            "too-many-positional-arguments",
            "too-many-nested-blocks",
            "PTH",
            "verbose-raise",
            "error-instead-of-exception",
            "pytest-composite-assertion",
        }
        missing_select = mandatory_select_rules - select_set
        if missing_select:
            violations.append(
                Violation(
                    rule_id=self.metadata.id,
                    file_path=context.file_path,
                    line=1,
                    column=1,
                    message=(
                        f"[CDE-PYT-020-C-01] Missing mandatory rules in tool.ruff.lint.select: {sorted(missing_select)}"
                    ),
                )
            )

        ignore_set = set(lint_table.get("ignore", []))
        shadowed = mandatory_select_rules.intersection(ignore_set)
        if shadowed:
            violations.append(
                Violation(
                    rule_id=self.metadata.id,
                    file_path=context.file_path,
                    line=1,
                    column=1,
                    message=(
                        f"[CDE-PYT-020-C-01] Mandatory rules are shadowed in tool.ruff.lint.ignore: {sorted(shadowed)}"
                    ),
                )
            )

        self._check_lint_limits(file_path=context.file_path, lint_table=lint_table, violations=violations)

        # Format
        format_table = ruff_table.get("format", {})
        if ruff_table.get("line-length") != 120 or format_table.get("quote-style") != "double":
            violations.append(
                Violation(
                    rule_id=self.metadata.id,
                    file_path=context.file_path,
                    line=1,
                    column=1,
                    message=(
                        "[CDE-PYT-020-C-02] tool.ruff must specify line-length=120 and format.quote-style='double'."
                    ),
                )
            )

        # Pyright
        pyright_table = tool_table.get("pyright", {})
        extra_paths = pyright_table.get("extraPaths", [])
        if "src" not in extra_paths:
            violations.append(
                Violation(
                    rule_id=self.metadata.id,
                    file_path=context.file_path,
                    line=1,
                    column=1,
                    message="[CDE-PYT-020-C-03] tool.pyright.extraPaths must contain 'src'.",
                )
            )
        dev_deps = tool_table.get("poetry", {}).get("group", {}).get("dev", {}).get("dependencies", {})
        if "pyright" not in dev_deps:
            violations.append(
                Violation(
                    rule_id=self.metadata.id,
                    file_path=context.file_path,
                    line=1,
                    column=1,
                    message="[CDE-PYT-020-C-03] pyright must be listed in tool.poetry.group.dev.dependencies.",
                )
            )

        return violations
