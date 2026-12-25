// Point & Click Adventure — Main Story Entry Point (MVP: Key Puzzle)
// Engine: Ink via bink
// All game state flags are declared here; scene narrative logic is modularized via INCLUDE.
// All user-facing text is externalized to data/i18n/{lang}/dialogues/{scope}.yaml

VAR knows_key_location = false
VAR has_item_small_key = true
VAR has_item_key = false
VAR has_item_gem_ring = false
VAR door_unlocked = false

INCLUDE common/fallbacks.ink
INCLUDE ../../scenes/noir/room_street/story.ink
INCLUDE ../../scenes/noir/room_alley/story.ink
INCLUDE ../../scenes/noir/room_inside/story.ink
