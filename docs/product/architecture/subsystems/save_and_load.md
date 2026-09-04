---
id: ARC-SAVE-AND-LOAD
title: Save And Load Game Persistence
type: architecture
status: approved
description: Architecture specification for Save and Load Game Persistence Subsystem.
tags: [architecture, subsystem, savegame, persistence, serialization]
---

# Subsystem: Save & Load Game Persistence

## 1. Überblick & Motivation

Das **Save & Load Subsystem** ermöglicht die vollständige Speicherung und Wiederherstellung des Spielzustands in `pacframework`:
- **Headless Core:** Die Serialisierung, Validierung, Slot-Verwaltung und Dateisystem-Interaktion liegt in `src/pacframework/core/savegame/` und ist 100 % unabhängig von Arcade-Views oder Benutzeroberflächen.
- **Single Source of Truth:** Story-Flags, Rätselfortschritte und dynamische Sichtbarkeitszustände der Szene werden über den **Ink Story Runtime State** abgebildet.
- **Flexible Schnittstelle:** Unterstützt freie Dateipfade (`save_to_file` / `load_from_file`), konfigurierbare Slots (`save_slot` / `load_slot`) sowie Quicksave und Autosave.
- **Robustheit:** Atomares Schreiben via temporäre Zwischendateien schützt vor korrupten Spielständen bei Programmabstürzen.

```mermaid
graph TD
    subgraph PresentationLayer["1. Presentation Layer (views / ui / dialogs)"]
        SaveDialog["Save/Load Dialog / Menu UI"]
        GameplayView["PACGameplayView (Capture State / Apply State)"]
        ScreenCapture["Screenshot Capturer (320x180 px PNG)"]
    end

    subgraph CoreSaveGame["2. Save & Load Subsystem (core/savegame/)"]
        SaveManager["SaveGameManager (save_slot, load_slot, list_slots)"]
        SaveDataModel["SaveGameData (Pydantic Model)"]
        SaveMetaModel["SaveMetadata (Pydantic Model)"]
    end

    subgraph DomainState["3. Game State & Runtime Engines"]
        InkRunner["InkRunner (export_state / import_state)"]
        Inventory["InventoryManager (get_items / load_items)"]
        SceneManager["SceneManager (current_scene_id, entities)"]
        PlayerEntity["Player Character (position, facing_direction)"]
    end

    GameplayView --> SaveManager
    SaveDialog --> SaveManager
    ScreenCapture --> SaveManager

    SaveManager --> SaveDataModel
    SaveDataModel --> SaveMetaModel

    GameplayView --> InkRunner
    GameplayView --> Inventory
    GameplayView --> SceneManager
    GameplayView --> PlayerEntity
```

---

## 2. Modul- und Klassenstruktur

Das Subsystem gliedert sich in folgende Module:

```
src/pacframework/core/savegame/
├── __init__.py          # Öffentliche Exporte (SaveGameManager, SaveGameData, SaveMetadata)
├── models.py            # Pydantic-Modelle (SaveGameData, SaveMetadata)
└── save_manager.py      # Headless SaveGameManager mit Slot- & Datei-Operationen
```

### 2.1 Datenmodelle (`models.py`)

```python
class SaveMetadata(BaseModel):
    """Header and display metadata for savegames."""
    slot_id: str
    timestamp: datetime
    playtime_seconds: float
    scene_title: str
    scene_id: str
    thumbnail_file: str | None = None

class SaveGameData(BaseModel):
    """Complete serialized game state."""
    metadata: SaveMetadata
    scene_id: str
    player_position: tuple[float, float]
    player_facing: str | float
    inventory: list[str]
    ink_state: dict[str, Any] | str
    custom_data: dict[str, Any] = Field(default_factory=dict)
```

### 2.2 Manager Schnittstelle (`SaveGameManager`)

```python
class SaveGameManager:
    """Manages game state persistence, slots, and atomic disk operations."""

    def __init__(self, *, save_dir: Path | str = "saves", max_slots: int = 10) -> None:
        ...

    def save_to_file(self, *, path: Path | str, game_state: SaveGameData, thumbnail_data: bytes | None = None) -> Path:
        """Atomic write of savegame data and optional companion thumbnail."""
        ...

    def load_from_file(self, *, path: Path | str) -> SaveGameData:
        """Load and validate savegame data from a JSON or YAML file."""
        ...

    def save_slot(self, *, slot_id: str, game_state: SaveGameData, thumbnail_data: bytes | None = None) -> Path:
        """Save state to a specific slot ID (e.g. 'slot_01', 'quicksave', 'autosave')."""
        ...

    def load_slot(self, *, slot_id: str) -> SaveGameData:
        """Load state from a specific slot ID."""
        ...

    def list_slots(self) -> list[SaveMetadata]:
        """Discover and return metadata for all existing save slots, sorted by timestamp."""
        ...

    def slot_exists(self, *, slot_id: str) -> bool:
        """Check if a slot already contains save data."""
        ...

    def delete_slot(self, *, slot_id: str) -> bool:
        """Delete savegame and its thumbnail."""
        ...
```

---

## 3. Zustandsfluss: Speichern & Laden

```mermaid
sequenceDiagram
    autonumber
    participant UI as Save/Load Menu / Shortcut
    participant View as PACGameplayView
    participant SM as SaveGameManager
    participant Ink as InkRunner
    participant Disk as File System

    %% SAVE FLOW
    rect rgb(240, 248, 255)
    Note over UI,Disk: Speichervorgang (Save Flow)
    UI->>View: trigger_save(slot_id="slot_01")
    View->>Ink: export_state()
    Ink-->>View: ink_state_dict
    View->>View: capture_framebuffer_thumbnail() -> bytes
    View->>SM: save_slot(slot_id="slot_01", game_state=..., thumbnail_data=bytes)
    SM->>Disk: write to "slot_01.tmp.yaml" (atomic write)
    SM->>Disk: atomic rename "slot_01.tmp.yaml" -> "slot_01.yaml"
    SM->>Disk: write "slot_01.png"
    SM-->>View: saved Path
    end

    %% LOAD FLOW
    rect rgb(255, 250, 240)
    Note over UI,Disk: Ladevorgang (Load Flow)
    UI->>SM: load_slot(slot_id="slot_01")
    SM->>Disk: read "slot_01.yaml"
    Disk-->>SM: raw data
    SM-->>View: SaveGameData instance
    View->>Ink: import_state(game_state.ink_state)
    View->>View: change_scene(game_state.scene_id, player_pos=game_state.player_position)
    View->>View: inventory_manager.set_items(game_state.inventory)
    end
```

---

## 4. Richtlinien & Tests

1. **Headless Tests:** Das gesamte Subsystem wird in `tests/functional/core/savegame/` mit synthetischen Spielständen ohne laufendes Display getestet.
2. **Atomic Writes:** Tests simulieren Schreibvorgänge und prüfen, dass niemals unfertige Save-Dateien im Zielverzeichnis verbleiben.
3. **Dual Format:** Der Manager unterstützt standardmäßig sowohl YAML (`.yaml`) als auch JSON (`.json`).
