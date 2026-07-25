"""
Animation — Sprite-sheet renderer and animation state machine.

Responsibilities:
- Load sprite-sheet manifests (JSON)
- Manage animation states (walk_left, idle, talk, etc.)
- Render current frame from sprite-sheet
- Trigger sound events on specific frames
"""


# TODO: Implement SpriteAnimator class
# - load_manifest(path: str) -> load sprite.schema.json manifest
# - set_state(state: str) -> switch animation state
# - update(delta_time: float) -> advance frame
# - get_current_frame() -> return current frame rect/texture
