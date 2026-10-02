# Arcade 2.x vs. Arcade 3.x Migration Matrix & Anti-Patterns

Because LLM training data is dominated by Arcade 2.x, agents frequently hallucinate deprecated functions, obsolete signatures, and removed global state helpers.

Use this table as an immediate anti-hallucination check before generating Arcade code:

---

## 1. Migration & Anti-Pattern Table

| Subsystem | ❌ Arcade 2.x (Hallucinated / Deprecated) | ✅ Arcade 3.x (Canonical / Current) | Why It Changed |
| :--- | :--- | :--- | :--- |
| **Filled Rectangle** | `arcade.draw_rectangle_filled(center_x, center_y, width, height, color)` | `arcade.draw_rect_filled(rect=LRBT(left, right, bottom, top), color=color)` or `XYWH(x, y, w, h)` | All rectangle functions now take uniform `arcade.types.Rect` geometry structs. |
| **Outline Rectangle**| `arcade.draw_rectangle_outline(center_x, center_y, width, height, color, border_width)` | `arcade.draw_rect_outline(rect=LRBT(...), color=color, border_width=w)` | Unified with `draw_rect_filled` using `Rect`. |
| **Viewport Control** | `arcade.set_viewport(left, right, bottom, top)` | `camera = arcade.camera.Camera2D()`<br>`camera.use()` | Viewports are no longer global state; Camera2D encapsulates world vs. screen projections cleanly. |
| **Screen to World**  | `arcade.get_viewport()` arithmetic or custom scaling math | `world_pos = camera.unproject((screen_x, screen_y))` | Precise coordinate transformation is directly built into Camera2D. |
| **World to Screen**  | Manual offset math | `screen_pos = camera.project((world_x, world_y))` | Direct inverse transformation in Camera2D. |
| **GUI Buttons**      | `arcade.gui.UIFlatButton('Click Me')` with old event manager | `UIFlatButton(text='Click Me', width=120, height=40)` using `UIManager` + `UIAnchorLayout` | Retained mode layout system replaces loose positioning. |
| **Text Rendering**   | `arcade.draw_text(...)` invoked repeatedly in `on_draw` | Persistent `arcade.Text(...)` instance drawn via `text_obj.draw()` | Greatly boosts performance by avoiding per-frame texture rasterization. |
| **Window Resizing**  | Manual recalculation of viewport bounds | `camera_gui.match_window()` in `on_resize(width, height)` | Camera2D exposes built-in helpers to match window dimensions. |

---

## 2. Immediate Hallucination Checklist

If your generated code contains any of the following, **STOP and rewrite**:

1. 🚫 `arcade.set_viewport(...)`  
   👉 **Fix:** Use `arcade.camera.Camera2D()` and call `.use()`.
2. 🚫 `arcade.draw_rectangle_filled(...)` or `arcade.draw_rectangle_outline(...)`  
   👉 **Fix:** Use `arcade.draw_rect_filled(...)` and `arcade.draw_rect_outline(...)` passing an `arcade.types.LRBT(...)` or `arcade.types.XYWH(...)`.
3. 🚫 Calling `arcade.draw_rect_filled(100, 100, 50, 50, color)` without `Rect`  
   👉 **Fix:** First parameter must be a `Rect`, e.g. `LRBT(left=75, right=125, bottom=75, top=125)`.
4. 🚫 Assuming mouse events `(x, y)` match world coordinates when zoomed/panned  
   👉 **Fix:** Call `camera.unproject((x, y))` to get the true world position.
