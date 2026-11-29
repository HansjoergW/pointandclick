"""Rules: PySide6 Desktop GUI guidelines for Scene Designer (CDE-QT6)."""

import ast
from pathlib import Path

from tools.ase_compliance.core.context import ASTContext
from tools.ase_compliance.core.rule import (
    ASTFileRule,
    CheckItem,
    RuleMetadata,
    Severity,
    Violation,
)


class PySide6DesktopGuidelinesRule(ASTFileRule):
    """Enforces PySide6 desktop rules in pacdesigner:
    - CDE-QT6-004: DocumentContext uses signals over manual callback lists.
    - CDE-QT6-005: SceneTreeModel avoids beginResetModel in fine-grained update slots.
    - CDE-QT6-007: Command classes in commands/ implement undo and redo.
    - CDE-QT6-008: Signal lambda adapters use explicit keyword arguments.
    - CDE-QT6-011: Multi-column tree views disable stretchLastSection.
    """

    metadata = RuleMetadata(
        id="CDE-QT6-001",
        title="PySide6 Desktop Application Guidelines",
        description="Enforces signals over callbacks, model notification discipline, undo/redo completeness, and signal adapter keywords.",
        category="designer",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-QT6-004-C-01",
                description="DocumentContext uses Qt signals instead of manual callback lists.",
                check_type="Static",
                reference="PySide6DesktopGuidelinesRule",
            ),
            CheckItem(
                id="CDE-QT6-005-C-01",
                description="SceneTreeModel avoids beginResetModel in fine-grained updates.",
                check_type="Static",
                reference="PySide6DesktopGuidelinesRule",
            ),
            CheckItem(
                id="CDE-QT6-007-C-01",
                description="Concrete QUndoCommand subclasses implement undo() and redo().",
                check_type="Static",
                reference="PySide6DesktopGuidelinesRule",
            ),
            CheckItem(
                id="CDE-QT6-008-C-01",
                description="Signal lambda adapters pass explicit keyword arguments.",
                check_type="Static",
                reference="PySide6DesktopGuidelinesRule",
            ),
            CheckItem(
                id="CDE-QT6-011-C-01",
                description="SceneTreeView disables stretchLastSection with fixed columns.",
                check_type="Static",
                reference="PySide6DesktopGuidelinesRule",
            ),
        ],
        rationale="Guarantees UI responsiveness, zero memory leaks, and stable PySide6 event loop integration.",
        bad_example="signal.connect(lambda val: handler(val))",
        good_example="signal.connect(lambda val: handler(value=val))",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to pacdesigner source code."""
        path_str = file_path.as_posix()
        return file_path.suffix == ".py" and ("src/pacdesigner/" in path_str or path_str.startswith("src/pacdesigner/"))

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Inspect pacdesigner files against CDE-QT6 rules."""
        violations: list[Violation] = []
        path_str = context.file_path.as_posix()

        # 1. CDE-QT6-004: Manual callback list prohibition in DocumentContext
        if "state/document_context.py" in path_str:
            for node in ast.walk(context.tree):
                if isinstance(node, ast.Attribute) and node.attr.endswith("_callbacks"):
                    violations.append(
                        Violation(
                            rule_id="CDE-QT6-004",
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset,
                            message=f"Found manual callback list attribute '{node.attr}' in DocumentContext.",
                            severity=Severity.ERROR,
                            suggestion="Use native PySide6 Signal instances instead of callback lists.",
                        )
                    )

        # 2. CDE-QT6-005: beginResetModel in fine-grained updates
        if "hierarchy/scene_tree_model.py" in path_str:
            for node in context.tree.body:
                if isinstance(node, ast.ClassDef) and node.name == "SceneTreeModel":
                    for item in node.body:
                        if isinstance(item, ast.FunctionDef) and item.name not in ("rebuild_model", "__init__"):
                            for call in [n for n in ast.walk(item) if isinstance(n, ast.Call)]:
                                func_name = ""
                                if isinstance(call.func, ast.Attribute):
                                    func_name = call.func.attr
                                elif isinstance(call.func, ast.Name):
                                    func_name = call.func.id
                                if func_name == "beginResetModel":
                                    violations.append(
                                        Violation(
                                            rule_id="CDE-QT6-005",
                                            file_path=context.file_path,
                                            line=call.lineno,
                                            column=call.col_offset,
                                            message=f"Found beginResetModel call in fine-grained method '{item.name}'.",
                                            severity=Severity.ERROR,
                                            suggestion="Emit fine-grained dataChanged/rowsInserted signals instead.",
                                        )
                                    )

        # 3. CDE-QT6-007: QUndoCommand concrete subclasses must implement undo() and redo()
        if "commands/" in path_str:
            for node in context.tree.body:
                if isinstance(node, ast.ClassDef) and node.name.endswith("Command") and node.name != "BaseCommand":
                    method_names = {item.name for item in node.body if isinstance(item, ast.FunctionDef)}
                    if "undo" not in method_names or "redo" not in method_names:
                        violations.append(
                            Violation(
                                rule_id="CDE-QT6-007",
                                file_path=context.file_path,
                                line=node.lineno,
                                column=node.col_offset,
                                message=f"Class {node.name} must implement undo() and redo() methods.",
                                severity=Severity.ERROR,
                                suggestion="Implement both undo() and redo() on the concrete QUndoCommand subclass.",
                            )
                        )

        # 4. CDE-QT6-008: Signal lambda adapters use keyword arguments
        for node in ast.walk(context.tree):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr == "connect"
                and node.args
                and isinstance(node.args[0], ast.Lambda)
            ):
                lambda_body = node.args[0].body
                if isinstance(lambda_body, ast.Call) and lambda_body.args:
                    func_name = ""
                    if isinstance(lambda_body.func, ast.Attribute):
                        func_name = lambda_body.func.attr
                    elif isinstance(lambda_body.func, ast.Name):
                        func_name = lambda_body.func.id
                    violations.append(
                        Violation(
                            rule_id="CDE-QT6-008",
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset,
                            message=f"Lambda signal adapter invokes '{func_name}' with {len(lambda_body.args)} positional args.",
                            severity=Severity.ERROR,
                            suggestion="Invoke receiver using explicit keyword arguments: lambda val: func(arg=val).",
                        )
                    )

        # 5. CDE-QT6-011: SceneTreeView must disable stretchLastSection
        if "hierarchy/scene_tree_view.py" in path_str:
            calls = [n for n in ast.walk(context.tree) if isinstance(n, ast.Call)]
            has_disabled_stretch = any(
                isinstance(call.func, ast.Attribute)
                and call.func.attr == "setStretchLastSection"
                and any(isinstance(arg, ast.Constant) and arg.value is False for arg in call.args)
                for call in calls
            )
            if not has_disabled_stretch:
                violations.append(
                    Violation(
                        rule_id="CDE-QT6-011",
                        file_path=context.file_path,
                        line=1,
                        column=1,
                        message="SceneTreeView must explicitly call setStretchLastSection(False).",
                        severity=Severity.ERROR,
                        suggestion="Call header().setStretchLastSection(False) in __init__.",
                    )
                )

        return violations


