"""Cutscene choreography trajectory extraction and GuidePane overlay rendering."""

import math
from dataclasses import dataclass

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPen

from pacdesigner.state.cutscene_mutator import StepPath
from pacframework.core.narrative.cutscenes.models import (
    CutsceneStepModel,
    CutsceneStepParallel,
    CutsceneStepSequential,
    CutsceneStepWalkTo,
)
from pacframework.core.navigation.controllers.base import BaseMovementConfig
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.core.scene.models import SceneModel
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


@dataclass(frozen=True)
class WalkTrajectorySegment:
    """Projected walk_to trajectory segment for canvas GuidePane/EditorPane rendering."""

    step_path: StepPath
    step_number: int
    entity_id: str
    start_game: PixelPoint
    end_game: PixelPoint
    is_relative: bool
    target_entity_id: str | None = None


def resolve_initial_entity_positions(*, scene: SceneModel) -> dict[str, PixelPoint]:
    """Compute baseline game-space positions for the player and all named drawings.

    Args:
        scene: Active SceneModel.

    Returns:
        Mapping from entity identifier to its initial PixelPoint position.
    """
    positions: dict[str, PixelPoint] = {}
    positions["player"] = scene.player.start_point or PixelPoint(x=100, y=100)

    for drawing in scene.scenery.drawings or []:
        if not drawing.id:
            continue
        if isinstance(drawing, StaticImageDrawingModel) and drawing.drawbox is not None:
            cx = (drawing.drawbox.bottom_left.x + drawing.drawbox.top_right.x) // 2
            cy = drawing.drawbox.bottom_left.y
            positions[drawing.id] = PixelPoint(x=cx, y=cy)
        elif isinstance(drawing, AnimatedSpriteDrawingModel):
            mov = drawing.movement
            if isinstance(mov, BaseMovementConfig):
                spawn = mov.get_initial_spawn_position()
                positions[drawing.id] = PixelPoint(x=round(spawn.x), y=round(spawn.y))
            else:
                positions[drawing.id] = PixelPoint(x=100, y=100)
    return positions


def extract_walk_trajectories(
    *,
    scene: SceneModel,
    steps: list[CutsceneStepModel],
) -> list[WalkTrajectorySegment]:
    """Extract chained, numbered walk_to segments accumulating prior endpoints per entity.

    Args:
        scene: Active SceneModel providing baseline entity positions.
        steps: Root cutscene step list (including arbitrary parallel/sequential nesting).

    Returns:
        Ordered list of WalkTrajectorySegment records.
    """
    entity_pos = resolve_initial_entity_positions(scene=scene)
    segments: list[WalkTrajectorySegment] = []
    counter = 0

    def _walk(*, step_list: list[CutsceneStepModel], prefix: StepPath) -> None:
        nonlocal counter
        for idx, step in enumerate(step_list):
            path = (*prefix, idx)
            if isinstance(step, (CutsceneStepParallel, CutsceneStepSequential)):
                _walk(step_list=step.steps, prefix=path)
                continue
            if not isinstance(step, CutsceneStepWalkTo):
                continue

            counter += 1
            start_pt = entity_pos.get(step.entity_id, PixelPoint(x=100, y=100))
            if step.target == "relative_entity" and step.target_entity_id:
                base = entity_pos.get(step.target_entity_id, PixelPoint(x=100, y=100))
                off = step.offset or PixelPoint(x=0, y=0)
                end_pt = PixelPoint(x=base.x + off.x, y=base.y + off.y)
            else:
                end_pt = step.position or start_pt

            segments.append(
                WalkTrajectorySegment(
                    step_path=path,
                    step_number=counter,
                    entity_id=step.entity_id,
                    start_game=start_pt,
                    end_game=end_pt,
                    is_relative=step.target == "relative_entity",
                    target_entity_id=step.target_entity_id,
                )
            )
            entity_pos[step.entity_id] = end_pt

    _walk(step_list=steps, prefix=())
    return segments


class CutsceneOverlayRenderer:
    """Stateless QPainter renderer for cutscene choreography paths and target ghosts."""

    @staticmethod
    def draw_trajectories(
        *,
        painter: QPainter,
        segments: list[WalkTrajectorySegment],
        scene_height: float,
        selected_step_path: StepPath | None = None,
    ) -> None:
        """Render chained numbered walk_to arrows and ghosted target markers on GuidePane.

        Args:
            painter: Active QPainter in Qt canvas coordinates.
            segments: List of extracted WalkTrajectorySegment items.
            scene_height: Virtual scene height for Arcade-to-Qt Y-axis inversion.
            selected_step_path: Optional StepPath highlighted with emphasis styling.
        """
        painter.save()
        for seg in segments:
            is_selected = selected_step_path is not None and seg.step_path == selected_step_path
            color = QColor(255, 196, 0, 240) if is_selected else QColor(0, 210, 255, 190)
            pen = QPen(color, 3.0 if is_selected else 2.0, Qt.PenStyle.DashLine)
            painter.setPen(pen)

            p1 = QPointF(float(seg.start_game.x), scene_height - float(seg.start_game.y))
            p2 = QPointF(float(seg.end_game.x), scene_height - float(seg.end_game.y))
            painter.drawLine(p1, p2)
            CutsceneOverlayRenderer._draw_arrowhead(painter=painter, start=p1, end=p2, color=color)
            CutsceneOverlayRenderer._draw_target_ghost(
                painter=painter,
                center=p2,
                step_number=seg.step_number,
                color=color,
                highlighted=is_selected,
            )
        painter.restore()

    @staticmethod
    def _draw_arrowhead(*, painter: QPainter, start: QPointF, end: QPointF, color: QColor) -> None:
        """Draw a directional arrowhead at the segment endpoint."""
        dx = end.x() - start.x()
        dy = end.y() - start.y()
        length = math.hypot(dx, dy)
        if length < 1e-3:
            return
        angle = math.atan2(dy, dx)
        arrow_len = 10.0
        wing = math.radians(28.0)
        left = QPointF(
            end.x() - arrow_len * math.cos(angle - wing),
            end.y() - arrow_len * math.sin(angle - wing),
        )
        right = QPointF(
            end.x() - arrow_len * math.cos(angle + wing),
            end.y() - arrow_len * math.sin(angle + wing),
        )
        painter.setPen(QPen(color, 2.0))
        painter.drawLine(end, left)
        painter.drawLine(end, right)

    @staticmethod
    def _draw_target_ghost(
        *,
        painter: QPainter,
        center: QPointF,
        step_number: int,
        color: QColor,
        highlighted: bool,
    ) -> None:
        """Draw a translucent ghost marker and step number badge at the walk_to destination."""
        radius = 9.0 if highlighted else 7.0
        fill = QColor(color.red(), color.green(), color.blue(), 80 if highlighted else 45)
        painter.setBrush(QBrush(fill))
        painter.setPen(QPen(color, 2.0))
        painter.drawEllipse(center, radius, radius)
        painter.drawText(QPointF(center.x() + radius + 3.0, center.y() - radius), f"#{step_number}")
