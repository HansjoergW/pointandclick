// Scene: room_alley — Alley narrative knots

// ============================================================
// Alley: Search near the trash can
// ============================================================
=== search_alley ===
{ knows_key_location and not has_item_key:
    dialogue.alley.search_alley.found
    ~ has_item_key = true
    # EVENT: ADD_ITEM(item.key)
- else:
    { not knows_key_location:
        dialogue.alley.search_alley.nothing
    - else:
        dialogue.alley.search_alley.already_found
    }
}
-> END
