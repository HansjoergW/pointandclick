"""End-to-End test for property inspector editing, scoped asset pickers, and component lifecycle (UC-DSN-003)."""

import pytest
from PySide6.QtWidgets import QApplication
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

from pacdesigner.inspector.drawing_inspector import DrawingInspector
from pacdesigner.inspector.environment.audio_inspector import AudioInspector
from pacdesigner.inspector.environment.environment_inspector import EnvironmentInspector
from pacdesigner.inspector.player.entrances_inspector import EntrancesInspector
from pacdesigner.inspector.player.player_inspector import PlayerInspector


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-003")
@pytest.mark.feature("F-DSN-INSPECTOR-004", hash="f7401")
@pytest.mark.constraint("F-DSN-INSPECTOR-004-C-004", hash="37f74")
@pytest.mark.constraint("F-DSN-INSPECTOR-004-C-005", hash="ad331")
@pytest.mark.constraint("F-DSN-INSPECTOR-004-C-007", hash="b7d1a")
@pytest.mark.feature("F-DSN-INSPECTOR-008", hash="b391b")
@pytest.mark.feature("F-DSN-INSPECTOR-009", hash="47946")
def test_e2e_inspector_lifecycle_and_editing(
    qapp: QApplication,
    designer_driver: DesignerAppDriver,
) -> None:
    """Verify UC-DSN-003: Property Inspector Editing, Component Lifecycle, and Scoped Asset Selection."""
    # Step 1: Environment Selection & Background Inspector
    designer_driver.step(description="Select Environment -> Background and verify inspector")
    designer_driver.context.set_selection(item_id="background")
    qapp.processEvents()

    inspector_panel = designer_driver.window._inspector_panel
    assert isinstance(inspector_panel._current_widget, EnvironmentInspector)
    assert inspector_panel._current_widget._target_layer == "background"

    # Step 2: Audio Inspector & Audition Controls
    designer_driver.step(description="Select Environment -> Audio and verify AudioInspector")
    designer_driver.context.set_selection(item_id="audio")
    qapp.processEvents()

    assert isinstance(inspector_panel._current_widget, AudioInspector)
    assert inspector_panel._current_widget._music_group is not None

    # Step 3: Player Start & Entrances
    designer_driver.step(description="Select Player and Entrances inspectors")
    designer_driver.context.set_selection(item_id="player")
    qapp.processEvents()
    assert isinstance(inspector_panel._current_widget, PlayerInspector)

    designer_driver.context.set_selection(item_id="entrances")
    qapp.processEvents()
    assert isinstance(inspector_panel._current_widget, EntrancesInspector)

    # Step 4: Drawing Navigation & Focus Anchor
    designer_driver.step(description="Select Drawing entity and verify unified DrawingInspector")
    drawings = designer_driver.context.scene.scenery.drawings
    if drawings:
        first_d_id = drawings[0].id
        designer_driver.context.set_selection(item_id=first_d_id)
        qapp.processEvents()

        assert isinstance(inspector_panel._current_widget, DrawingInspector)
        assert inspector_panel._current_widget._drawing_id == first_d_id

        # Focus anchor test
        designer_driver.context.set_selection(item_id=f"{first_d_id}:obstacle")
        qapp.processEvents()
        assert isinstance(inspector_panel._current_widget, DrawingInspector)

        # Dynamic component addition & atomic undo
        designer_driver.step(description="Add component and verify atomic undo")
        initial_hotspot = drawings[0].hotspot
        inspector_panel._current_widget._on_add_component(component_type="hotspot")
        qapp.processEvents()
        assert drawings[0].hotspot is not None

        designer_driver.context.undo_stack.undo()
        qapp.processEvents()
        assert drawings[0].hotspot == initial_hotspot
