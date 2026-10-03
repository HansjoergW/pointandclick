---
name: arcade-guide
description: >-
  Essential guide and runtime introspection helper for Python Arcade 3.x (currently pinned to v3.3.3).
  You MUST consult this skill whenever writing, modifying, or debugging code that uses Arcade,
  including rendering, drawing shapes/rectangles, viewports, Camera2D, GUI widgets, text, or input events.
  Arcade 3.x has breaking changes compared to Arcade 2.x which LLMs frequently hallucinate.
---

# Arcade 3.x Agent Guide & Dynamic API Inspector

This skill provides version-pinned documentation, anti-pattern checklists, and a dynamic CLI tool to ensure 100% correct usage of **Python Arcade 3.3.3** without API hallucinations.

---

## 1. Quick Introspection via CLI Helper

Whenever you are unsure of a function signature, parameter types, or whether arguments are keyword-only, run the dynamic runtime inspector directly from the environment:

```bash
# Query exact signature, parameter kinds, annotations, and defaults:
poetry run python .agents/skills/arcade-guide/scripts/inspect_arcade.py arcade.draw_rect_filled

# View complete official docstring:
poetry run python .agents/skills/arcade-guide/scripts/inspect_arcade.py arcade.camera.Camera2D --doc

# View exact runtime Python source code:
poetry run python .agents/skills/arcade-guide/scripts/inspect_arcade.py arcade.draw_rect_filled --source

# List public classes/functions within an Arcade module:
poetry run python .agents/skills/arcade-guide/scripts/inspect_arcade.py arcade.types --list
```

---

## 2. Official Documentation Links (Arcade 3.3.3)

Always refer to the version-pinned documentation for Arcade 3.3.3:
- **Version Documentation Root:** [Arcade 3.3.3 Docs](https://api.arcade.academy/en/3.3.3/)
- **Quick Index (All Symbols & Classes):** [Quick Index](https://api.arcade.academy/en/3.3.3/api_docs/quick_index.html)
- **API Reference Index:** [API Reference](https://api.arcade.academy/en/3.3.3/api_docs/index.html)
- **Programming Guide:** [Programming Guide](https://api.arcade.academy/en/3.3.3/programming_guide/index.html)
- **Drawing Primitives:** [Drawing Primitives](https://api.arcade.academy/en/3.3.3/programming_guide/drawing_primitives.html)
- **Camera & Viewports:** [Cameras Guide](https://api.arcade.academy/en/3.3.3/programming_guide/cameras.html)
- **GUI System:** [GUI Guide](https://api.arcade.academy/en/3.3.3/programming_guide/gui/index.html)

---

## 3. Modular Reference Guides (Progressive Disclosure)

Read the specific reference guide when implementing corresponding features:

1. **[Arcade 2.x vs. 3.x Anti-Patterns & Migration](./references/arcade2_vs_arcade3_migration.md)**:
   - Check this first if converting code or writing rendering routines. Covers common hallucinations (`set_viewport`, `draw_rectangle_filled`).
2. **[Drawing and Shapes](./references/drawing_and_shapes.md)**:
   - Details on `Rect`, `LRBT`, `XYWH`, `draw_rect_filled`, `draw_rect_outline`, `draw_circle_*`, `draw_line`, `arcade.Text`.
3. **[Camera & Viewports](./references/camera_and_viewport.md)**:
   - Details on `Camera2D`, `.use()`, `project()`, `unproject()`, dual world/GUI camera setups, and coordinate translation.
4. **[GUI & Widgets](./references/gui_and_widgets.md)**:
   - Details on `UIManager`, `UIWidget`, `UIBoxLayout`, `UIAnchorLayout`, `UIFlatButton`, event dispatching, programmatic event testing, and headless test fixtures.
