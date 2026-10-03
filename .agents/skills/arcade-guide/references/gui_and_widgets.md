# Arcade 3.x GUI & Widget System Reference

Official documentation: [Arcade 3.3.3 GUI Guide](https://api.arcade.academy/en/3.3.3/programming_guide/gui/index.html)

---

## 1. Overview & Architecture

Arcade 3.x features a modern, retained-mode GUI system built on:
- **`arcade.gui.UIManager`**: Manages event routing, widget hierarchies, and rendering.
- **`arcade.gui.UIWidget`**: Base class for all interactive and visual widgets.
- **Layouts (`UIBoxLayout`, `UIAnchorLayout`, `UIGridLayout`)**: Organize widgets hierarchically and manage sizing automatically.

---

## 2. Basic Setup Pattern

```python
import arcade
import arcade.gui

class MainMenuView(arcade.View):
    def __init__(self):
        super().__init__()
        # 1. Create UIManager
        self.ui_manager = arcade.gui.UIManager()
        
        # 2. Build Widget Tree
        self.setup_ui()

    def on_show_view(self):
        # 3. Enable UIManager when view is shown
        self.ui_manager.enable()

    def on_hide_view(self):
        # 4. Disable UIManager when view is hidden
        self.ui_manager.disable()

    def setup_ui(self):
        # Create anchor layout (fills screen or anchors elements)
        anchor_layout = arcade.gui.UIAnchorLayout()

        # Create vertical box layout for buttons
        box_layout = arcade.gui.UIBoxLayout(space_between=10)

        # Add Title Label
        title = arcade.gui.UILabel(
            text="Point & Click Adventure",
            font_size=24,
            text_color=arcade.color.WHITE,
        )
        box_layout.add(title)

        # Add FlatButton with click handler
        start_button = arcade.gui.UIFlatButton(text="Start Game", width=200)
        
        @start_button.event("on_click")
        def on_click_start(event):
            print("Start game clicked!")

        box_layout.add(start_button)

        # Anchor box layout to center of screen
        anchor_layout.add(
            anchor_x="center_x",
            anchor_y="center_y",
            child=box_layout,
        )

        self.ui_manager.add(anchor_layout)

    def on_draw(self):
        self.clear()
        # Draw UI
        self.ui_manager.draw()
```

---

## 3. Common Widgets

| Widget | Purpose | Typical Construction |
| :--- | :--- | :--- |
| `arcade.gui.UIFlatButton` | Standard flat button | `UIFlatButton(text="OK", width=120, height=40)` |
| `arcade.gui.UITextureButton` | Button with custom textures | `UITextureButton(texture=normal_tex, texture_hovered=hover_tex)` |
| `arcade.gui.UILabel` | Static or dynamic text label | `UILabel(text="Inventory", font_size=14)` |
| `arcade.gui.UIInputText` | Text input field | `UIInputText(text="", width=200, height=30)` |
| `arcade.gui.UIBoxLayout` | Linear horizontal or vertical container | `UIBoxLayout(vertical=True, space_between=8)` |
| `arcade.gui.UIAnchorLayout` | Anchors children to corners/center | `UIAnchorLayout()` |

---

## 4. Handling Events & Simulating in Tests

Widgets support decorator-style event registration or subclassing:

```python
# Decorator on widget instance
@my_button.event("on_click")
def handle_click(event: arcade.gui.UIOnClickEvent):
    print("Clicked!", event)

# Or listen to all UI events via UIManager:
class CustomHandler:
    def on_ui_event(self, event: arcade.gui.UIEvent):
        if isinstance(event, arcade.gui.UIOnClickEvent):
            print("Click detected on:", event.source)
```

### Simulating UI Events Programmatically

When testing without a real user or display, dispatch events directly:
```python
# Text change event on UIInputText
event = arcade.gui.UIOnChangeEvent(source=my_input, old_value="old", new_value="new")
my_input.dispatch_event("on_change", event)

# Button click event
click_event = arcade.gui.UIOnClickEvent(source=my_button, x=100, y=100, button=arcade.MOUSE_BUTTON_LEFT, modifiers=0)
my_button.dispatch_event("on_click", click_event)
```

---

## 5. Headless GUI Testing & Pytest Fixtures

`arcade.gui.UIManager` requires an active `arcade.Window` to bind its OpenGL texture and render surface pipelines. In CI or automated headless test environments, instantiate an invisible `arcade.Window`:

```python
import arcade
import arcade.gui
import pytest
from collections.abc import Generator

@pytest.fixture(scope="session")
def headless_arcade_window() -> Generator[arcade.Window, None, None]:
    """Shared invisible window providing OpenGL context across test sessions."""
    window = arcade.Window(width=800, height=600, title="Headless Test Window", visible=False)
    try:
        yield window
    finally:
        window.close()

@pytest.fixture
def gui_manager(headless_arcade_window: arcade.Window) -> Generator[arcade.gui.UIManager, None, None]:
    """Function-scoped, enabled UIManager fixture cleanly torn down after each test."""
    manager = arcade.gui.UIManager(window=headless_arcade_window)
    manager.enable()
    try:
        yield manager
    finally:
        manager.clear()
        manager.disable()
```

### Key Rules for Headless UI Testing:
1. **Never create multiple visible windows:** Opening windows creates unwanted taskbar popups and can fail on headless Linux runners. Use `visible=False`.
2. **Re-use the session window:** Arcade 3.x Pyglet backend can only manage one primary active window reliably. Keep the window session-scoped and instantiate fresh or cleared `UIManager` instances per test.
3. **Always `.clear()` and `.disable()`:** Disabling the `UIManager` unhooks global mouse/keyboard listeners from the window to prevent cross-test contamination.

