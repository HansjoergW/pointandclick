# TASK-065: Move and Refactor GameplayView into Framework as Configurable PACGameplayView

## metadata
- **Status:** PLANNED
- **Task Type:** REFACTORING
- **References:**
  - Requirement:
  - Bug Report:
  - ADR (Architecture Decision Record):
  - Active Guidelines: [layers_module_guideline.md](../../guidelines/architecture/layers_module_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `cc4043e3-ad2c-411f-9a2e-3dbf04d2505d`
  - **Design & Thought Log:** [TASK-065-thoughts.md](../../../scratch/TASK-065-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-065-logs.zip](./TASK-065-logs.zip) (Created during archiving)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Move the core adventure gameplay view logic from `src/game/views/gameplay_view.py` into the engine framework under `src/pacframework/views/pac_gameplay_view.py` (or `pacframework.views.gameplay`). Introduce a strongly-typed `PACGameConfig` model/dataclass (deserializable from JSON/dictionary or code) that declaratively configures paths (assets, scenes, items, spritesheet), viewport dimensions, starting scenes, and UI components. Keep `src/game/main.py` purely as a lightweight game entry point and bootstrap orchestrator.

### 2. Functional & Technical Acceptance Criteria
- [ ] Define `PACGameConfig` (Pydantic model / Dataclass) in `src/pacframework/core/config.py` (or `pacframework.core.json.models`):
  - Root directory / base assets path (`assets_dir`, `scenes_dir`, `items_file`, `player_spritesheet`).
  - Viewport resolution (`screen_width`, `screen_height`).
  - Starting scene name (`starting_scene`).
  - Optional custom controller, UI, and narrative settings.
  - Helper method or factory: `PACGameConfig.from_json(...)` / `PACGameConfig.from_dict(...)` / default resolver from project root.
- [ ] Move `GameplayView` to `src/pacframework/views/pac_gameplay_view.py` as `PACGameplayView`.
- [ ] Refactor `PACGameplayView` to consume `PACGameConfig`:
  - Eliminate hardcoded `PROJECT_ROOT` relative paths inside framework code.
  - Accept injected subsystems (`SceneManager`, `Inventory`, `InkRunner`, `UIContainer`, `player`) with automatic configuration-based bootstrapping when not explicitly provided.
- [ ] Refactor `src/game/main.py` and `GameWindow`:
  - Bootstrap the game by instantiating or loading `PACGameConfig` and launching `PACGameplayView`.
  - Remove game logic code from `src/game/views/` (or reduce `src/game/views/` to custom game-specific extensions if any).
- [ ] Update all unit, functional, integration, and architecture tests to target `PACGameplayView`.
- [ ] Synchronize architecture documentation (`module_dependencies.md`, `tech_stack.md`).
- [ ] `run_qa.py` passes all quality gates.

### 3. Architecture & Design Specification (The "Design-Freeze")

```mermaid
graph TD
    subgraph Game_Layer ["Game Application (src/game/)"]
        GameMain["main.py (GameWindow)"]
        Config["PACGameConfig (JSON / Code)"]
    end

    subgraph Framework_Views ["PAC Framework Views (src/pacframework/views/)"]
        PACView["PACGameplayView (arcade.View)"]
    end

    subgraph Framework_Core ["PAC Framework Core Subsystems"]
        SceneManager["SceneManager"]
        SceneSection["SceneSection"]
        Inventory["Inventory"]
        InkRunner["InkRunner"]
        UIContainer["UIContainer (Inventory/Dialog/Menu)"]
        CutsceneRunner["CutsceneRunner"]
    end

    GameMain --> Config
    GameMain --> PACView
    PACView --> Config
    PACView --> SceneManager
    PACView --> SceneSection
    PACView --> Inventory
    PACView --> InkRunner
    PACView --> UIContainer
    PACView --> CutsceneRunner
```

#### Config Model (`src/pacframework/core/config.py`):
```python
@dataclass
class PACGameConfig:
    assets_dir: Path
    scenes_dir: Path
    items_file: Path
    player_spritesheet: Path
    screen_width: int = 640
    screen_height: int = 360
    starting_scene: str = "room_street"
```

#### View Signature (`src/pacframework/views/pac_gameplay_view.py`):
```python
class PACGameplayView(arcade.View):
    def __init__(
        self,
        config: PACGameConfig,
        scene_manager: SceneManager | None = None,
        inventory: Inventory | None = None,
        player: PlayerCharacterEntity | None = None,
        ink_runner: InkRunner | None = None,
        ui: UIContainer | None = None,
    ) -> None:
        ...
```

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines (ARC-LAY-004, ARC-LAY-005, ARC-GAM-004).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Configuration (`src/pacframework/core/config.py`)**
  - [NEW] `src/pacframework/core/config.py` (PACGameConfig model and factories)
- [ ] **Component: Framework Views (`src/pacframework/views/`)**
  - [NEW] `src/pacframework/views/__init__.py`
  - [NEW] `src/pacframework/views/pac_gameplay_view.py` (PACGameplayView)
  - [DELETE] `src/game/views/gameplay_view.py`
- [ ] **Component: Game Bootstrap (`src/game/main.py`)**
  - [MODIFY] `src/game/main.py`
- [ ] **Component: Framework Root Export (`src/pacframework/__init__.py`)**
  - [MODIFY] `src/pacframework/__init__.py`

#### Test Code Changes
- [ ] **Unit & Integration Tests**
  - [NEW] `tests/functional/unit/pacframework/core/test_config.py`
  - [NEW] `tests/functional/unit/pacframework/views/test_pac_gameplay_view.py`
  - [MODIFY] `tests/functional/integration/game/views/test_gameplay_loop.py`
  - [MODIFY] `tests/functional/unit/game/test_main.py`
  - [DELETE/REPLACE] `tests/functional/unit/game/views/test_gameplay_view.py`

### 3. Execution Log / Notes
[Developer/Agent notes on any unexpected behavior, technical hurdles, or insights gained during coding]

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Ruff Format & Lint:** `poetry run python -m ruff check src/ tests/`
- [ ] **Pyright:** `poetry run python -m pyright src/`
- [ ] **Pytest Execution:** `poetry run python -m pytest tests/ -v`
- [ ] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Framework codebase contains zero hardcoded project-relative game asset path couplings.
- [ ] Code coverage meets threshold requirements (>= 90% total, >= 80% per module).

### 3. Test & Verification Output
```bash
# Terminal output will be pasted here upon task execution
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-065-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
