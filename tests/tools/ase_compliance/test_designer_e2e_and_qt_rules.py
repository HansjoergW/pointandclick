"""Unit tests for WP3 Designer E2E and PySide6 compliance rules."""

from __future__ import annotations

import ast
from pathlib import Path

from rules.compliance.designer.e2e_rules import (
    E2EHeadedCompatibilityRule,
    E2EQuantizationToleranceRule,
    E2ESyntheticAssetIntegrityRule,
)
from rules.compliance.designer.pyside6_rules import (
    CanvasToolLifecycleRule,
    DesignerLayoutReuseRule,
    QtCanvasTestCoordinateRule,
    QtGraphicsOriginRule,
    QtTeardownGuardRule,
    QtWhitelistHygieneRule,
)

from tools.ase_compliance.core.context import ASTContext, FileContext


def _ctx(*, code: str, file_path: str) -> ASTContext:
    """Build an ASTContext for testing designer rules."""
    path = Path(file_path)
    fctx = FileContext(file_path=path, content=code, lines=code.splitlines())
    return ASTContext(file_context=fctx, tree=ast.parse(code, filename=file_path))


def test_e2e_headed_quantization_and_synthetic_rules() -> None:
    """Verify P-CDE-E2E-004, P-CDE-E2E-005, and P-CDE-E2E-006 detection."""
    headed_rule = E2EHeadedCompatibilityRule()
    assert (
        len(
            headed_rule.check_ast(
                context=_ctx(
                    code='os.environ["QT_QPA_PLATFORM"] = "offscreen"\ntime.sleep(1)\n',
                    file_path="tests/functional/e2e/pacdesigner/test_shell.py",
                )
            )
        )
        == 2
    )

    quant_rule = E2EQuantizationToleranceRule()
    assert (
        len(
            quant_rule.check_ast(
                context=_ctx(
                    code="def test_drag():\n    assert pos.x == 12.34\n",
                    file_path="tests/functional/e2e/pacdesigner/test_drag.py",
                )
            )
        )
        == 1
    )

    asset_rule = E2ESyntheticAssetIntegrityRule()
    assert (
        len(
            asset_rule.check_ast(
                context=_ctx(
                    code='SCENE = "demo_game/assets/data/scenes/room_street.yaml"\n',
                    file_path="tests/functional/e2e/pacdesigner/test_io.py",
                )
            )
        )
        == 1
    )


def test_pyside6_designer_rules() -> None:
    """Verify P-DES-ARC-004 and P-CDE-QT6-002/003/006/009/010 detection."""
    assert (
        len(
            DesignerLayoutReuseRule().check_ast(
                context=_ctx(
                    code="def calculate_drawbox_rect(): pass\n",
                    file_path="src/pacdesigner/canvaspane/drawing.py",
                )
            )
        )
        == 1
    )
    assert (
        len(
            QtGraphicsOriginRule().check_ast(
                context=_ctx(
                    code="flag = QGraphicsItem.GraphicsItemFlag.ItemIsMovable\n",
                    file_path="src/pacdesigner/canvaspane/el.py",
                )
            )
        )
        == 1
    )
    assert (
        len(
            QtTeardownGuardRule().check_ast(
                context=_ctx(
                    code="def mousePressEvent(self, e):\n    self.deleteLater()\n",
                    file_path="src/pacdesigner/canvaspane/el.py",
                )
            )
        )
        == 1
    )
    assert (
        len(
            CanvasToolLifecycleRule().check_ast(
                context=_ctx(
                    code="def paint(self):\n    QApplication.processEvents()\n",
                    file_path="src/pacdesigner/canvaspane/pane.py",
                )
            )
        )
        == 1
    )
    assert (
        len(
            QtCanvasTestCoordinateRule().check_ast(
                context=_ctx(
                    code="s = QGraphicsScene()\n",
                    file_path="tests/functional/unit/pacdesigner/canvaspane/test_pane.py",
                )
            )
        )
        == 1
    )
    toml_txt = '[tool.compliance.keyword_only_calls.allowed_methods]\npyside6_qt = ["show", "show"]\n'
    fctx = FileContext(file_path=Path("pyproject.toml"), content=toml_txt, lines=toml_txt.splitlines())
    assert len(QtWhitelistHygieneRule().check_text(context=fctx)) == 1
