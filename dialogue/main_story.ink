// Point & Click Adventure — Main Story (MVP: Key Puzzle)
// Engine: Ink via ink-py
// All game state flags are managed here, NOT in Python code.

VAR knows_key_location = false
VAR has_key = false
VAR has_gem_ring = false
VAR door_unlocked = false

// ============================================================
// Street: Pick up the sparkling gem ring
// ============================================================
=== pickup_ring ===
{ not has_gem_ring:
    Du hebst den funkelnden Smaragd-Ring auf. Er strahlt in einem satten Grün.
    ~ has_gem_ring = true
    # EVENT: ADD_ITEM(gem_ring)
- else:
    Hier liegt kein Ring mehr.
}
-> END

// ============================================================
// NPC: Old Man on the Street
// ============================================================
=== npc_talk ===
{ not knows_key_location:
    Alter Mann: "Der Schlüssel? Ich habe gesehen, wie er in der Gasse neben der Mülltonne verloren wurde."
    ~ knows_key_location = true
- else:
    Alter Mann: "Hattest du schon Erfolg in der Gasse?"
}
-> END

// ============================================================
// Alley: Search near the trash can
// ============================================================
=== search_alley ===
{ knows_key_location and not has_key:
    Du durchsuchst die Ecke... Gefunden! Ein rostiger Schlüssel liegt im Dreck.
    ~ has_key = true
    # EVENT: ADD_ITEM(key)
- else:
    { not knows_key_location:
        Hier ist nichts Interessantes außer Unrat.
    - else:
        Du hast hier bereits den Schlüssel gefunden.
    }
}
-> END

// ============================================================
// Street: Use key ITEM on tavern door
// ============================================================
=== unlock_door ===
{ not door_unlocked:
    Das Schloss knackt laut. Die Tür ist offen!
    ~ door_unlocked = true
    # EVENT: CHANGE_SCENE(room_inside)
- else:
    Du betrittst die Taverne.
    # EVENT: CHANGE_SCENE(room_inside)
}
-> END

// ============================================================
// Street: Normal click on tavern door (without item)
// ============================================================
=== enter_door ===
{ door_unlocked:
    Du betrittst die Taverne.
    # EVENT: CHANGE_SCENE(room_inside)
- else:
    Die Tür ist fest verschlossen. Du benötigst den passenden Schlüssel.
}
-> END

// ============================================================
// Global fallback when an item does not match any hotspot action
// ============================================================
=== fallback_use_item ===
Das bringt hier nichts oder der Gegenstand passt nicht.
-> END

