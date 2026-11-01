"""Unit tests for EntityInspectorSectionRegistry."""

from PySide6.QtWidgets import QApplication, QLabel, QWidget

import pytest
from pacdesigner.inspector.registry.entity_section_registry import (
    EntityInspectorSectionRegistry,
)
from pacdesigner.state.document_context import DocumentContext


@pytest.mark.feature("F-DSN-INSPECTOR-010", hash="e5bcb")
@pytest.mark.constraint("F-DSN-INSPECTOR-010-C-001", hash="1589d")
@pytest.mark.constraint("F-DSN-INSPECTOR-010-C-002", hash="a8fb9")
@pytest.mark.constraint("F-DSN-INSPECTOR-010-C-003", hash="e90dd")
def test_entity_section_registry_priority_order(qapp: QApplication) -> None:
    """Test registry maintains priority order when mounting sections."""
    registry = EntityInspectorSectionRegistry()
    context = DocumentContext()

    def make_visual(*, drawing_id: str, context: DocumentContext, parent: QWidget | None = None) -> QWidget:
        return QLabel("Visual", parent)

    def make_movement(*, drawing_id: str, context: DocumentContext, parent: QWidget | None = None) -> QWidget:
        return QLabel("Movement", parent)

    registry.register_section(aspect_name="movement", priority=20, factory=make_movement)
    registry.register_section(aspect_name="visual", priority=10, factory=make_visual)

    sections = registry.get_sections(drawing_id="test", context=context)
    assert len(sections) == 2
    assert sections[0][0] == "visual"
    assert sections[1][0] == "movement"
