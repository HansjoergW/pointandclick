// Point & Click Adventure — Main Story (MVP: Key Puzzle)
// Engine: Ink via ink-py
// All game state flags are managed here, NOT in Python code.

VAR knows_key_location = false
VAR has_key = false
VAR door_unlocked = false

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
// Street: Use key on the tavern door
// ============================================================
=== use_key_on_door ===
{ has_key and not door_unlocked:
    Das Schloss knackt laut. Die Tür ist offen!
    ~ door_unlocked = true
    # EVENT: CHANGE_SCENE(room_inside)
- else:
    { not has_key:
        Die Tür ist verschlossen. Du brauchst einen Schlüssel.
    - else:
        Du betrittst die Taverne.
        # EVENT: CHANGE_SCENE(room_inside)
    }
}
-> END
