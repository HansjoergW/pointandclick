"""InspectorPanel hosting dynamic property forms based on active selection."""

from typing import Protocol, runtime_checkable

from PySide6.QtWidgets import QLabel, QScrollArea, QVBoxLayout, QWidget

from pacdesigner.inspector.cutscene_step_inspector import CutsceneStepInspector
from pacdesigner.inspector.drawing_inspector import DrawingInspector
from pacdesigner.inspector.environment.audio_inspector import AudioInspector
from pacdesigner.inspector.environment.environment_inspector import EnvironmentInspector
from pacdesigner.inspector.environment.scene_environment_inspector import SceneEnvironmentInspector
from pacdesigner.inspector.environment.static_audio_emitter_inspector import StaticAudioEmitterInspector
from pacdesigner.inspector.hotspot_inspector import HotspotInspector
from pacdesigner.inspector.layer_inspector import LayerInspector
from pacdesigner.inspector.player.entrances_inspector import EntrancesInspector
from pacdesigner.inspector.player.player_inspector import PlayerInspector
from pacdesigner.inspector.walkbox_inspector import WalkboxInspector
from pacdesigner.state.document_context import DocumentContext


@runtime_checkable
class InspectorWidgetProtocol(Protocol):
    """Structural protocol for inspector widgets supporting in-place refresh."""

    def refresh(self) -> None:
        """Refresh widget state from DocumentContext."""
        ...


class InspectorPanel(QWidget):
    """Container panel dynamically switching inspector forms based on DocumentContext selection."""

    def __init__(self, *, context: DocumentContext, parent: QWidget | None = None) -> None:
        """Initialize InspectorPanel.

        Args:
            context: Document state manager.
            parent: Parent widget.
        """
        super().__init__(parent)
        self._context: DocumentContext = context

        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(4, 4, 4, 4)

        self._scroll = QScrollArea(self)
        self._scroll.setWidgetResizable(True)
        self._layout.addWidget(self._scroll)

        self._current_widget: QWidget | None = None
        self._context.selection_changed.connect(lambda item_id: self._on_selection_changed(item_id=item_id))
        self._context.scene_loaded.connect(self._refresh_current_inspector)
        self._context.environment_changed.connect(self._refresh_current_inspector)
        self._context.player_changed.connect(self._refresh_current_inspector)
        self._context.entrances_changed.connect(self._refresh_current_inspector)
        self._context.scene_structure_changed.connect(self._refresh_current_inspector)
        self._context.walkbox_changed.connect(self._refresh_current_inspector)
        self._context.hotspot_changed.connect(lambda _: self._refresh_current_inspector())
        self._context.drawing_changed.connect(lambda _: self._refresh_current_inspector())
        self._context.cutscene_changed.connect(lambda _: self._refresh_current_inspector())
        self._context.cutscene_step_selected.connect(
            lambda cid, path: self._on_cutscene_step_selected(cutscene_id=cid, step_path=path)
        )

        self._show_empty()

    def _on_selection_changed(self, *, item_id: str | None) -> None:
        """Switch inspector form according to selected entity."""
        if item_id == "walkboxes":
            self._show_empty()
        elif item_id == "environment":
            self._set_editor_widget(widget=SceneEnvironmentInspector(context=self._context))
        elif item_id == "background":
            self._set_editor_widget(widget=EnvironmentInspector(context=self._context, target_layer="background"))
        elif item_id == "foreground":
            self._set_editor_widget(widget=EnvironmentInspector(context=self._context, target_layer="foreground"))
        elif item_id == "audio":
            self._set_editor_widget(widget=AudioInspector(context=self._context))
        elif item_id in ("player", "player:perspective"):
            self._set_editor_widget(widget=PlayerInspector(context=self._context))
        elif item_id == "entrances":
            self._set_editor_widget(widget=EntrancesInspector(context=self._context))
        elif item_id and self._try_prefixed_inspector(item_id=item_id):
            return
        elif item_id and self._context.get_drawing(drawing_id=item_id):
            self._set_editor_widget(widget=DrawingInspector(drawing_id=item_id, context=self._context))
        elif item_id and self._context.get_hotspot(hotspot_id=item_id):
            self._set_editor_widget(widget=HotspotInspector(hotspot_id=item_id, context=self._context))
        elif item_id and ":" in item_id and self._context.get_drawing(drawing_id=item_id.split(":")[0]):
            drawing_id, aspect = item_id.split(":", 1)
            inspector = DrawingInspector(drawing_id=drawing_id, context=self._context)
            self._set_editor_widget(widget=inspector)
            inspector.focus_section(aspect_name=aspect)
        else:
            self._show_empty()

    def _try_prefixed_inspector(self, *, item_id: str) -> bool:
        """Route prefixed selection IDs (entrance:, hotspot:, layer:) to their inspectors."""
        if item_id.startswith("entrance:"):
            ent_name = item_id.removeprefix("entrance:")
            from pacdesigner.inspector.player.entrance_detail_inspector import EntranceDetailInspector

            self._set_editor_widget(widget=EntranceDetailInspector(entrance_name=ent_name, context=self._context))
            return True
        if item_id.startswith("hotspot:"):
            hs_id = item_id.removeprefix("hotspot:")
            self._set_editor_widget(widget=HotspotInspector(hotspot_id=hs_id, context=self._context))
            return True
        if item_id.startswith("layer:"):
            layer_id = item_id.removeprefix("layer:")
            self._set_editor_widget(widget=LayerInspector(layer_id=layer_id, context=self._context))
            return True
        if item_id.startswith("audio_emitter:"):
            emitter_id = item_id.removeprefix("audio_emitter:")
            self._set_editor_widget(widget=StaticAudioEmitterInspector(emitter_id=emitter_id, context=self._context))
            return True
        if item_id.startswith("walkbox:"):
            wb_id = item_id.removeprefix("walkbox:")
            self._set_editor_widget(widget=WalkboxInspector(context=self._context, walkbox_id=wb_id))
            return True
        return False

    def _show_empty(self) -> None:
        """Display placeholder when no editable element is selected."""
        placeholder = QLabel("Select an entity (Walkbox, Hotspot, or Drawing) to edit properties.", self)
        placeholder.setWordWrap(True)
        self._set_editor_widget(widget=placeholder)

    def _set_editor_widget(self, *, widget: QWidget) -> None:
        """Set active scroll widget."""
        self._current_widget = widget
        self._scroll.setWidget(widget)

    def _refresh_current_inspector(self) -> None:
        """Refresh active inspector widget if it implements InspectorWidgetProtocol."""
        if isinstance(self._current_widget, InspectorWidgetProtocol):
            self._current_widget.refresh()

    def _on_cutscene_step_selected(self, *, cutscene_id: object, step_path: object) -> None:
        """Mount CutsceneStepInspector when a step is selected in the Cutscene Sequencer."""
        if isinstance(cutscene_id, str) and isinstance(step_path, tuple) and step_path:
            self._set_editor_widget(
                widget=CutsceneStepInspector(
                    context=self._context,
                    cutscene_id=cutscene_id,
                    step_path=step_path,
                )
            )
