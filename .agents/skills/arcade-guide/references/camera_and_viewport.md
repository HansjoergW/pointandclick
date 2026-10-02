# Arcade 3.x Camera & Viewport Reference

Official documentation: [Arcade 3.3.3 Cameras](https://api.arcade.academy/en/3.3.3/programming_guide/cameras.html)

---

## 1. Overview & Paradigm Shift

In Arcade 2.x, viewport transformation was handled via global state functions like `arcade.set_viewport(left, right, bottom, top)`.

In Arcade 3.x, **Camera2D** is an explicit object that manages:
1. **World Space Projection:** What rectangular slice of the game world is visible.
2. **Screen Viewport:** Where on the window or render target the pixels are placed.
3. **Coordinate Transformation:** Converting between screen pixel coordinates and world space coordinates.

---

## 2. Setting Up `Camera2D`

### Initialization in a `View` or `Window`
```python
import arcade
from arcade.camera import Camera2D

class GameplayView(arcade.View):
    def __init__(self):
        super().__init__()
        # World camera (moves with player / scene)
        self.camera_world = Camera2D()
        
        # GUI camera (fixed 1:1 screen pixels for HUD)
        self.camera_gui = Camera2D()

    def on_resize(self, width: int, height: int):
        super().on_resize(width, height)
        # Keep GUI camera matching exact pixel dimensions
        self.camera_gui.match_window()
```

---

## 3. Drawing with Multiple Cameras

To switch coordinate systems during rendering, call `.use()` on the camera object:

```python
def on_draw(self):
    self.clear()

    # 1. Draw World Elements (affected by camera pan/zoom)
    self.camera_world.use()
    self.scene_sprites.draw()
    self.draw_walkbox_gizmos()

    # 2. Draw Fixed HUD / GUI (fixed to window corners)
    self.camera_gui.use()
    self.hud_text.draw()
    self.ui_manager.draw()
```

---

## 4. Coordinate Transformations: `project` vs. `unproject`

When handling mouse input (`on_mouse_press`, `on_mouse_motion`), mouse coordinates `(x, y)` are in **screen space**.
To determine which world coordinate was clicked, use `camera.unproject()`:

```python
def on_mouse_press(self, x: int, y: int, button: int, modifiers: int):
    # Convert window pixel coordinates to world coordinates
    world_pos = self.camera_world.unproject((x, y))
    world_x, world_y = world_pos[0], world_pos[1]
    
    print(f"Clicked in world at: ({world_x:.1f}, {world_y:.1f})")

def world_to_screen(self, world_x: float, world_y: float) -> tuple[float, float]:
    # Convert world coordinates back to window screen pixels
    screen_pos = self.camera_world.project((world_x, world_y))
    return screen_pos[0], screen_pos[1]
```

---

## 5. Camera Panning and Zooming

### Centering the Camera
```python
# Position the camera center at target coordinates
self.camera_world.position = (target_x, target_y)

# Or smoothly interpolate position:
self.camera_world.position = (
    current_x + (target_x - current_x) * 0.1,
    current_y + (target_y - current_y) * 0.1,
)
```

### Controlling Zoom
```python
# Zoom = 1.0 (normal 1:1)
# Zoom = 2.0 (2x closer, visible world size halved)
# Zoom = 0.5 (zoom out, 2x world size visible)
self.camera_world.zoom = 1.5
```
