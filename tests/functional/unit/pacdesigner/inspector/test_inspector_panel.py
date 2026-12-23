"""Unit tests for InspectorPanel, WalkboxInspector, and HotspotInspector."""

import pytest

from pacdesigner.inspector.hotspot_inspector import HotspotInspector
from pacdesigner.inspector.inspector_panel import InspectorPanel
from pacdesigner.inspector.walkbox_inspector import WalkboxInspector
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon


@pytest.mark.feature("F-DSN-INSPECTOR-002", hash="e7010")
@pytest.mark.constraint("F-DSN-INSPECTOR-002-C-001", hash="a9db5")
@pytest.mark.constraint("F-DSN-INSPECTOR-002-C-002", hash="7ce80")
def test_walkbox_inspector_spinners(qapp: object) -> None:
    """Verify WalkboxInspector updates document context when spinner changes and updates in-place."""
    ctx = DocumentContext()
    inspector = WalkboxInspector(context=ctx)

    assert len(inspector._spinners) == 4
    initial_spinners = list(inspector._spinners)

    # Change spinner value
    x_spin, _ = inspector._spinners[0]
    x_spin.setValue(150)
    x_spin.editingFinished.emit()

    assert ctx.is_dirty
    assert ctx.scene.player.walkboxes[0].polygon.vertices[0].x == 150

    # In-place refresh must keep the exact same QSpinBox instances alive
    inspector.refresh()
    assert len(inspector._spinners) == 4
    assert inspector._spinners == initial_spinners
    assert inspector._spinners[0][0].value() == 150


@pytest.mark.feature("F-DSN-INSPECTOR-003", hash="69b12")
@pytest.mark.constraint("F-DSN-INSPECTOR-003-C-001", hash="a1eda")
def test_hotspot_inspector_fields(qapp: object) -> None:
    """Verify HotspotInspector updates hotspot properties."""
    ctx = DocumentContext()
    ctx.scene.hotspots.append(
        HotspotModel(
            id="hs_safe",
            name="Old Safe",
            walk_to=PixelPoint(x=200, y=100),
            actions={},
        )
    )
    inspector = HotspotInspector(hotspot_id="hs_safe", context=ctx)

    inspector._name_edit.setText("Cracked Safe")
    inspector._name_edit.editingFinished.emit()

    assert ctx.is_dirty
    hs = ctx.get_hotspot(hotspot_id="hs_safe")
    assert hs is not None
    assert hs.name == "Cracked Safe"


@pytest.mark.feature("F-DSN-INSPECTOR-001", hash="15287")
@pytest.mark.constraint("F-DSN-INSPECTOR-001-C-001", hash="64185")
@pytest.mark.constraint("F-DSN-INSPECTOR-001-C-002", hash="60eff")
@pytest.mark.constraint("F-DSN-INSPECTOR-001-C-003", hash="e0f4e")
def test_inspector_panel_switching(qapp: object) -> None:
    """Verify InspectorPanel switches editor widgets on context selection."""
    ctx = DocumentContext()
    ctx.scene.hotspots.append(
        HotspotModel(
            id="hs_lamp",
            name="Desk Lamp",
            walk_to=PixelPoint(x=10, y=10),
            actions={},
        )
    )
    panel = InspectorPanel(context=ctx)

    # Initially empty/placeholder
    assert not isinstance(panel._current_widget, (WalkboxInspector, HotspotInspector))

    # Select walkbox
    ctx.set_selection(item_id="walkbox:main")
    assert isinstance(panel._current_widget, WalkboxInspector)

    # Select hotspot
    ctx.set_selection(item_id="hs_lamp")
    assert isinstance(panel._current_widget, HotspotInspector)

    # Deselect
    ctx.set_selection(item_id=None)
    assert not isinstance(panel._current_widget, (WalkboxInspector, HotspotInspector))


def test_hotspot_inspector_vertex_selected_slot(qapp: object) -> None:
    """Verify HotspotInspector responds to vertex_selected signal."""
    ctx = DocumentContext()
    ctx.scene.hotspots.append(
        HotspotModel(
            id="hs_door",
            name="Door",
            walk_to=PixelPoint(x=10, y=10),
            polygon=PixelPolygon(vertices=[PixelPoint(x=10, y=10), PixelPoint(x=20, y=10), PixelPoint(x=20, y=20)]),
            actions={},
        )
    )
    inspector = HotspotInspector(hotspot_id="hs_door", context=ctx)
    ctx.vertex_selected.emit(1)
    assert inspector._coordinate_list._selected_index == 1

    ctx.vertex_selected.emit(None)
    assert inspector._coordinate_list._selected_index is None


def test_inspector_panel_entrance_and_player_perspective_selection(qapp: object) -> None:
    """Verify selecting entrance:<id> mounts EntranceDetailInspector and player:perspective mounts PlayerInspector."""
    from pacdesigner.inspector.player.entrance_detail_inspector import EntranceDetailInspector
    from pacdesigner.inspector.player.player_inspector import PlayerInspector
    from pacframework.core.scene.models import EntranceModel

    ctx = DocumentContext()
    assert ctx.scene.player.entrances is not None
    ctx.scene.player.entrances["door_left"] = EntranceModel(position=PixelPoint(x=50, y=100), direction="right")
    panel = InspectorPanel(context=ctx)

    ctx.set_selection(item_id="entrance:door_left")
    assert isinstance(panel._current_widget, EntranceDetailInspector)

    ctx.set_selection(item_id="player:perspective")
    assert isinstance(panel._current_widget, PlayerInspector)


def test_inspector_panel_static_audio_emitter_routing(qapp: object) -> None:
    """Verify selecting audio_emitter:<id> mounts StaticAudioEmitterInspector."""
    from pacdesigner.inspector.environment.static_audio_emitter_inspector import StaticAudioEmitterInspector
    from pacframework.core.audio.models import AudioBus, AudioEmitterModel
    from pacframework.core.scene.models import SceneAudioConfig

    ctx = DocumentContext()
    ctx.scene.audio = SceneAudioConfig(
        emitters=[
            AudioEmitterModel(
                id="fountain_hum",
                file="",
                bus=AudioBus.AMBIENCE,
                position=PixelPoint(x=320, y=180),
            )
        ]
    )
    panel = InspectorPanel(context=ctx)
    ctx.set_selection(item_id="audio_emitter:fountain_hum")
    assert isinstance(panel._current_widget, StaticAudioEmitterInspector)


@pytest.mark.constraint("F-DSN-INSPECTOR-012-C-003", hash="b7fb4")
def test_inspector_panel_routes_environment_to_scene_environment_inspector(qapp: object) -> None:
    """Selecting 'environment' mounts SceneEnvironmentInspector; background/foreground mount EnvironmentInspector."""
    from pacdesigner.inspector.environment.environment_inspector import EnvironmentInspector
    from pacdesigner.inspector.environment.scene_environment_inspector import SceneEnvironmentInspector

    _ = qapp
    ctx = DocumentContext()
    panel = InspectorPanel(context=ctx)

    ctx.set_selection(item_id="environment")
    assert isinstance(panel._current_widget, SceneEnvironmentInspector)

    ctx.set_selection(item_id="background")
    assert isinstance(panel._current_widget, EnvironmentInspector)

    ctx.set_selection(item_id="foreground")
    assert isinstance(panel._current_widget, EnvironmentInspector)