class DesignerLayoutReuseRule(ASTFileRule):
    """Enforces reuse of pacframework.rendering layout calculations in pacdesigner (DES-ARC-004)."""

    metadata = RuleMetadata(
        id="DES-ARC-004",
        title="Framework Layout Calculation Reuse (Single Source of Truth)",
        description="Scene Designer must reuse pacframework.rendering drawbox/shadow math instead of duplicating it.",
        category="designer",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="DES-ARC-004-C-01",
                description="pacdesigner does not redefine calculate_drawbox_rect or calculate_entity_shadow_rect.",
                check_type="Static",
                reference="DesignerLayoutReuseRule",
            ),
        ],
        rationale="Duplicating entity layout math causes editor-vs-runtime visual drift.",
        bad_example="def calculate_drawbox_rect(...): ...",
        good_example="from pacframework.rendering import calculate_drawbox_rect",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to Python modules under src/pacdesigner/."""
        norm = file_path.as_posix()
        return norm.endswith(".py") and ("src/pacdesigner/" in norm or norm.startswith("src/pacdesigner/"))

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Flag local redefinitions of canonical framework layout functions."""
        forbidden = {"calculate_drawbox_rect", "calculate_entity_shadow_rect"}
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if isinstance(node, ast.FunctionDef) and node.name in forbidden:
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset + 1,
                        message=f"[DES-ARC-004-C-01] Redefining '{node.name}' in pacdesigner duplicates framework math.",
                        suggestion=f"Import '{node.name}' from pacframework.rendering instead.",
                    )
                )
        return violations


