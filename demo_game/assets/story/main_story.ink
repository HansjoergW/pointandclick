// Point & Click Adventure — Main Story (MVP: Key Puzzle)
// Engine: Ink via ink-py
// All game state flags are managed here, NOT in Python code.
// All user-facing text is externalized to data/i18n/{lang}/dialogues/main_story.json

VAR knows_key_location = false
VAR has_item_small_key = true
VAR has_item_key = false
VAR has_item_gem_ring = false
VAR door_unlocked = false

// ============================================================
// Street: Pick up the sparkling gem ring
// ============================================================
=== pickup_ring ===
{ not has_item_gem_ring:
    dialogue.pickup_ring.success
    ~ has_item_gem_ring = true
    # EVENT: ADD_ITEM(item.gem_ring)
- else:
    dialogue.pickup_ring.already_taken
}
-> END

// ============================================================
// NPC: Old Man on the Street
// ============================================================
=== npc_talk ===
{ not knows_key_location:
    dialogue.npc_talk.hint
    ~ knows_key_location = true
- else:
    dialogue.npc_talk.repeat
}
-> END

// ============================================================
// Alley: Search near the trash can
// ============================================================
=== search_alley ===
{ knows_key_location and not has_item_key:
    dialogue.search_alley.found
    ~ has_item_key = true
    # EVENT: ADD_ITEM(item.key)
- else:
    { not knows_key_location:
        dialogue.search_alley.nothing
    - else:
        dialogue.search_alley.already_found
    }
}
-> END


// ============================================================
// Street: Use key ITEM on tavern door
// ============================================================
=== unlock_door ===
{ not door_unlocked:
    dialogue.unlock_door.success
    ~ door_unlocked = true
    # EVENT: PLAY_JINGLE(puzzle_solved)
    # EVENT: CHANGE_SCENE(room_inside)
- else:
    dialogue.enter_door.success
    # EVENT: CHANGE_SCENE(room_inside)
}
-> END

// ============================================================
// Street: Normal click on tavern door (without item)
// ============================================================
=== enter_door ===
{ door_unlocked:
    dialogue.enter_door.success
    # EVENT: CHANGE_SCENE(room_inside)
- else:
    dialogue.enter_door.locked
}
-> END

// ============================================================
// Global fallback when an item does not match any hotspot action
// ============================================================
=== fallback_use_item ===
dialogue.fallback_use_item
-> END


