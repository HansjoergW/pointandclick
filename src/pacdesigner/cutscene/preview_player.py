"""Lightweight non-mutating in-editor choreography preview player for pacdesigner."""

import math
from dataclasses import dataclass, field

from PySide6.QtCore import QObject, QTimer, Signal

from pacdesigner.canvaspane.cutscene_overlay import resolve_initial_entity_positions
from pacdesigner.state.cutscene_mutator import StepPath
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.narrative.cutscenes.models import (
    CutsceneStepCameraReset,
    CutsceneStepCameraZoom,
    CutsceneStepFaceEntity,
    CutsceneStepModel,
    CutsceneStepParallel,
    CutsceneStepPlayAnimation,
    CutsceneStepReturnToOrigin,
    CutsceneStepSequential,
    CutsceneStepStartDialog,
    CutsceneStepWait,
    CutsceneStepWalkTo,
)
from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.navigation.pathfinding import find_path


@dataclass
class EntityPreviewState:
    """Ephemeral visual state of an entity during in-editor cutscene preview."""

    position: Point
    direction: str = "down"
    animation: str = "idle"


@dataclass(frozen=True)
class DialogCallout:
    """Non-blocking canvas dialogue preview callout emitted for start_dialog steps."""

    step_path: StepPath
    speaker: str | None
    text: str


@dataclass
class _ActiveBranch:
    """Runtime execution cursor for a sequential list of steps."""

    steps: list[CutsceneStepModel]
    prefix: StepPath
    index: int = 0
    remaining_time: float = 0.0
    waypoints: list[Point] = field(default_factory=list)
    child_branches: list["_ActiveBranch"] = field(default_factory=list)
    initialized: bool = False
    is_parallel: bool = False


