---
id: GDL-GAME
title: Game Guidelines
type: guideline
status: active
description: Automatically generated compliance guidelines for category game.
tags: [guidelines, compliance, game]
---

## ARC-GAM-001 Game Architecture & Draw Purity
**Description:** Verify no state mutations in on_draw and proper section/view inheritance.

**Rationale:** State mutations inside render loops cause rendering artifacts and non-deterministic behavior.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-GAM-001-C-01 | Zero state mutations in on_draw() routines. | Static | GameArchitectureRule |

### Examples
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

## CDE-INK-001 Narrative Integration & Story Encapsulation
**Description:** Verify Ink story state encapsulation and declarative hotspot action resolution.

**Rationale:** Encapsulating story state guarantees narrative determinism and clean savegame persistence.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-INK-001-C-01 | Ink runner encapsulates story state without external mutation. | Static | NarrativeIntegrationRule |

### Examples
❌ **Incorrect:**
```python
story._state = custom_state
```
✅ **Correct:**
```python
Interact strictly through InkRunner protocols.
```

---

## DOC-AST-001 Asset Catalog & Path Hygiene
**Description:** Verify runtime resources reside inside assets directories.

**Rationale:** Keeps all visual, audio, and dialogue assets structured under standard directories.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-AST-001-C-01 | Runtime resources reside inside assets directories. | Static | AssetCatalogRule |

### Examples
❌ **Incorrect:**
```python
src/pacframework/sprites/player.png
```
✅ **Correct:**
```python
assets/sprites/player.png
```
