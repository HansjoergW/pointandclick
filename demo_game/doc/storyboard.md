# Storyboard — "Key Puzzle" Minigame (MVP)

This storyboard documents the narrative plot, visual design, audio atmosphere, and interactive progression of the 3-screen MVP minigame.

---

## Game Overview & Mood

The game is set in a dark, atmospheric fantasy-noir town at late dusk/twilight. The visual style relies on low-key lighting, soft mist, and rich contrast.

- **Art Direction:** Low-light pixel art with neon/gaslight highlights, deep shadow play, and a layered parallax effect.
- **General Tone:** Mysterious, slightly melancholic, but inviting.
- **Central Objective:** Find the lost rusty key to gain entrance to the warmth of the local tavern.

### Visual Assets Specification
All background and foreground scene assets must conform to these dimensions and file paths:
- **Resolution:** 800x600 pixels (aspect ratio 4:3).
- **Format:** PNG format (with alpha channel for foreground transparency).
- **Directory:** `assets/backgrounds/`

| Scene ID | Asset Type | File Path | Description |
| :--- | :--- | :--- | :--- |
| `room_street` | Background | `assets/backgrounds/street_bg.png` | Main street view under gaslight. |
| `room_street` | Foreground | `assets/backgrounds/street_fg.png` | Foreground silhouette (mist/lamppost) for parallax depth. |
| `room_alley` | Background | `assets/backgrounds/alley_bg.png` | Dark alleyway next to trash bin. |
| `room_inside` | Background | `assets/backgrounds/inside_bg.png` | Warm tavern interior with fireplace. |

---

## Scene 1: The Street (`room_street`)

### Atmosphere
- **Time of Day / Lighting:** Late twilight. A single gas street lamp casts a warm, flickering cone of yellow light onto the center of the wet cobblestones. The rest of the street is bathed in deep indigo shadows.
- **Visual Details:** In the foreground, misty air drifts by. A wooden tavern door is visible to the right, glowing softly from the light inside. To the left, an old man leans quietly against a damp brick wall.
- **Background Music (BGM):** A slow, melancholic accordion tune accompanied by a distant, muted wind chimes melody.
- **Ambient SFX:** Muffled wind howling, distant thunder rumble, and the quiet crackle of the gas lamp.

### Interactive Elements & Progression
1. **Alter Mann (NPC Hotspot):**
   - *Look:* "Ein alter Mann lehnt an der Hauswand. Er sieht aus, als wüsste er einiges."
   - *Interaction:* The player speaks to him.
     - **Initially:** He reveals the clue: *"Der Schlüssel? Ich habe gesehen, wie er in der Gasse neben der Mülltonne verloren wurde."* (Triggers flag `knows_key_location = true`).
     - **Subsequent conversations:** He asks: *"Hattest du schon Erfolg in der Gasse?"*
2. **Holztür (Tavern Door Hotspot):**
   - *Look:* "Die alte Holztür zur Taverne. Dahinter klingt es warm und einladend."
   - *Interaction (Before finding key):* Attempting to open it yields: *"Die Tür ist verschlossen. Du brauchst einen Schlüssel."*
   - *Interaction (With key in inventory):* Unlocks the door with a loud click: *"Das Schloss knackt laut. Die Tür ist offen!"* (Triggers scene transition to `room_inside`).
3. **Zur Gasse (Exit Hotspot):**
   - *Interaction:* Moves the player character to the left boundary and loads the Alley scene.

---

## Scene 2: The Alley (`room_alley`)

### Atmosphere
- **Time of Day / Lighting:** Pitch dark night. A narrow brick passage lit only by the pale, cold moonlight filtering down from between high rooftops.
- **Visual Details:** Puddles reflect the moonlight. A dented metal trash can stands near a pile of discarded wooden crates. Steam rises from sewer grates.
- **Background Music (BGM):** The music becomes minimal, fading into low-frequency bass drones.
- **Ambient SFX:** Rhythmic dripping of water from a broken rain gutter, squeaking of rats, and the rustling of wind blowing through trash.

### Interactive Elements & Progression
1. **Mülltonne (Trash Can Hotspot):**
   - *Look:* "Eine verbeulte Mülltonne. Es riecht nicht gut."
   - *Interaction (Without clue):* Checking it yields: *"Hier ist nichts Interessantes außer Unrat."*
   - *Interaction (With clue, before key):* The player searches the dirt near the bin: *"Du durchsuchst die Ecke... Gefunden! Ein rostiger Schlüssel liegt im Dreck."* (Adds `key` to inventory; triggers flag `has_key = true`).
   - *Interaction (After key found):* *"Du hast hier bereits den Schlüssel gefunden."*
2. **Zurück zur Straße (Exit Hotspot):**
   - *Interaction:* Walk right to return to the main street.

---

## Scene 3: Tavern Interior (`room_inside`)

### Atmosphere
- **Time of Day / Lighting:** Extremely warm, bright interior. The scene is illuminated by a roaring fireplace to the side and hanging candle chandeliers.
- **Visual Details:** Wooden beams, tables, shadow play on the rustic tavern walls. The player character spawns inside next to the entrance door.
- **Background Music (BGM):** A lively, warm lute and whistle melody.
- **Ambient SFX:** The crackling fire, faint clinking of mugs, and low murmur of cozy tavern guests.

### Interactive Elements & Progression
1. **Hinaus zur Straße (Exit Hotspot):**
   - *Interaction:* The player can click the entrance door to step back out into the cold street (transitions back to `room_street`).
2. **Mission Complete:**
   - Entering this room successfully completes the core puzzle loop of the minigame.
