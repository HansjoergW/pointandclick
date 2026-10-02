"""Unit tests for DebugSimulationLauncher."""

from unittest.mock import MagicMock, patch

from pacframework.editor.state.editor_context import EditorContext
from pacframework.editor.views.scene_debug_view import SceneDebugView
from pacframework.editor.views.scene_editor_view import SceneEditorView
from pacframework.editor.views.simulation_launcher import DebugSimulationLauncher


def test_simulation_launcher_noop_without_window() -> None:
    """Verifies launcher returns cleanly if window is None."""
    context = EditorContext.create_new(scene_id="launcher_scene")
    view = SceneEditorView(context=context, window=None)
    # Must not raise
    DebugSimulationLauncher.launch(editor_view=view)


def test_simulation_launcher_launches_debug_view() -> None:
    """Verifies launcher transitions window to SceneDebugView with scene registered."""
    context = EditorContext.create_new(scene_id="launcher_scene")
    mock_window = MagicMock()
    mock_window.width = 1280
    mock_window.height = 720

    view = SceneEditorView(context=context, window=mock_window)

    with patch.object(mock_window, "show_view") as mock_show:
        DebugSimulationLauncher.launch(editor_view=view)
        mock_show.assert_called_once()
        shown_view = mock_show.call_args[1].get("new_view") or mock_show.call_args[0][0]
        assert isinstance(shown_view, SceneDebugView)
        assert shown_view.parent_editor_view == view
