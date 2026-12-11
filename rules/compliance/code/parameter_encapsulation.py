"""Rule P-CDE-PYT-007: Geometric and positional parameter encapsulation."""

import ast
from pathlib import Path

from tools.ase_compliance.core.config_loader import ParameterEncapsulationConfig, get_parameter_encapsulation_config

from tools.ase_compliance.core.context import ASTContext
from tools.ase_compliance.core.rule import (
    ASTFileRule,
    CheckItem,
    RuleMetadata,
    Severity,
    Violation,
)

FORBIDDEN_PARAM_PAIRS = [
    ({"x", "y"}, "Coordinate pair (x, y) must be encapsulated in a Point object"),
    ({"width", "height"}, "Dimension pair (width, height) must be encapsulated in a Dimension object"),
    ({"target_x", "target_y"}, "Target coordinate pair (target_x, target_y) must be encapsulated in a Point object"),
    ({"start_x", "start_y"}, "Start coordinate pair (start_x, start_y) must be encapsulated in a Point object"),
    ({"center_x", "center_y"}, "Center coordinate pair (center_x, center_y) must be encapsulated in a Point object"),
]


class ParameterEncapsulationRule(ASTFileRule):
    """Enforces encapsulation of geometric and positional parameter pairs in Point/Dimension objects (P-CDE-PYT-007)."""

    metadata = RuleMetadata(
        id="P-CDE-PYT-007",
        title="Geometric and Positional Parameter Encapsulation",
        description="Functions must encapsulate coordinate and dimension pairs into Point and Dimension value objects.",
        category="code",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-CDE-PYT-007-C-01",
                description="Zero loose (x, y) or (width, height) coordinate pairs on public functions.",
                check_type="Static",
                reference="ParameterEncapsulationRule",
            )
        ],
        rationale="Loose pairs lead to parameter confusion and violate ubiquitous language domain modeling.",
        bad_example="def draw_box(x: float, y: float, width: float, height: float): ...",
        good_example="def draw_box(position: Point, size: Dimension): ...",
    )

    def __init__(self, config: ParameterEncapsulationConfig | None = None) -> None:
        super().__init__()
        self._config = config or get_parameter_encapsulation_config()

    def applies_to(self, *, file_path: Path) -> bool:
        norm = file_path.as_posix()
        return ("src/pacframework/" in norm or "src/pacdesigner/" in norm) and not norm.endswith("__init__.py")

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            if node.name in self._config.excluded_function_names or node.name.startswith("_"):
                continue

            param_names = {arg.arg for arg in node.args.args + node.args.kwonlyargs}
            for pair, msg in FORBIDDEN_PARAM_PAIRS:
                if pair.issubset(param_names):
                    violations.append(
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset + 1,
                            message=f"[P-CDE-PYT-007-C-01] Function '{node.name}' has unencapsulated parameters {sorted(pair)}: {msg}",
                            suggestion="Encapsulate into Point or Dimension value object.",
                        )
                    )
        return violations
