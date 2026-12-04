"""Interactive EditorPane gizmo for dragging and click-to-picking cutscene walk_to targets."""

import math
from typing import TYPE_CHECKING

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPen

if TYPE_CHECKING:
    from pacdesigner.cutscene.preview_player import CutscenePreviewPlayer

from pacdesigner.canvaspane.cutscene_overlay import (
    CutsceneOverlayRenderer,
    WalkTrajectorySegment,
    extract_walk_trajectories,
    resolve_initial_entity_positions,
)
from pacdesigner.canvaspane.protocols import CanvasMouseEvent
from pacdesigner.commands.cutscene_commands import UpdateCutsceneStepsCommand
from pacdesigner.state.cutscene_mutator import CutsceneMutator, StepPath
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.narrative.cutscenes.models import CutsceneStepWalkTo
from pacframework.core.navigation.pixel_geometry import PixelPoint

_HANDLE_HIT_RADIUS: float = 12.0


class CutsceneGizmoElement:
    """CanvasElement rendering GuidePane choreography paths and EditorPane draggable handles."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        cutscene_id: str,
        scene_height: float,
    ) -> None:
        """Initialize CutsceneGizmoElement for a specific scene cutscene.

        Args:
            context: Active DocumentContext.
            cutscene_id: Target cutscene identifier in SceneModel.cutscenes.
            scene_height: Virtual scene height for Arcade/Qt coordinate conversion.
        """
        self._context: DocumentContext = context
        self._cutscene_id: str = cutscene_id
        self._scene_height: float = scene_height
        self._visible_game: bool = False
        self._visible_guide: bool = True

        self._dragging_path: StepPath | None = None
        self._drag_preview_game: PixelPoint | None = None
        self._pick_mode_path: StepPath | None = None
        self._preview_player: CutscenePreviewPlayer | None = None

    def set_preview_player(self, *, player: "CutscenePreviewPlayer | None") -> None:
        """Attach an in-editor CutscenePreviewPlayer to render live choreography and callouts.

        Args:
            player: Active CutscenePreviewPlayer instance or None.
        """
        self._preview_player = player

    @property
    def id(self) -> str:
        """Unique canvas element identifier for this cutscene overlay."""
        return f"cutscene:{self._cutscene_id}"

    @property
    def cutscene_id(self) -> str:
        """Return the cutscene identifier managed by this gizmo."""
        return self._cutscene_id

    @property
    def is_visible_in_game_pane(self) -> bool:
        """Cutscene choreography overlays do not render on the passive GamePane."""
        return self._visible_game

    def set_visible_in_game_pane(self, *, visible: bool) -> None:
        """Toggle visibility on GamePane."""
        self._visible_game = visible

    @property
    def is_visible_in_guide_pane(self) -> bool:
        """Whether this element renders choreography guides on GuidePane."""
        return self._visible_guide

    def set_visible_in_guide_pane(self, *, visible: bool) -> None:
        """Toggle visibility on GuidePane."""
        self._visible_guide = visible

    @property
    def is_editable(self) -> bool:
        """CutsceneGizmoElement exposes interactive handles on EditorPane."""
        return True

    @property
    def ground_y(self) -> float:
        """Ground anchor Y coordinate (overlay always sorts above scene entities)."""
        return 0.0

    @property
    def z_index(self) -> int:
        """High Z-index so choreography paths render above scenery."""
        return 500

    def set_pick_mode(self, *, step_path: StepPath | None) -> None:
        """Enable or disable canvas click-to-pick mode for a walk_to step.

        Args:
            step_path: Target walk_to StepPath awaiting click-to-pick, or None to exit.
        """
        self._pick_mode_path = step_path

    def _current_segments(self) -> list[WalkTrajectorySegment]:
        """Compute current trajectory segments, reflecting any live drag coordinate."""
        steps = self._context.scene.cutscenes.get(self._cutscene_id, [])
        segments = extract_walk_trajectories(scene=self._context.scene, steps=steps)
        if self._dragging_path is not None and self._drag_preview_game is not None:
            patched: list[WalkTrajectorySegment] = []
            for seg in segments:
                if seg.step_path == self._dragging_path:
                    patched.append(
                        WalkTrajectorySegment(
                            step_path=seg.step_path,
                            step_number=seg.step_number,
                            entity_id=seg.entity_id,
                            start_game=seg.start_game,
                            end_game=self._drag_preview_game,
                            is_relative=seg.is_relative,
                            target_entity_id=seg.target_entity_id,
                        )
                    )
                else:
                    patched.append(seg)
            return patched
        return segments

    def _to_game_point(self, *, scene_x: float, scene_y: float) -> PixelPoint:
        """Convert Qt canvas scene coordinates to Arcade integer PixelPoint."""
        return PixelPoint(x=round(scene_x), y=round(self._scene_height - scene_y))

    def _to_qt_point(self, *, game_pt: PixelPoint) -> QPointF:
        """Convert Arcade integer PixelPoint to Qt canvas scene QPointF."""
        return QPointF(float(game_pt.x), self._scene_height - float(game_pt.y))

    def draw_game_pane(self, *, painter: QPainter) -> None:
        """No-op on passive GamePane."""
        _ = painter

    def draw_guide_pane(self, *, painter: QPainter) -> None:
        """Render chained numbered walk_to trajectories, target ghosts, and live preview overlays."""
        CutsceneOverlayRenderer.draw_trajectories(
            painter=painter,
            segments=self._current_segments(),
            scene_height=self._scene_height,
            selected_step_path=self._context.selected_step_path,
        )
        self._draw_preview_overlay(painter=painter)

    def _draw_preview_overlay(self, *, painter: QPainter) -> None:
        """Render live ephemeral entity markers and start_dialog callouts during preview."""
        if self._preview_player is None:
            return
        if not self._preview_player.is_playing and not self._preview_player.is_paused:
            return
        painter.save()
        for eid, st in self._preview_player.entity_states.items():
            center = QPointF(st.position.x, self._scene_height - st.position.y)
            painter.setBrush(QBrush(QColor(80, 220, 120, 180)))
            painter.setPen(QPen(QColor(20, 80, 40, 255), 2.0))
            painter.drawEllipse(center, 10.0, 10.0)
            painter.drawText(QPointF(center.x() + 12.0, center.y()), f"{eid} [{st.direction}/{st.animation}]")

        callout = self._preview_player.active_callout
        if callout is not None:
            box = QRectF(40.0, 40.0, 360.0, 56.0)
            painter.setBrush(QBrush(QColor(25, 25, 35, 225)))
            painter.setPen(QPen(QColor(255, 210, 80, 255), 2.0))
            painter.drawRect(box)
            prefix = f"{callout.speaker}: " if callout.speaker else ""
            painter.drawText(box.adjusted(10.0, 8.0, -10.0, -8.0), Qt.TextFlag.TextWordWrap, f"{prefix}{callout.text}")
        painter.restore()

    def draw_edit_pane(self, *, painter: QPainter) -> None:
        """Render interactive draggable handles for walk_to endpoints on EditorPane."""
        painter.save()
        selected_path = self._context.selected_step_path
        for seg in self._current_segments():
            center = self._to_qt_point(game_pt=seg.end_game)
            is_sel = selected_path == seg.step_path
            fill = QColor(255, 204, 0, 230) if is_sel else QColor(255, 255, 255, 220)
            border = QColor(40, 40, 40, 255)
            painter.setBrush(QBrush(fill))
            painter.setPen(QPen(border, 2.0, Qt.PenStyle.SolidLine))
            painter.drawEllipse(center, 7.0 if is_sel else 5.5, 7.0 if is_sel else 5.5)
        painter.restore()

    def _hit_test_handle(self, *, scene_x: float, scene_y: float) -> WalkTrajectorySegment | None:
        """Return the walk_to segment whose target handle is within hit radius."""
        for seg in reversed(self._current_segments()):
            pt = self._to_qt_point(game_pt=seg.end_game)
            if math.hypot(pt.x() - scene_x, pt.y() - scene_y) <= _HANDLE_HIT_RADIUS:
                return seg
        return None

    def _commit_walk_target(self, *, step_path: StepPath, game_pt: PixelPoint) -> None:
        """Commit an updated walk_to position or relative offset via atomic QUndoCommand."""
        steps = self._context.scene.cutscenes.get(self._cutscene_id)
        if not steps:
            return
        step = CutsceneMutator.get_step(steps=steps, path=step_path)
        if not isinstance(step, CutsceneStepWalkTo):
            return

        if step.target == "relative_entity" and step.target_entity_id:
            positions = resolve_initial_entity_positions(scene=self._context.scene)
            base = positions.get(step.target_entity_id, PixelPoint(x=0, y=0))
            new_offset = PixelPoint(x=game_pt.x - base.x, y=game_pt.y - base.y)
            new_step = step.model_copy(update={"offset": new_offset})
        else:
            new_step = step.model_copy(update={"position": game_pt})

        if new_step == step:
            return
        updated = CutsceneMutator.update_step(steps=steps, path=step_path, new_step=new_step)
        cmd = UpdateCutsceneStepsCommand(
            context=self._context,
            cutscene_id=self._cutscene_id,
            new_steps=updated,
            text="Move Cutscene walk_to Target",
        )
        self._context.push_command(command=cmd)

    def on_edit_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        """Handle click-to-pick or handle drag initiation on EditorPane."""
        sx, sy = event.scene_pos.x, event.scene_pos.y
        if self._pick_mode_path is not None:
            target_path = self._pick_mode_path
            self._pick_mode_path = None
            game_pt = self._to_game_point(scene_x=sx, scene_y=sy)
            self._commit_walk_target(step_path=target_path, game_pt=game_pt)
            return True

        hit = self._hit_test_handle(scene_x=sx, scene_y=sy)
        if hit is None:
            return False
        self._dragging_path = hit.step_path
        self._drag_preview_game = hit.end_game
        self._context.set_cutscene_step_selection(cutscene_id=self._cutscene_id, step_path=hit.step_path)
        return True

    def on_edit_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        """Update dragged handle position in-place without pushing undo commands."""
        if self._dragging_path is None:
            return False
        self._drag_preview_game = self._to_game_point(scene_x=event.scene_pos.x, scene_y=event.scene_pos.y)
        return True

    def on_edit_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Commit dragged walk_to handle coordinate as a single atomic QUndoCommand."""
        if self._dragging_path is None:
            return False
        path = self._dragging_path
        final_pt = self._to_game_point(scene_x=event.scene_pos.x, scene_y=event.scene_pos.y)
        self._dragging_path = None
        self._drag_preview_game = None
        self._commit_walk_target(step_path=path, game_pt=final_pt)
        return True

    def nudge(self, *, dx: float, dy: float) -> bool:
        """Nudge the currently selected walk_to step target by integer pixel delta."""
        sel_path = self._context.selected_step_path
        if sel_path is None:
            return False
        for seg in self._current_segments():
            if seg.step_path == sel_path:
                nudged = PixelPoint(x=seg.end_game.x + round(dx), y=seg.end_game.y + round(dy))
                self._commit_walk_target(step_path=sel_path, game_pt=nudged)
                return True
        return False
