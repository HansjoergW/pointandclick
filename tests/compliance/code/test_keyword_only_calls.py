"""Compliance tests for keyword-only argument invocations across the codebase."""

import ast
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
SRC_DIR = PROJECT_ROOT / "src"

ALLOWED_BUILTINS = {
    # Core primitives & types
    "len",
    "str",
    "int",
    "float",
    "bool",
    "list",
    "dict",
    "set",
    "tuple",
    "bytes",
    "isinstance",
    "issubclass",
    "getattr",
    "setattr",
    "hasattr",
    "print",
    "range",
    "enumerate",
    "zip",
    "min",
    "max",
    "sum",
    "any",
    "all",
    "type",
    "repr",
    "iter",
    "next",
    "id",
    "hash",
    "round",
    "abs",
    "chr",
    "ord",
    "open",
    "super",
    "callable",
    "vars",
    "dir",
    "sorted",
    "classmethod",
    "staticmethod",
    "property",
    "field_validator",
    "model_validator",
    "BeforeValidator",
    "Path",
    "TypeVar",
    "Field",
    "AudioBus",
    "reversed",
    "FlowSequence",
    "Color",
    "UIMousePressEvent",
    "UIMouseReleaseEvent",
    "UIMouseMovementEvent",
    "UIKeyPressEvent",
    # PySide6 / Qt types & constructors
    "QApplication",
    "QAction",
    "QIcon",
    "QPoint",
    "QPointF",
    "QPolygonF",
    "QRectF",
    "QBrush",
    "QColor",
    "QPen",
    "QFont",
    "QModelIndex",
    "QPersistentModelIndex",
    "QSplitter",
    "QLabel",
    "QLineEdit",
    "QDoubleSpinBox",
    "QGroupBox",
    "QScrollArea",
    "QFileDialog",
    "QMessageBox",
    "QWidget",
    "QHBoxLayout",
    "QVBoxLayout",
    "QFormLayout",
    "QGraphicsSimpleTextItem",
    "QPixmap",
    # Standard exceptions
    "Exception",
    "ValueError",
    "TypeError",
    "KeyError",
    "IndexError",
    "FileNotFoundError",
    "RuntimeError",
    "AssertionError",
    "AttributeError",
    "NotImplementedError",
    # Dunder method calls (e.g. super().__init__(*args))
    "__init__",
}