class QtGraphicsOriginRule(ASTFileRule):
    """Enforces QGraphicsItem coordinate origin discipline in canvas elements (CDE-QT6-002)."""

    metadata = RuleMetadata(
        id="CDE-QT6-002",
        title="GraphicsItem Coordinate Origin Discipline",
        description="Canvas elements must not mix ItemIsMovable with raw scene-space boundingRect offsets.",
        category="designer",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-QT6-002-C-01",
                description="Canvas elements under src/pacdesigner/canvaspane/ do not enable QGraphicsItem.ItemIsMovable.",
                check_type="Static",
                reference="QtGraphicsOriginRule",
            ),
        ],
        rationale="ItemIsMovable mutates QGraphicsItem.pos() independently of virtual-pixel model coordinates.",
        bad_example="self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable)",
        good_example="Coordinate drag updates are routed through EditorPane manipulator commands.",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to canvaspane modules under src/pacdesigner/canvaspane/."""
        norm = file_path.as_posix()
        return norm.endswith(".py") and ("src/pacdesigner/canvaspane/" in norm or norm.startswith("src/pacdesigner/canvaspane/"))

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Flag ItemIsMovable usage in canvaspane modules."""
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if isinstance(node, ast.Attribute) and node.attr == "ItemIsMovable":
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset + 1,
                        message="[CDE-QT6-002-C-01] ItemIsMovable is forbidden on canvaspane items.",
                        suggestion="Route drag gestures through manipulator/command abstractions to preserve origin (0, 0).",
                    )
                )
        return violations


class QtTeardownGuardRule(ASTFileRule):
    """Enforces safe child widget tear-down discipline in inspectors (CDE-QT6-003)."""

    metadata = RuleMetadata(
        id="CDE-QT6-003",
        title="Interactive GraphicsItem In-Flight Tear-Down Guard",
        description="Inspector and canvas modules must not call deleteLater() inside mouse event handlers.",
        category="designer",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-QT6-003-C-01",
                description="Mouse event handlers in pacdesigner do not call deleteLater() on active items.",
                check_type="Static",
                reference="QtTeardownGuardRule",
            ),
        ],
        rationale="Deleting a Qt item or widget during mousePress/Move/Release causes Shiboken C++ use-after-free.",
        bad_example="def mousePressEvent(self, event): self.deleteLater()",
        good_example="Update handles in-place or defer teardown outside event dispatch.",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to inspector and canvaspane modules under src/pacdesigner/."""
        norm = file_path.as_posix()
        return norm.endswith(".py") and (
            "src/pacdesigner/canvaspane/" in norm or "src/pacdesigner/inspector/" in norm
        )

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Flag deleteLater() calls inside mouse event handlers."""
        violations: list[Violation] = []
        mouse_handlers = {"mousePressEvent", "mouseMoveEvent", "mouseReleaseEvent", "on_mouse_press", "on_mouse_release"}
        for node in ast.walk(context.tree):
            if isinstance(node, ast.FunctionDef) and node.name in mouse_handlers:
                for sub in ast.walk(node):
                    if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute) and sub.func.attr == "deleteLater":
                        violations.append(
                            Violation(
                                rule_id=self.metadata.id,
                                file_path=context.file_path,
                                line=sub.lineno,
                                column=sub.col_offset + 1,
                                message=f"[CDE-QT6-003-C-01] deleteLater() inside '{node.name}' risks in-flight tear-down.",
                                suggestion="Update items in-place or defer cleanup via signals.",
                            )
                        )
        return violations


class CanvasToolLifecycleRule(ASTFileRule):
    """Enforces clean paint/render separation in canvaspane modules (CDE-QT6-006)."""

    metadata = RuleMetadata(
        id="CDE-QT6-006",
        title="Canvas Tool Lifecycle & Preview Encapsulation",
        description="Canvas paint routines must not pump the Qt event loop via processEvents().",
        category="designer",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-QT6-006-C-01",
                description="Canvaspane modules do not invoke QApplication.processEvents() inside paint/draw methods.",
                check_type="Static",
                reference="CanvasToolLifecycleRule",
            ),
        ],
        rationale="Pumping processEvents() inside paint/draw causes reentrant Qt repaints and crashes.",
        bad_example="def paint(self, ...): QApplication.processEvents()",
        good_example="Keep paint() pure and schedule updates via update().",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to canvaspane modules under src/pacdesigner/canvaspane/."""
        norm = file_path.as_posix()
        return norm.endswith(".py") and "src/pacdesigner/canvaspane/" in norm

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Flag processEvents() inside paint/draw methods."""
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if isinstance(node, ast.FunctionDef) and node.name in {"paint", "draw"}:
                for sub in ast.walk(node):
                    if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute) and sub.func.attr == "processEvents":
                        violations.append(
                            Violation(
                                rule_id=self.metadata.id,
                                file_path=context.file_path,
                                line=sub.lineno,
                                column=sub.col_offset + 1,
                                message=f"[CDE-QT6-006-C-01] processEvents() is forbidden inside '{node.name}'.",
                                suggestion="Keep paint/draw methods pure without reentrant event pumping.",
                            )
                        )
        return violations


