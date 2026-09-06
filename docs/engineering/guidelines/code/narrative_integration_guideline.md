---
id: GDL-NARRATIVE-INTEGRATION
title: Guidelines for Narrative Integration
type: guideline
status: approved
description: Guidelines for Narrative Integration
tags: [guidelines, engineering, narrative, integration]
enforcement: [tool, test, agent]
prefix: CDE-INK
---

# Narrative Integration Guidelines

## CDE-INK-001 Ink State Authority
**Description:** All story progression and inventory state flags must be stored and queried from the Ink script variablesState rather than local Python variables. This enforces a single source of truth for narrative flow.

### Examples
#### Good
> [!TIP]
> Reading the boolean flag directly from the story runner.
```python
is_unlocked = story_runner.get_variable("door_unlocked")
```

#### Bad
> [!WARNING]
> Storing the narrative flag as a duplicate class attribute in Python.
```python
self.door_unlocked = True # ERROR: duplicate game state outside Ink
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-INK-001-C-01 | Verify game state flags are checked via the Ink variablesState interface. | Test | tests/compliance/code/test_narrative_rules.py::test_ink_runner_state_authority |

---

## CDE-INK-002 Hotspot Action Routing
**Description:** Clicks on hotspots must route actions either to direct text display messages (`msg:...`) or to Ink knots (`ink_knot:...`) defined in the scene. This prevents hardcoded gameplay sequences in code.

### Examples
#### Good
> [!TIP]
> Routing actions dynamically from the scene hotspot's definition.
```python
action = hotspot["actions"]["look_at"] # msg:Der Tür ist zu.
```

#### Bad
> [!WARNING]
> Hardcoding responses or script actions directly in Python handlers.
```python
if clicked_hotspot == "door":
    show_dialog("The door is locked.") # ERROR: hardcoded action
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-INK-002-C-01 | Ensure all hotspot click responses are dynamically parsed from the JSON scene action definitions. | Test | tests/compliance/code/test_narrative_rules.py::test_declarative_action_routing |

---

## CDE-INK-003 Ink Knot Validation
**Description:** All Ink knots referenced in scene JSON files must exist in the compiled story to prevent runtime narrative crashes. They must be validated automatically.

### Examples
#### Good
> [!TIP]
> Scene references `ink_knot:open_door` and `open_door` is defined in Ink story.
```ink
== open_door ==
Die Tür knarrt offen.
```

#### Bad
> [!WARNING]
> A knot name mismatch or typo in the scene configuration that cannot be resolved in runtime.
```json
"use_item_key_gold": "ink_knot:open_door_misspelled"
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-INK-003-C-01 | Ensure all scene JSON action values starting with `ink_knot:` refer to valid knots in the Ink story. | Test | demo_game/tests/compliance/test_ink_knots.py |