# Standard methods that are C-implemented or standard single/double argument primitives
ALLOWED_METHODS = {
    # Logging
    "debug",
    "info",
    "warning",
    "error",
    "exception",
    "critical",
    "log",
    "getLogger",
    "group",
    # String operations & Regex
    "split",
    "rsplit",
    "join",
    "replace",
    "startswith",
    "endswith",
    "strip",
    "lstrip",
    "rstrip",
    "find",
    "rfind",
    "count",
    "encode",
    "decode",
    "format",
    "lower",
    "upper",
    "compile",
    "findall",
    "match",
    # Collection operations
    "append",
    "extend",
    "insert",
    "remove",
    "pop",
    "get",
    "setdefault",
    "add",
    "discard",
    "keys",
    "values",
    "items",
    "update",
    "copy",
    "index",
    # Path & File ops
    "read_text",
    "write_text",
    "read_bytes",
    "write_bytes",
    "resolve",
    "exists",
    "is_file",
    "is_dir",
    "glob",
    "rglob",
    "with_suffix",
    "with_name",
    # Math & Contextlib & Heapq
    "degrees",
    "radians",
    "sin",
    "cos",
    "atan2",
    "sqrt",
    "hypot",
    "exp",
    "suppress",
    "heappop",
    "heappush",
    # Datetime / Time
    "now",
    "strftime",
    "strptime",
    # Image / PIL / Bink
    "resize",
    "save",
    "load_state",
    "save_state",
    # JSON / YAML / Toml / Pydantic
    "loads",
    "dumps",
    "load",
    "dump",
    "safe_load",
    "safe_dump",
    "represent_sequence",
    "add_representer",
    "model_validate",
    # Cast / Type
    "cast",
    # AST
    "generic_visit",
    "visit",
    # Third party / Graphics / CLI primitives (Arcade, Click, bink)
    "load_texture",
    "crop",
    "choose_path_string",
    "story_from_file",
    "get_variable",
    "set_variable",
    "draw_rect_filled",
    "draw_rect_outline",
    "draw_texture_rect",
    "draw_circle_filled",
    "draw_circle_outline",
    "draw_polygon_outline",
    "draw_line",
    "draw_text",
    "set_fullscreen",
    "add_section",
    "SectionManager",
    "LBWH",
    "LRBT",
    "XYWH",
    "Story",
    "echo",
    "add_command",
    "option",
    "reversed",
    "Choice",
    # Dynamic function / listener / predicate callbacks
    "evaluator",
    "filter_fn",
    "listener",
    "handler",
    "on_hotspot_action",
    # Arcade Section / Window Event Dispatch hooks
    "dispatch_ui_event",
    "on_mouse_press",
    "on_mouse_release",
    "on_mouse_motion",
    "on_key_press",
    "on_resize",
    "event",
    "set_handler",
    "on_save_slot",
    "on_load_slot",
    "set_caption",
    "_on_scene_selected",
    "_on_layer_toggle_changed",
    "_on_node_selected",
    # PySide6 / Qt methods
    "add_argument",
    "exit",
    "addWidget",
    "addLayout",
    "addRow",
    "addAction",
    "addMenu",
    "addToolBar",
    "addSeparator",
    "setCentralWidget",
    "setLayout",
    "setWidget",
    "setWidgetResizable",
    "setWindowTitle",
    "setText",
    "setPos",
    "setZValue",
    "setBrush",
    "setPen",
    "setFont",
    "setCursor",
    "setFlag",
    "setSelected",
    "setPolygon",
    "setPixmap",
    "setSceneRect",
    "setRenderHint",
    "setDragMode",
    "setTransformationAnchor",
    "setResizeAnchor",
    "setVerticalScrollBarPolicy",
    "setHorizontalScrollBarPolicy",
    "scale",
    "mousePressEvent",
    "mouseMoveEvent",
    "mouseReleaseEvent",
    "wheelEvent",
    "getOpenFileName",
    "getSaveFileName",
    "getExistingDirectory",
    "setHeaderHidden",
    "expandAll",
    "QKeySequence",
    "QComboBox",
    "setMinimumWidth",
    "setEnabled",
    "itemData",
    "fitInView",
    "scaled",
    "isNull",
    "setCurrentIndex",
    "clearSelection",
    "setContentsMargins",
    "setRange",
    "setValue",
    "setWordWrap",
    "setCollapsible",
    "setSizes",
    "removeRow",
    "beginResetModel",
    "endResetModel",
    "createIndex",
    "hasIndex",
    "blockSignals",
    "setBold",
    "itemChange",
    "removeItem",
    "_on_selected",
    "_on_polygon_changed",
    "_on_moved",
    "_on_vertices_changed",
    "connect",
    "cb",
    "setShortcut",
    "setMovable",
    "addItem",
    "setModel",
    "selectionChanged",
    "data",
}


class PositionalCallChecker(ast.NodeVisitor):
    """AST visitor that detects positional arguments in non-whitelisted calls."""

    def __init__(self, file_path: Path):
        self.file_path = file_path
        self.errors: list[str] = []

    def visit_Call(self, node: ast.Call) -> None:
        func_name = ""
        if isinstance(node.func, ast.Name):
            func_name = node.func.id
        elif isinstance(node.func, ast.Attribute):
            func_name = node.func.attr

        # If positional arguments are passed and it's not whitelisted
        if node.args and func_name not in ALLOWED_BUILTINS and func_name not in ALLOWED_METHODS:
            self.errors.append(
                f"[CDE-PYT-007] {self.file_path}:{node.lineno} in call to '{func_name}'\n"
                f"  Problem: Call uses {len(node.args)} positional arg(s). Guideline mandates keyword-only calls.\n"
                f"  Fix: Pass arguments with explicit keyword names (e.g. {func_name}(arg_name=...)).\n"
                f"       If '{func_name}' is a third-party method (e.g. Arcade, PIL) without keyword support,\n"
                f"       add '{func_name}' to ALLOWED_METHODS in 'tests/compliance/code/test_keyword_only_calls.py'."
            )

        self.generic_visit(node)


@pytest.mark.compliance(rule="CDE-PYT-007", check="CDE-PYT-007-C-02")
def test_all_calls_use_keyword_arguments() -> None:
    """Verifies that all function and method invocations in src/ use explicit keyword arguments."""
    all_errors: list[str] = []

    for py_file in SRC_DIR.rglob("*.py"):
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
            checker = PositionalCallChecker(file_path=py_file.relative_to(PROJECT_ROOT))
            checker.visit(tree)
            all_errors.extend(checker.errors)
        except SyntaxError as e:
            all_errors.append(f"Syntax error in {py_file}: {e}")

    assert not all_errors, "Found positional call violations:\n\n" + "\n\n".join(all_errors[:50])