class QtCanvasTestCoordinateRule(ASTFileRule):
    """Enforces explicit scene bounds in Qt canvas unit tests (CDE-QT6-009)."""

    metadata = RuleMetadata(
        id="CDE-QT6-009",
        title="Inverted Coordinate Mapping and Mock Scene Heights in Qt Canvas Tests",
        description="Qt canvas unit tests instantiating QGraphicsScene should configure explicit scene bounds.",
        category="designer",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-QT6-009-C-01",
                description="Canvas unit tests using QGraphicsScene configure setSceneRect or virtual dimensions.",
                check_type="Static",
                reference="QtCanvasTestCoordinateRule",
            ),
        ],
        rationale="Y-inversion mapping depends on deterministic scene height; unconfigured scenes yield 0-height artifacts.",
        bad_example="scene = QGraphicsScene()  # without sceneRect or pane coordinate context",
        good_example="scene = QGraphicsScene(0, 0, 1920, 1080)",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to canvas unit tests under tests/functional/unit/pacdesigner/."""
        norm = file_path.as_posix()
        return norm.endswith(".py") and "tests/functional/unit/pacdesigner/canvas" in norm

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Verify bare QGraphicsScene() calls without arguments also call setSceneRect."""
        has_set_rect = any(
            isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "setSceneRect"
            for n in ast.walk(context.tree)
        )
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id == "QGraphicsScene"
                and not node.args
                and not node.keywords
                and not has_set_rect
            ):
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset + 1,
                        message="[CDE-QT6-009-C-01] Bare QGraphicsScene() without dimensions or setSceneRect().",
                        suggestion="Pass explicit (0, 0, width, height) or call setSceneRect().",
                    )
                )
        return violations


class QtWhitelistHygieneRule(ASTFileRule):
    """Verifies pyproject.toml pyside6_qt keyword-only whitelist hygiene (CDE-QT6-010)."""

    metadata = RuleMetadata(
        id="CDE-QT6-010",
        title="Upfront Whitelisting of C++ Qt Binding Methods for Keyword-Only Compliance",
        description="PySide6 C++ binding method whitelists in pyproject.toml must remain deduplicated.",
        category="designer",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-QT6-010-C-01",
                description="pyproject.toml pyside6_qt whitelist contains no duplicate method names.",
                check_type="Static",
                reference="QtWhitelistHygieneRule",
            ),
        ],
        rationale="Duplicate whitelist entries clutter compliance configuration and mask genuine C++ binding additions.",
        bad_example='pyside6_qt = ["show", "show"]',
        good_example='pyside6_qt = ["show", "hide"]',
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies only to pyproject.toml."""
        return file_path.name == "pyproject.toml"

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Unused AST hook; inspection is handled in check_text."""
        del context
        return []

    def check_text(self, *, context: object) -> list[Violation]:
        """Check pyside6_qt list in pyproject.toml for duplicate entries."""
        import tomllib

        from tools.ase_compliance.core.context import FileContext

        if not isinstance(context, FileContext):
            return []
        try:
            data = tomllib.loads(context.content)
        except tomllib.TOMLDecodeError:
            return []
        qt_list = (
            data.get("tool", {})
            .get("compliance", {})
            .get("keyword_only_calls", {})
            .get("allowed_methods", {})
            .get("pyside6_qt", [])
        )
        if not isinstance(qt_list, list):
            return []
        seen: set[str] = set()
        violations: list[Violation] = []
        for item in qt_list:
            if isinstance(item, str):
                if item in seen:
                    violations.append(
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=context.file_path,
                            line=1,
                            column=1,
                            message=f"[CDE-QT6-010-C-01] Duplicate method '{item}' in pyside6_qt whitelist.",
                            suggestion="Remove duplicate entries from [tool.compliance.keyword_only_calls.allowed_methods].",
                        )
                    )
                seen.add(item)
        return violations

