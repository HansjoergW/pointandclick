# Arcade 3.x Drawing and Shapes Reference

Official documentation: [Arcade 3.3.3 Drawing Primitives](https://api.arcade.academy/en/3.3.3/programming_guide/drawing_primitives.html)

---

## 1. Core Geometry Types (`arcade.types`)

In Arcade 3.x, drawing functions no longer take loose `(center_x, center_y, width, height)` coordinates. Instead, they accept dedicated `Rect` objects.

### Creating Rectangles
```python
import arcade
from arcade.types import Rect, LRBT, XYWH

# Method 1: Using LRBT (Left, Right, Bottom, Top)
rect = LRBT(left=100.0, right=200.0, bottom=50.0, top=150.0)

# Method 2: Using XYWH (Center X, Center Y, Width, Height)
rect = XYWH(x=150.0, y=100.0, width=100.0, height=100.0)

# Method 3: Direct Rect constructor
rect = Rect(left=100.0, right=200.0, bottom=50.0, top=150.0, width=100.0, height=100.0)
```

Useful `Rect` properties:
- `rect.left`, `rect.right`, `rect.bottom`, `rect.top`
- `rect.x`, `rect.y` (Center coordinates)
- `rect.width`, `rect.height`
- `rect.point_in_rect((px, py))` -> bool

---

## 2. Drawing Rectangles

### `arcade.draw_rect_filled`
```python
# Signature: draw_rect_filled(rect: Rect, color: Color | tuple, tilt_angle: float = 0)
arcade.draw_rect_filled(
    rect=LRBT(left=50.0, right=150.0, bottom=50.0, top=120.0),
    color=arcade.color.AMBER,
    tilt_angle=0.0,
)
```

### `arcade.draw_rect_outline`
```python
# Signature: draw_rect_outline(rect: Rect, color: Color | tuple, border_width: float = 1, tilt_angle: float = 0)
arcade.draw_rect_outline(
    rect=LRBT(left=50.0, right=150.0, bottom=50.0, top=120.0),
    color=arcade.color.WHITE,
    border_width=2.0,
)
```

---

## 3. Drawing Circles & Points

### `arcade.draw_circle_filled`
```python
# Signature: draw_circle_filled(center_x: float, center_y: float, radius: float, color: Color | tuple, num_segments: int = -1)
arcade.draw_circle_filled(
    center_x=200.0,
    center_y=300.0,
    radius=16.0,
    color=arcade.color.BLUE,
)
```

### `arcade.draw_circle_outline`
```python
# Signature: draw_circle_outline(center_x: float, center_y: float, radius: float, color: Color | tuple, border_width: float = 1, num_segments: int = -1)
arcade.draw_circle_outline(
    center_x=200.0,
    center_y=300.0,
    radius=16.0,
    color=arcade.color.YELLOW,
    border_width=2.0,
)
```

---

## 4. Drawing Lines & Polygons

### `arcade.draw_line`
```python
# Signature: draw_line(start_x: float, start_y: float, end_x: float, end_y: float, color: Color | tuple, line_width: float = 1)
arcade.draw_line(
    start_x=10.0,
    start_y=10.0,
    end_x=100.0,
    end_y=100.0,
    color=arcade.color.RED,
    line_width=3.0,
)
```

### `arcade.draw_polygon_filled` & `draw_polygon_outline`
```python
points = [(100.0, 100.0), (150.0, 150.0), (200.0, 100.0)]
arcade.draw_polygon_filled(point_list=points, color=arcade.color.GREEN)
arcade.draw_polygon_outline(point_list=points, color=arcade.color.BLACK, line_width=2.0)
```

---

## 5. Text Rendering (`arcade.Text`)

Arcade 3.x highly optimizes text rendering through persistent `arcade.Text` instances rather than recreating text textures every frame.

### Recommended (Cached / Persistent Object)
```python
class MyView(arcade.View):
    def __init__(self):
        super().__init__()
        self.label = arcade.Text(
            text="Score: 0",
            x=20.0,
            y=20.0,
            color=arcade.color.WHITE,
            font_size=14,
            anchor_x="left",
            anchor_y="baseline",
        )

    def on_draw(self):
        self.clear()
        self.label.draw()
```

### Quick / Immediate Mode Text (`arcade.draw_text`)
```python
# Signature: draw_text(text: str, start_x: float, start_y: float, color: Color | tuple, font_size: float = 12, width: int = 0, align: str = "left", font_name: str | tuple = ("calibri", "arial"), ...)
arcade.draw_text(
    text="Hello World",
    start_x=100.0,
    start_y=200.0,
    color=arcade.color.WHITE,
    font_size=16,
)
```
