"""Pure CRUD, ID validation, and distance clamping helpers for static audio emitters."""

from __future__ import annotations

from pacframework.core.audio.models import AudioEmitterModel
from pacframework.core.scene.models import SceneAudioConfig, SceneModel


def list_static_audio_emitters(*, scene: SceneModel) -> list[AudioEmitterModel]:
    """Return all static positional audio emitters (target_entity_id is None).

    Args:
        scene: Active SceneModel to inspect.

    Returns:
        Ordered list of static AudioEmitterModel instances.
    """
    if scene.audio is None:
        return []
    return [emitter for emitter in scene.audio.emitters if emitter.target_entity_id is None]


def get_static_audio_emitter(*, scene: SceneModel, emitter_id: str) -> AudioEmitterModel | None:
    """Look up a static positional audio emitter by its unique identifier.

    Args:
        scene: Active SceneModel to inspect.
        emitter_id: Unique emitter identifier.

    Returns:
        Matching static AudioEmitterModel, or None if not found.
    """
    if scene.audio is None:
        return None
    for emitter in scene.audio.emitters:
        if emitter.target_entity_id is None and emitter.id == emitter_id:
            return emitter
    return None


def is_audio_emitter_id_unique(
    *,
    scene: SceneModel,
    candidate_id: str,
    exclude_id: str | None = None,
) -> bool:
    """Check whether a candidate emitter ID is non-empty and unique across all scene emitters.

    Args:
        scene: Active SceneModel to inspect.
        candidate_id: Proposed emitter identifier.
        exclude_id: Optional existing emitter ID to ignore during rename checks.

    Returns:
        True if candidate_id is non-empty (after stripping) and unused by any other emitter.
    """
    normalized = candidate_id.strip()
    if not normalized:
        return False
    if scene.audio is None:
        return True
    for emitter in scene.audio.emitters:
        if exclude_id is not None and emitter.id == exclude_id:
            continue
        if emitter.id == normalized:
            return False
    return True


def generate_unique_audio_emitter_id(*, scene: SceneModel, prefix: str = "emitter") -> str:
    """Generate the lowest available sequential unique emitter ID (`<prefix>_N`).

    Args:
        scene: Active SceneModel to inspect.
        prefix: Base prefix for generated identifiers.

    Returns:
        Unique emitter identifier string such as ``emitter_1``.
    """
    existing_ids: set[str] = {emitter.id for emitter in scene.audio.emitters} if scene.audio is not None else set()
    counter = 1
    while f"{prefix}_{counter}" in existing_ids:
        counter += 1
    return f"{prefix}_{counter}"


def clamp_emitter_distances(*, min_distance: int, max_distance: int) -> tuple[int, int]:
    """Clamp emitter attenuation radii to valid domain invariants.

    Ensures ``min_distance >= 0`` and ``max_distance >= max(1, min_distance)``.

    Args:
        min_distance: Proposed inner full-volume radius in virtual pixels.
        max_distance: Proposed outer zero-volume falloff radius in virtual pixels.

    Returns:
        Tuple of ``(clamped_min_distance, clamped_max_distance)``.
    """
    clamped_min = max(0, min_distance)
    clamped_max = max(1, clamped_min, max_distance)
    return clamped_min, clamped_max


def add_static_audio_emitter(
    *,
    scene: SceneModel,
    emitter: AudioEmitterModel,
    index: int | None = None,
) -> None:
    """Insert or append a deep copy of a static AudioEmitterModel into ``scene.audio.emitters``.

    Initializes ``scene.audio`` if it is currently None.

    Args:
        scene: Target SceneModel to mutate.
        emitter: Static AudioEmitterModel to insert.
        index: Optional list index for deterministic undo restoration.
    """
    if scene.audio is None:
        scene.audio = SceneAudioConfig()
    copied = emitter.model_copy(deep=True)
    if index is not None and 0 <= index <= len(scene.audio.emitters):
        scene.audio.emitters.insert(index, copied)
    else:
        scene.audio.emitters.append(copied)


def update_static_audio_emitter(
    *,
    scene: SceneModel,
    emitter_id: str,
    updated: AudioEmitterModel,
) -> bool:
    """Replace an existing static AudioEmitterModel in-place with a deep copy of ``updated``.

    Args:
        scene: Target SceneModel to mutate.
        emitter_id: Current identifier of the static emitter to replace.
        updated: Replacement AudioEmitterModel snapshot.

    Returns:
        True if a matching static emitter was updated, False otherwise.
    """
    if scene.audio is None:
        return False
    for idx, existing in enumerate(scene.audio.emitters):
        if existing.target_entity_id is None and existing.id == emitter_id:
            scene.audio.emitters[idx] = updated.model_copy(deep=True)
            return True
    return False


def remove_static_audio_emitter(
    *,
    scene: SceneModel,
    emitter_id: str,
) -> tuple[int, AudioEmitterModel] | None:
    """Remove a static AudioEmitterModel from ``scene.audio.emitters``.

    Args:
        scene: Target SceneModel to mutate.
        emitter_id: Identifier of the static emitter to remove.

    Returns:
        Tuple of ``(original_index, removed_emitter)`` if found, or None.
    """
    if scene.audio is None:
        return None
    for idx, existing in enumerate(scene.audio.emitters):
        if existing.target_entity_id is None and existing.id == emitter_id:
            removed = scene.audio.emitters.pop(idx)
            return idx, removed
    return None
