# TASK-070: Smooth Scrolling Camera & Multi-Screen Scene Boundaries

## metadata
- **Status:** READY_TO_IMPLEMENT
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [docs/product/requirements/](file:///c:/ieu/projects/pointAndClick/docs/product/requirements/)
  - Bug Report: 
  - ADR (Architecture Decision Record): [docs/product/architecture/adr/](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/)
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a3ade4c1-1a4d-490c-be25-d031022307e2`
  - **Design & Thought Log:** [TASK-070-thoughts.md](../../../scratch/TASK-070-thoughts.md)
  - **Execution Logs Archive:** [TASK-070-logs.zip](./TASK-070-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Implement smooth camera tracking (lerping / damping) that follows the player or a focus target across wide / multi-screen scenes, clamped to scene boundaries so the camera never scrolls beyond the valid world area.

### 2. Functional & Technical Acceptance Criteria
- [ ] **World Boundaries in Scene Definition:**
  - `data/schemas/scene.schema.json` and `SceneModel` support optional `world_bounds` (`width`, `height`).
  - Fallback logic: If `world_bounds` is not specified, it automatically resolves to background texture dimensions or defaults to virtual design resolution (`virtual_width`, `virtual_height`).
- [ ] **CameraController & Smooth Tracking:**
  - Dedicated `CameraController` in `pacframework.presentation.camera_controller` with configurable `damping` / `lerp_speed` and optional horizontal/vertical `deadzone`.
  - Supports tracking a target entity (e.g. player) or focusing an arbitrary static coordinate `(x, y)` (for cutscenes / points of interest).
  - Provides `snap_to(x, y)` to immediately reposition without lerping (e.g. on scene entry).
  - Optional pixel-snapping / integer rounding of camera coordinates to prevent subpixel texture jitter.
- [ ] **Boundary Clamping:**
  - Camera center `(cam_x, cam_y)` is strictly clamped so the viewport `[cam_x - vw/2, cam_x + vw/2]` and `[cam_y - vh/2, cam_y + vh/2]` stays within `[0, 0, world_width, world_height]`.
  - If `world_width < virtual_width` or `world_height < virtual_height`, the camera remains centered on that axis.
- [ ] **Rendering Multi-Screen Backgrounds & Foregrounds:**
  - `SceneSection.draw_background` and `SceneSection.draw_foreground` render textures matching their actual world dimensions (`world_width`, `world_height`) instead of hardcoding `screen_width/height`.
- [ ] **Coordinate Transformations & Mouse Interaction:**
  - `PACGameplayView.screen_to_world` transforms physical screen mouse coordinates into virtual design coordinates and adds the camera world offset, ensuring hotspots and pathfinding destinations remain perfectly accurate during camera scrolling.
  - GUI interactions (dialogues, inventory, top menu) remain locked in GUI viewport coordinates (`screen_to_gui`).
- [ ] **Scene Transition Alignment & Demo Scene:**
  - `PACGameplayView.change_scene` updates camera world bounds and snaps the camera immediately onto the new player spawn location.
  - **Demo Scene `room_wide_street` (3840x720 / 3 Screens):**
    - Erstelle Demo-Hintergrundbild (3840x720) mit erkennbaren Orientierungspunkten über 3 Bildschirmbreiten.
    - Erstelle `assets/data/scenes/room_wide_street.json` mit `world_bounds: { width: 3840, height: 720 }`, durchgehender Walkbox über die gesamte Breite und Rück-Exit nach `room_street`.
    - Erweitere `room_street.json` um einen rechten Ausgang `exit_to_wide_street` (mit Walkbox-Anbindung), der zu `room_wide_street` führt.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:**
  - Update `data/schemas/scene.schema.json` with optional `world_bounds: { width: integer, height: integer }` in `scenery`.
  - Update `SceneryModel` in `src/pacframework/core/json/models.py` to parse `world_bounds: WorldBoundsModel | None = None`.
  - Extend `SceneManager` / `SceneModel` helper property `world_bounds` returning `(width, height)`.
- **Interface & API Changes:**
  - Create `src/pacframework/presentation/camera_controller.py`:
    - `CameraController(viewport_width: float, viewport_height: float, world_width: float, world_height: float, lerp_speed: float = 5.0, deadzone_width: float = 0.0, deadzone_height: float = 0.0, pixel_snap: bool = True)`
    - Methods: `set_bounds(world_width: float, world_height: float)`, `set_target(target: Any | tuple[float, float])`, `snap_to(x: float, y: float)`, `update(dt: float)`, `get_position() -> tuple[float, float]`, `get_view_offset() -> tuple[float, float]`.
- **View Integration:**
  - `PACGameplayView` instantiates `CameraController` and updates `self.world_camera.position` in `on_update(dt)`.
  - `PACGameplayView.screen_to_world` unprojects via `ViewportManager` and offsets by camera position relative to `virtual_width/2, virtual_height/2`.
  - `SceneSection` draws background/foreground layers with width/height sourced from `scene.world_bounds` or texture size.
- **Design Decisions & Patterns:**
  - Decouple camera logic into a dedicated presentation controller without direct OpenGL/Arcade window dependencies for headless testability.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Work Packages & Implementation Checklist

#### WP 1: Data Model & Schema (World Bounds)
*Ziel*: Statische Datenbasis für variable Szenenbreiten/-höhen schaffen.
- [ ] **1.1 Schema Update:** Erweitere [scene.schema.json](file:///c:/ieu/projects/pointAndClick/data/schemas/scene.schema.json) um optionales Objekt `world_bounds` (`width: integer, min 1`, `height: integer, min 1`) in `scenery`.
- [ ] **1.2 Python Models:** `WorldBoundsModel` in [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/json/models.py) definieren und in `SceneryModel` integrieren.
- [ ] **1.3 Helper Properties:** `SceneModel` / `SceneManager` um Helper zur Bestimmung der effektiven World Bounds erweitern (Fallback: Textur-Dimensionen bzw. Virtual Design Resolution).
- [ ] **1.4 Unit Tests:** Deserialisierungs- und Schema-Validierungstests für Szenen mit und ohne `world_bounds`.

#### WP 2: Core CameraController (Logic & Unit Tests)
*Ziel*: Reine, entkoppelte Kamera-Mathematik (Damping/Lerp, Deadzone, Bounds Clamping, Pixel-Snapping, Target-/Coord-Tracking) ohne Arcade-Window-Zwang.
- [ ] **2.1 CameraController Implementation:** Erstelle [camera_controller.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/camera_controller.py) mit:
  - Konfigurierbarem Damping/Lerp-Speed, Deadzone-Box und Pixel-Snapping.
  - Tracking von Ziel-Entities (`x, y`) oder statischen Zielpunkten.
  - `snap_to(x, y)` für sofortiges Positionieren ohne Damping.
  - Striktem Clamping an die definierten World Bounds.
- [ ] **2.2 Presentation Exports:** Exportiere `CameraController` in [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/__init__.py).
- [ ] **2.3 Dedicated Unit Tests:** Implementiere [test_camera_controller.py](file:///c:/ieu/projects/pointAndClick/tests/functional/presentation/test_camera_controller.py) mit vollständiger Testabdeckung (Lerp, Snap, Clamping, Deadzone, Sonderfälle wie world < viewport).

#### WP 3: Scene Rendering & Gameplay Integration
*Ziel*: Verknüpfung von `CameraController` mit Arcade `Camera2D`, `SceneSection` Textur-Rendering und Koordinatentransformationen.
- [ ] **3.1 Multi-Screen Scenery Rendering:** [scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/scene_section.py) anpassen, sodass `draw_background` und `draw_foreground` Texturen in ihrer tatsächlichen Weltgröße rendern.
- [ ] **3.2 CameraController Integration in View:** [pac_gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/views/pac_gameplay_view.py) aktualisieren:
  - `CameraController` instanziieren und in `on_update(dt)` aktualisieren.
  - `self.world_camera.position` synchronisieren.
  - `change_scene()` erweitert um `camera_controller.set_bounds(...)` und `camera_controller.snap_to(spawn_x, spawn_y)`.
- [ ] **3.3 Koordinatentransformation:** `screen_to_world` in `PACGameplayView` korrigieren (Viewport-Unprojecting + Kamera-Offset).
- [ ] **3.4 Integrations-Tests:** Anpassen und Erweitern von [test_pac_gameplay_view.py](file:///c:/ieu/projects/pointAndClick/tests/functional/views/test_pac_gameplay_view.py) und [test_scene_section.py](file:///c:/ieu/projects/pointAndClick/tests/functional/scene/test_scene_section.py).
- [ ] **3.5 Demo-Szene & Asset-Integration:**
  - Erstelle Demo-Background `assets/backgrounds/wide_street_bg.png` (3840x720).
  - Erstelle `assets/data/scenes/room_wide_street.json` (3840x720, Walkbox, Entrances & Exits).
  - Ergänze `room_street.json` um den Ausgang nach rechts (`exit_to_wide_street` -> `room_wide_street`).

#### WP 4: QA, Verification & Documentation
*Ziel*: Vollständige Qualitätssicherung und Synchronisation der Architektur-Dokumentation.
- [ ] **4.1 QA Suite:** Ausführen der vollständigen QA-Suite (`poetry run python run_qa.py`) zur Sicherstellung von Formatierung, Linting, Type-Safety und Coverage >= 90%.
- [ ] **4.2 Architekturdokumentation:** Aktualisierung von [viewport_and_cameras.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/viewport_and_cameras.md) (CameraController, World-Bounds-Clamping, Scrolling und Koordinatentransformationen).

### 3. Files Changed Summary

#### Source Code & Data
- [ ] [scene.schema.json](file:///c:/ieu/projects/pointAndClick/data/schemas/scene.schema.json)
- [ ] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/json/models.py)
- [ ] [camera_controller.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/camera_controller.py)
- [ ] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/__init__.py)
- [ ] [scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/scene_section.py)
- [ ] [pac_gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/views/pac_gameplay_view.py)
- [ ] [room_street.json](file:///c:/ieu/projects/pointAndClick/assets/data/scenes/room_street.json)
- [ ] [room_wide_street.json](file:///c:/ieu/projects/pointAndClick/assets/data/scenes/room_wide_street.json)
- [ ] `assets/backgrounds/wide_street_bg.png`

#### Test Code
- [ ] [test_camera_controller.py](file:///c:/ieu/projects/pointAndClick/tests/functional/presentation/test_camera_controller.py)
- [ ] [test_pac_gameplay_view.py](file:///c:/ieu/projects/pointAndClick/tests/functional/views/test_pac_gameplay_view.py)
- [ ] [test_scene_section.py](file:///c:/ieu/projects/pointAndClick/tests/functional/scene/test_scene_section.py)

#### Documentation
- [ ] [viewport_and_cameras.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/viewport_and_cameras.md)

### 4. Execution Log / Notes

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/ -v`
- [ ] **Static Code Analysis (Linting/Formatting/Types):** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets the framework's threshold requirements (>= 90% total, >= 80% per module).

### 3. Test & Verification Output
```bash
# Output of run_qa.py
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-070-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
