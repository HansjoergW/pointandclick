// Scene: room_street — Street narrative knots

// ============================================================
// Street: Pick up the sparkling gem ring
// ============================================================
=== pickup_ring ===
{ not has_item_gem_ring:
    dialogue.street.pickup_ring.success
    ~ has_item_gem_ring = true
    # EVENT: ADD_ITEM(item.gem_ring)
- else:
    dialogue.street.pickup_ring.already_taken
}
-> END

// ============================================================
// NPC: Old Man on the Street
// ============================================================
=== npc_talk ===
{ not knows_key_location:
    dialogue.street.npc_talk.hint
    ~ knows_key_location = true
- else:
    dialogue.street.npc_talk.repeat
}
-> END

// ============================================================
// Street: Use key ITEM on tavern door
// ============================================================
=== unlock_door ===
{ not door_unlocked:
    dialogue.street.unlock_door.success
    ~ door_unlocked = true
    # EVENT: PLAY_JINGLE(puzzle_solved)
    # EVENT: CHANGE_SCENE(room_inside)
- else:
    dialogue.street.enter_door.success
    # EVENT: CHANGE_SCENE(room_inside)
}
-> END

// ============================================================
// Street: Normal click on tavern door (without item)
// ============================================================
=== enter_door ===
{ door_unlocked:
    dialogue.street.enter_door.success
    # EVENT: CHANGE_SCENE(room_inside)
- else:
    dialogue.street.enter_door.locked
}
-> END
