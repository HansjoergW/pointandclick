---
id: GDL-GAME
title: Game Guidelines
type: guideline
status: active
description: Automatically generated compliance guidelines for category game.
tags: [guidelines, compliance, game]
---

## Project-Specific Rules

### P-ARC-GAM-001 Game Architecture & Draw Purity
**Description:** Verify no state mutations in on_draw and proper section/view inheritance.

**Rationale:** State mutations inside render loops cause rendering artifacts and non-deterministic behavior.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-ARC-GAM-001-C-01 | Zero state mutations in on_draw() routines. | Static | GameArchitectureRule |

#### Examples
❌ **Incorrect:**
```python
def on_draw(self):
    self.counter += 1
```
✅ **Correct:**
```python
Update state exclusively in on_update() handlers.
```

---

### P-ARC-GAM-002 Walk-To Point Scene Transitions
**Description:** Game scene transitions must route through ChangeSceneCommand/SceneManager rather than raw show_view().

**Rationale:** Walk-to-point navigation and fade/event hooks are orchestrated by SceneManager and ChangeSceneCommand.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-ARC-GAM-002-C-01 | demo_game/ non-entrypoint modules do not bypass SceneManager with raw show_view() calls. | Static | WalkToPointTransitionRule |

#### Examples
❌ **Incorrect:**
```python
window.show_view(next_scene_view)
```
✅ **Correct:**
```python
dispatcher.dispatch(ChangeSceneCommand(target_scene='room_alley'))
```

---

### P-ARC-GAM-003 View and Section Modular Architecture
**Description:** Presentation views must delegate GUI widgets to dedicated UI sections/builders.

**Rationale:** Separating views from arcade.gui widget construction keeps gameplay views clean and testable.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-ARC-GAM-003-C-01 | Views under src/pacframework/presentation/views/ do not import arcade.gui.UIManager directly. | Static | ViewSectionModularityRule |

#### Examples
❌ **Incorrect:**
```python
from arcade.gui import UIManager  # inside presentation/views/
```
✅ **Correct:**
```python
Inject DefaultDialogUI / DefaultInventoryUI via GameUIBuilder.
```

---

### P-ARC-GAM-004 Component Registry Pattern for Extensibility
**Description:** Framework registries under src/pacframework/core/registries/ must remain game-agnostic.

**Rationale:** ComponentRegistry must allow games to register extensions dynamically without modifying framework core.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-ARC-GAM-004-C-01 | src/pacframework/core/registries/ contains zero imports from demo_game or presentation. | Static | ComponentRegistryPatternRule |

#### Examples
❌ **Incorrect:**
```python
from demo_game import custom_component  # inside core/registries/
```
✅ **Correct:**
```python
Register custom components at game startup via ComponentRegistry.register(...).
```

---

### P-CDE-INK-001 Narrative Integration & Story Encapsulation
**Description:** Verify Ink story state encapsulation and declarative hotspot action resolution.

**Rationale:** Encapsulating story state guarantees narrative determinism and clean savegame persistence.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-CDE-INK-001-C-01 | Ink runner encapsulates story state without external mutation. | Static | NarrativeIntegrationRule |

#### Examples
❌ **Incorrect:**
```python
story._state = custom_state
```
✅ **Correct:**
```python
Interact strictly through InkRunner protocols.
```

---

### P-CDE-INK-002 Hotspot Action Routing
**Description:** Game application code in demo_game/ must not import bink directly; route through pacframework.

**Rationale:** Routing narrative evaluation through InkRunner/NarrativeCoordinator preserves EventBus state sync.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-CDE-INK-002-C-01 | demo_game/src/ does not import bink directly outside pacframework narrative runner. | Static | HotspotActionRoutingRule |

#### Examples
❌ **Incorrect:**
```python
import bink  # inside demo_game/src/
```
✅ **Correct:**
```python
Use InkRunner and NarrativeCoordinator from pacframework.
```

---

### P-CDE-INK-003 Ink Knot Validation
**Description:** Compiled Ink story files under demo_game/assets/story/ must be valid non-empty JSON.

**Rationale:** Corrupt or empty compiled Ink story JSON files cause runtime failures on first hotspot interaction.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-CDE-INK-003-C-01 | Compiled .json story files under demo_game/assets/story/ parse as valid JSON objects. | Static | InkKnotValidationRule |

#### Examples
❌ **Incorrect:**
```python
demo_game/assets/story/main_story.json contains invalid JSON
```
✅ **Correct:**
```python
Compile .ink sources with inklecate into valid JSON story files.
```

---

### P-DOC-AST-001 Asset Catalog & Path Hygiene
**Description:** Verify runtime resources reside inside assets directories.

**Rationale:** Keeps all visual, audio, and dialogue assets structured under standard directories.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-DOC-AST-001-C-01 | Runtime resources reside inside assets directories. | Static | AssetCatalogRule |

#### Examples
❌ **Incorrect:**
```python
src/pacframework/sprites/player.png
```
✅ **Correct:**
```python
assets/sprites/player.png
```

---

### P-DOC-AST-002 Resource Directory Organization
**Description:** Runtime assets under demo_game/assets/ must reside in canonical asset subdirectories without Python code.

**Rationale:** Predictable asset folder structure enables convention-over-configuration loading.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-DOC-AST-002-C-01 | demo_game/assets/ contains only recognized resource directories and zero .py source files. | Static | ResourceDirectoryOrganizationRule |

#### Examples
❌ **Incorrect:**
```python
demo_game/assets/helper.py or demo_game/assets/misc_dump/
```
✅ **Correct:**
```python
demo_game/assets/backgrounds/, demo_game/assets/data/scenes/, demo_game/assets/sprites/
```

---

### P-DOC-AST-004 Defensive Companion Manifest Resolution in Asset Loaders
**Description:** Data and sprite manifest loaders must guard against binary image extensions and probe companion .yaml/.yml/.json manifests instead of crashing with UnicodeDecodeError.

**Rationale:** Prevents UnicodeDecodeError crashes when legacy scenes or authoring paths reference raw .png files where YAML/JSON manifests are expected.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-DOC-AST-004-C-01 | load_data_file guards against BINARY_IMAGE_EXTENSIONS and raises InvalidAssetManifestError. | Static | CompanionManifestResolutionRule |
| P-DOC-AST-004-C-02 | ManifestSpriteSheet.__init__ probes companion manifest extensions when given a binary image path. | Static | CompanionManifestResolutionRule |

#### Examples
❌ **Incorrect:**
```python
with Path(path).open(encoding='utf-8') as f: return yaml.safe_load(f)  # crashes on .png
```
✅ **Correct:**
```python
if suffix in BINARY_IMAGE_EXTENSIONS: raise InvalidAssetManifestError(file_path=str(target))
```
