# MVP Implementation Backlog

This backlog outlines all the necessary tasks to complete the MVP ("Key Puzzle" Minigame).

## Division of Responsibilities

### AI Autonomous Tasks
- **Coding:** Implementing the Python core logic, including `InkRunner` integration, engine-to-narrative bindings, inventory UI, drawing/rendering routines, and basic pathfinding/walking.
- **Testing:** Writing unit and integration tests under `tests/` and ensuring 90%+ code coverage.
- **Validation:** JSON schema validation for scenes, sprites, and inventory.
- **Linting & Formatting:** Running Ruff format/check and Pyright type-checking to keep the codebase clean.

### User Tasks (Collaboration Required)
- **Asset Creation:** Providing/drawing backgrounds (`street_bg.png`, `street_fg.png`, etc.) and character sprites (idle/walking animations).
- **Audio Assets:** Providing sound effects or background music (if desired).
- **Dependency Approval:** Reviewing and approving the installation of new dependencies (e.g., `ink-py` or other Ink parser libraries).
- **Playtesting:** Running and testing the visual components since the AI runs in a headless environment and cannot visually playtest the OpenGL arcade window.

---

## 1. Setup & Dependencies

- [x] **Task 1.1: Ink Parser Library Approval & Installation**
  - **Description:** Ink integration requires a runtime (e.g., `ink-py` / `ink-purchased` / compiling to JSON using `inklecate` and reading it).
  - **Responsibility:** AI proposes library options; User approves; AI installs and updates `pyproject.toml`.
  - **Verification:** `poetry install` succeeds.

---

## 2. Narrative Bridge (Ink Integration)

- [x] **Task 2.1: Implement `InkRunner` Class**
  - **Description:** Complete the implementation in [ink_runner.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/narrative/ink_runner.py) to load compiled story JSON files, evaluate knots/stitches, and get/set story variables.
  - **Responsibility:** AI.
  - **Verification:** Unit tests in `tests/test_gameplay.py` passing for the running story.

- [x] **Task 2.2: Compile Ink Script to JSON**
  - **Description:** Set up a compilation workflow or build script to compile `dialogue/main_story.ink` into `dialogue/main_story.json` so the Python runtime can load it.
  - **Responsibility:** AI (scripting), User (approving tool dependencies like `inklecate`).
  - **Verification:** `main_story.json` is generated and loaded successfully.

---

## 3. Graphics & Asset Pipeline

- [x] **Task 3.1: Provide Background & Foreground Images**
  - **Description:** Create images for `room_street` (background + foreground layer for parallax/depth), `room_alley`, and `room_inside`.
  - **Responsibility:** User (can request AI to generate placeholders using the image generation tool, but final art is up to User).
  - **Verification:** PNG files present in `assets/backgrounds/`.

- [x] **Task 3.2: Provide Player Sprite Sheet**
  - **Description:** Create sprite sheet for player characters (idle, walking left/right).
  - **Responsibility:** User / AI (Aseprite or PNG format).
  - **Verification:** Sprite sheet and JSON manifest (conforming to `sprite.schema.json`) present in `assets/sprites/`.

- [x] **Task 3.3: Implement Asset Pipeline (Aseprite CLI Export) — SKIPPED**
  - **Description:** Implement `scripts/export_sprites.py` to automate exporting sprites from Aseprite (if used). (Skipped: compiled directly from PNG frames using PIL in scripts/build_player_spritesheet.py).
  - **Responsibility:** AI.
  - **Verification:** N/A.

---

## 4. Engine & UI Rendering

- [x] **Task 4.1: Render Background & Foreground Layers**
  - **Description:** Implement image loading and z-ordered drawing of background/foreground PNGs in `SceneManager` / `GameWindow.on_draw`.
  - **Responsibility:** AI.
  - **Verification:** Run game and visually inspect (User).