class CutscenePreviewPlayer(QObject):
    """Drives non-mutating in-editor choreography preview with snapshot and restore."""

    state_updated = Signal()
    active_steps_changed = Signal(object)  # payload: set[StepPath]
    callout_changed = Signal(object)  # payload: DialogCallout | None
    playback_finished = Signal()

    def __init__(
        self,
        *,
        context: DocumentContext,
        walk_speed: float = 160.0,
        dialog_preview_delay: float = 1.5,
        parent: QObject | None = None,
    ) -> None:
        """Initialize CutscenePreviewPlayer.

        Args:
            context: Active DocumentContext (never mutated or dirtied during preview).
            walk_speed: Preview walk speed in virtual pixels per second.
            dialog_preview_delay: Auto-advance delay for start_dialog callouts in seconds.
            parent: Optional parent QObject.
        """
        super().__init__(parent)
        self._context: DocumentContext = context
        self._walk_speed: float = walk_speed
        self._dialog_preview_delay: float = dialog_preview_delay

        self._playing: bool = False
        self._paused: bool = False
        self._cutscene_id: str | None = None
        self._snapshot_entities: dict[str, EntityPreviewState] = {}
        self._entity_states: dict[str, EntityPreviewState] = {}
        self._stored_origins: dict[str, Point] = {}
        self._camera_zoom: float = 1.0
        self._camera_target_entity_id: str | None = None
        self._active_callout: DialogCallout | None = None
        self._root_branch: _ActiveBranch | None = None
        self._timer: QTimer = QTimer(self)
        self._timer.setInterval(33)
        self._timer.timeout.connect(lambda: self.tick(delta_time=0.033))

    @property
    def is_playing(self) -> bool:
        """Return True if choreography preview is actively playing."""
        return self._playing and not self._paused

    @property
    def is_paused(self) -> bool:
        """Return True if choreography preview is currently paused."""
        return self._paused

    @property
    def entity_states(self) -> dict[str, EntityPreviewState]:
        """Return current ephemeral entity preview states."""
        return self._entity_states

    @property
    def camera_zoom(self) -> float:
        """Return current preview camera zoom factor."""
        return self._camera_zoom

    @property
    def active_callout(self) -> DialogCallout | None:
        """Return active start_dialog preview callout, if any."""
        return self._active_callout

    def _capture_snapshot(self) -> None:
        """Snapshot baseline entity positions, directions, animations, and camera state."""
        initial_positions = resolve_initial_entity_positions(scene=self._context.scene)
        self._snapshot_entities = {
            eid: EntityPreviewState(position=Point(x=float(pt.x), y=float(pt.y)))
            for eid, pt in initial_positions.items()
        }
        self._restore_snapshot()

    def _restore_snapshot(self) -> None:
        """Restore all ephemeral entity states and camera framing from snapshot."""
        self._entity_states = {
            eid: EntityPreviewState(
                position=Point(x=st.position.x, y=st.position.y),
                direction=st.direction,
                animation=st.animation,
            )
            for eid, st in self._snapshot_entities.items()
        }
        self._stored_origins.clear()
        self._camera_zoom = 1.0
        self._camera_target_entity_id = None
        self._set_callout(callout=None)

    def _set_callout(self, *, callout: DialogCallout | None) -> None:
        """Update active dialogue preview callout and emit callout_changed if altered."""
        if self._active_callout != callout:
            self._active_callout = callout
            self.callout_changed.emit(callout)

    def play(self, *, cutscene_id: str) -> None:
        """Start or resume in-editor preview for cutscene_id without mutating SceneModel.

        Args:
            cutscene_id: Target cutscene identifier in SceneModel.cutscenes.
        """
        if self._paused and self._cutscene_id == cutscene_id and self._root_branch is not None:
            self._paused = False
            self._playing = True
            self._timer.start()
            return

        steps = self._context.scene.cutscenes.get(cutscene_id)
        if not steps:
            return
        self._cutscene_id = cutscene_id
        self._capture_snapshot()
        self._root_branch = _ActiveBranch(steps=list(steps), prefix=())
        self._playing = True
        self._paused = False
        self._timer.start()
        self._emit_active_paths()
        self.state_updated.emit()

    def pause(self) -> None:
        """Pause active preview playback while retaining current preview state."""
        if self._playing:
            self._paused = True
            self._timer.stop()

    def stop(self) -> None:
        """Stop playback and restore clean scene snapshot without dirtying DocumentContext."""
        self._timer.stop()
        self._playing = False
        self._paused = False
        self._root_branch = None
        self._restore_snapshot()
        self.active_steps_changed.emit(set())
        self.state_updated.emit()

    def reset(self) -> None:
        """Reset playback back to the clean pre-preview snapshot."""
        self.stop()

    def step_forward(self, *, cutscene_id: str | None = None) -> None:
        """Start the first action and pause if idle, or advance one step while paused.

        Args:
            cutscene_id: Optional cutscene identifier to start if preview is idle.
        """
        if self._root_branch is None:
            target_id = cutscene_id or self._cutscene_id or self._context.selected_cutscene_id
            if target_id is None:
                return
            steps = self._context.scene.cutscenes.get(target_id)
            if not steps:
                return
            self._cutscene_id = target_id
            self._capture_snapshot()
            self._root_branch = _ActiveBranch(steps=list(steps), prefix=())
            self._playing = True
            self._paused = True
        elif not self._paused:
            self.pause()

        self._advance_branch(branch=self._root_branch, delta_time=0.0, force_complete=True)
        self._finalize_if_done()

    def tick(self, *, delta_time: float) -> None:
        """Advance choreography simulation by delta_time seconds.

        Args:
            delta_time: Elapsed simulation time step in seconds.
        """
        if not self.is_playing or self._root_branch is None:
            return
        self._advance_branch(branch=self._root_branch, delta_time=max(0.0, delta_time), force_complete=False)
        self._finalize_if_done()

    def _finalize_if_done(self) -> None:
        """Emit state updates and finish playback when root branch completes."""
        self._emit_active_paths()
        self.state_updated.emit()
        if self._root_branch is not None and self._root_branch.index >= len(self._root_branch.steps):
            self._timer.stop()
            self._playing = False
            self._paused = False
            self._set_callout(callout=None)
            self.active_steps_changed.emit(set())
            self.playback_finished.emit()

    def _emit_active_paths(self) -> None:
        """Collect and emit all StepPaths currently executing."""
        active: set[StepPath] = set()
        if self._root_branch is not None:
            self._collect_active_paths(branch=self._root_branch, out=active)
        self.active_steps_changed.emit(active)

    def _collect_active_paths(self, *, branch: _ActiveBranch, out: set[StepPath]) -> None:
        """Recursively gather active StepPaths across sequential/parallel branches."""
        if branch.index >= len(branch.steps):
            return
        path = (*branch.prefix, branch.index)
        out.add(path)
        for child in branch.child_branches:
            self._collect_active_paths(branch=child, out=out)

    def _walkbox_polygon(self) -> Polygon | None:
        """Build a continuous Polygon from SceneModel.player.walkbox for A* pathfinding."""
        verts = self._context.scene.player.walkbox.vertices
        if len(verts) < 3:
            return None
        return Polygon(vertices=[Point(x=float(v.x), y=float(v.y)) for v in verts])

    def _init_step(self, *, branch: _ActiveBranch, step: CutsceneStepModel, path: StepPath) -> None:
        """Initialize ephemeral execution state when entering a step."""
        branch.initialized = True
        branch.remaining_time = 0.0
        branch.waypoints = []
        branch.child_branches = []

        if isinstance(step, CutsceneStepParallel):
            branch.is_parallel = True
            branch.child_branches = [_ActiveBranch(steps=[child], prefix=(*path,)) for child in step.steps]
        elif isinstance(step, CutsceneStepSequential):
            branch.is_parallel = False
            branch.child_branches = [_ActiveBranch(steps=list(step.steps), prefix=path)]
        elif isinstance(step, CutsceneStepWalkTo):
            self._init_walk_to(branch=branch, step=step)
        elif isinstance(step, CutsceneStepReturnToOrigin):
            origin = self._stored_origins.get(step.entity_id)
            st = self._entity_states.get(step.entity_id)
            if origin is not None and st is not None:
                branch.waypoints = find_path(start=st.position, end=origin, walkbox=self._walkbox_polygon())
        else:
            self._init_non_movement_step(branch=branch, step=step, path=path)

    def _init_non_movement_step(self, *, branch: _ActiveBranch, step: CutsceneStepModel, path: StepPath) -> None:
        """Initialize facing, animation, timing, dialogue, or camera preview steps."""
        if isinstance(step, CutsceneStepFaceEntity):
            if step.entity_id in self._entity_states:
                self._entity_states[step.entity_id].direction = step.direction
        elif isinstance(step, CutsceneStepPlayAnimation):
            if step.entity_id in self._entity_states:
                self._entity_states[step.entity_id].animation = step.animation
            branch.remaining_time = 0.5 if step.should_wait else 0.0
        elif isinstance(step, CutsceneStepWait):
            branch.remaining_time = step.duration
        elif isinstance(step, CutsceneStepStartDialog):
            self._set_callout(callout=DialogCallout(step_path=path, speaker=step.speaker, text=step.dialog))
            branch.remaining_time = self._dialog_preview_delay
        elif isinstance(step, CutsceneStepCameraZoom):
            self._camera_zoom = step.zoom
            self._camera_target_entity_id = step.target_entity_id
            branch.remaining_time = step.duration if step.should_wait else 0.0
        elif isinstance(step, CutsceneStepCameraReset):
            self._camera_zoom = 1.0
            self._camera_target_entity_id = None
            branch.remaining_time = step.duration if step.should_wait else 0.0

    def _init_walk_to(self, *, branch: _ActiveBranch, step: CutsceneStepWalkTo) -> None:
        """Compute Walkbox A* path for a walk_to step."""
        st = self._entity_states.get(step.entity_id)
        if st is None:
            return
        if step.is_origin_stored:
            self._stored_origins[step.entity_id] = Point(x=st.position.x, y=st.position.y)
        if step.target == "relative_entity" and step.target_entity_id in self._entity_states:
            base = self._entity_states[step.target_entity_id].position
            off = step.offset
            end_pt = Point(x=base.x + (off.x if off else 0.0), y=base.y + (off.y if off else 0.0))
        elif step.position is not None:
            end_pt = Point(x=float(step.position.x), y=float(step.position.y))
        else:
            return
        branch.waypoints = find_path(start=st.position, end=end_pt, walkbox=self._walkbox_polygon())

    def _advance_branch(self, *, branch: _ActiveBranch, delta_time: float, force_complete: bool) -> bool:
        """Advance a branch by delta_time; returns True when the branch is finished."""
        while branch.index < len(branch.steps):
            step = branch.steps[branch.index]
            path = (*branch.prefix, branch.index)
            if not branch.initialized:
                self._init_step(branch=branch, step=step, path=path)

            done = self._tick_active_step(
                branch=branch,
                step=step,
                delta_time=delta_time,
                force_complete=force_complete,
            )
            if not done:
                return False

            if isinstance(step, CutsceneStepStartDialog):
                self._set_callout(callout=None)
            branch.index += 1
            branch.initialized = False
            if force_complete:
                return branch.index >= len(branch.steps)
        return True

    def _tick_active_step(
        self,
        *,
        branch: _ActiveBranch,
        step: CutsceneStepModel,
        delta_time: float,
        force_complete: bool,
    ) -> bool:
        """Tick the current initialized step; returns True if step finished."""
        if isinstance(step, (CutsceneStepParallel, CutsceneStepSequential)):
            all_done = True
            for child in branch.child_branches:
                if not self._advance_branch(branch=child, delta_time=delta_time, force_complete=force_complete):
                    all_done = False
            return all_done

        if isinstance(step, (CutsceneStepWalkTo, CutsceneStepReturnToOrigin)):
            return self._tick_walk(
                entity_id=step.entity_id,
                waypoints=branch.waypoints,
                delta_time=delta_time,
                force_complete=force_complete,
            )

        if force_complete:
            branch.remaining_time = 0.0
            return True

        branch.remaining_time -= delta_time
        return branch.remaining_time <= 0.0

    def _tick_walk(
        self,
        *,
        entity_id: str,
        waypoints: list[Point],
        delta_time: float,
        force_complete: bool,
    ) -> bool:
        """Advance an entity along its A* waypoints."""
        st = self._entity_states.get(entity_id)
        if st is None or not waypoints:
            return True
        if force_complete:
            final = waypoints[-1]
            st.position = Point(x=final.x, y=final.y)
            waypoints.clear()
            return True

        budget = self._walk_speed * delta_time
        while waypoints and budget > 0.0:
            nxt = waypoints[0]
            dx = nxt.x - st.position.x
            dy = nxt.y - st.position.y
            dist = math.hypot(dx, dy)
            if dist <= budget:
                st.position = Point(x=nxt.x, y=nxt.y)
                waypoints.pop(0)
                budget -= dist
            else:
                ratio = budget / dist
                st.position = Point(x=st.position.x + dx * ratio, y=st.position.y + dy * ratio)
                budget = 0.0
        return len(waypoints) == 0