- [x] **Task 4.2: Draw Walkbox and Hotspots (Debug Mode)**
  - **Description:** Add a debug toggling key (e.g., `F3` or `D`) to render the walkbox outlines and hotspot polygon outlines to assist with positioning/testing.
  - **Responsibility:** AI.
  - **Verification:** Toggle outline rendering in-game.

- [x] **Task 4.3: Implement Dialog Textbox UI**
  - **Description:** Render dialog text overlay and NPC names at the bottom of the screen when Ink output is displayed.
  - **Responsibility:** AI.
  - **Verification:** Dialog text is legible and advances on click.

- [x] **Task 4.4: Implement Inventar / UI Bar**
  - **Description:** Implement an inventory UI bar (e.g., at the top or bottom of the screen) that shows current inventory items.
  - **Responsibility:** AI.
  - **Verification:** Items appear in inventory bar when picked up.

---

## 5. Player Character & Interaction Logic

- [x] **Task 5.1: Implement Player Movement & Basic Pathfinding**
  - **Description:** Integrate pathfinding logic (using [pathfinding.py](file:///c:/ieu/projects/pointAndClick/src/engine/pathfinding.py)) to move the player toward clicked walkable coordinates.
  - **Responsibility:** AI.
  - **Verification:** Player moves to target position, constrained inside the walkbox.

- [x] **Task 5.2: Handle Hotspot Clicks & Action Dispatching**
  - **Description:** Identify clicked hotspots, move player to their `walk_to` position, and trigger the action (either evaluating an Ink knot, changing scene, or showing description).
  - **Responsibility:** AI.
  - **Verification:** Clicking "Alter Mann" walks the player to him and triggers `npc_talk` knot.

- [x] **Task 5.3: Implement Item Use on Hotspots**
  - **Description:** Support selecting an item from the inventory and clicking a hotspot to trigger actions like `use_item_key`.
  - **Responsibility:** AI.
  - **Verification:** Clicking door with `key` selected triggers `use_key_on_door`.

---

## 6. Integration & Polish

- [x] **Task 6.1: Run Full MVP Game Loop QA**
  - **Description:** Run all QA checks (Ruff, Pyright, tests) and playtest the entire story from Street -> Alley -> Find Key -> Street -> Unlock Door -> Inside.
  - **Responsibility:** AI (QA checks/headless tests), User (Playtesting).
  - **Verification:** Mini-game is completed without crashes or story lockouts.

---

## 7. Layout & Resolution Definition

- [x] **Task 7.1: Define Main Screen, Inventory, and Dialog Layout & Resolution**
  - **Description:** Define the screen resolution and design/implement the structural layout coordinates, sizes, margins, and boundaries for the main game screen, the inventory UI bar, and the dialogue textbox UI.
  - **Responsibility:** AI.
  - **Verification:** Resolution is configured, UI components adhere to the layout rules, and QA checks pass.

- [x] **Task 7.2: Create Layout Documentation & SVG Mockup**
  - **Description:** Document screen resolution (640x360), top menu bar hover layout, inventory bar hover layout, and dialog UI box dimensions including SVG mockups in `docs/product/design/layout.md`.
  - **Responsibility:** AI.
  - **Verification:** `docs/product/design/layout.md` exists and contains layout specifications and SVG diagrams/mockups.

## 8. Art Style & Asset Definition

- [x] **Task 8.1: Define Art Style, Viewpoint & Perspective**
  - **Description:** Define the graphical style suitable for a classic point-and-click adventure (e.g., retro pixel art, stylized vector art), including the common viewpoint, alignment, and camera perspective.
  - **Responsibility:** AI & User.
  - **Verification:** Style guidelines are documented.

- [x] **Task 8.2: Define Era, Setting & Atmosphere**
  - **Description:** Define the setting, time period, and atmospheric tone of the game story to guide all visual asset creation.
  - **Responsibility:** AI & User.
  - **Verification:** Setting details are documented.

- [x] **Task 8.3: Image Generator Prompt Templates**
  - **Description:** Create specialized text prompt templates for AI image generators (like DALL-E or Midjourney) to generate consistent art style backgrounds, characters, and items.
  - **Responsibility:** AI.
  - **Verification:** Prompt templates are documented and verified.

- [x] **Task 8.4: Create Matching Background Graphics**
  - **Description:** Generate and optimize the final background graphics (Street, Alley, Tavern Inside) matching the 16:9 aspect ratio and visual style.
  - **Responsibility:** AI.
  - **Verification:** PNG files exist under `assets/backgrounds/` and load correctly in the game.

- [x] **Task 8.5: Find/Create Directional Player Character Sprites**
  - **Description:** Find or create a matching player character sprite sheet that supports movement/animation in multiple directions (e.g., left, right, idle).
  - **Responsibility:** AI.
  - **Verification:** Sprite assets and manifests exist and anims run successfully in the engine.

- [x] **Task 8.6: Design/Find Inventory Icons**
  - **Description:** Find or create matching high-quality icons for inventory items (like the key, lantern) consistent with the chosen art style.
  - **Responsibility:** AI.
  - **Verification:** Item icon PNG files are stored and rendered correctly in the Inventory UI bar.

---

## 9. NPC Interaction & Behavior

- [ ] **Task 9.1: LPC Sprite Integration for NPC**
  - **Description:** Replace the static/hotspot-only "Old Man" (alter Mann) representation with a dynamic NPC character using a standard LPC sprite sheet.
  - **Responsibility:** AI & User.
  - **Verification:** NPC character renders in the scene using LPC sprite animation.

- [ ] **Task 9.2: NPC Talk Animation & Face-to-Face Positioning**
  - **Description:** During interactions, position the player character and the NPC so they face each other directly. Execute a talk/interact animation sequence for both characters.
  - **Responsibility:** AI.
  - **Verification:** When interacting, characters turn to face each other and play their talking animations.

- [ ] **Task 9.3: NPC Path Patrol & Proximity Stop**
  - **Description:** Make the NPC walk along a predefined path (patrol behavior). When the player approaches within a certain radius, the NPC stops walking and turns to the player, ready for interaction.
  - **Responsibility:** AI.
  - **Verification:** NPC patrols automatically, pauses and stands still when player is close.

---

## 10. Developer Tooling & Fine-Tuning

- [ ] **Task 10.1: Implement Scene Box & Geometry Editor Tool**
  - **Description:** Implement a helper utility (e.g., `scripts/scene_editor.py`) to load any scene JSON definition, visually display and fine-tune walkbox points and hotspot polygon vertices, and save the updated coordinates back to `data/scenes/*.json`.
  - **Responsibility:** AI.
  - **Verification:** Can load any scene, adjust polygon points interactively or via CLI, and save valid JSON files conforming to `scene.schema.json`.

- [ ] **Task 10.2: Implement Sprite & Animation Tester Tool**
  - **Description:** Implement a standalone preview utility (e.g., `scripts/sprite_tester.py`) to load character sprite sheets and manifests, preview animation cycles (idle, walking), test animation timing/frame speeds, and verify character movement controls.
  - **Responsibility:** AI.
  - **Verification:** Can load sprite sheets conforming to `sprite.schema.json`, switch animation states interactively, and test movement response.

- [ ] **Task 10.3: Advanced Scene Movement & Depth Scaling**
  - **Description:** Implement advanced character movement patterns and room depth scaling:
    - Stairs climbing movement vectors (left, right, and upwards/in-depth).
    - Ladder climbing or rope swinging/sliding mechanics.
    - Multi-level navigation support across 3 to 4 independent walkable layers/walkboxes.
    - Dynamic depth-based player scaling (character shrinks stufenlos when walking far into the background/horizon).
  - **Responsibility:** AI.
  - **Verification:** Walkboxes support vertical/depth movement modifiers, and player scales down continuously as Y increases towards the horizon.

