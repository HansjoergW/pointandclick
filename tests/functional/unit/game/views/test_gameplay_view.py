import arcade

from game.views.gameplay_view import GameplayView


def test_mouse_motion_hover_bars():
    win = arcade.Window(640, 360, visible=False)
    view = GameplayView()
    win.show_view(view)
    view.setup("room_street")

    # Hover top -> MenuUI shows
    view.on_mouse_motion(320, 350, 0, 0)
    assert view.menu_ui.enabled is True

    # Move mouse down -> MenuUI hides
    view.on_mouse_motion(320, 200, 0, 0)
    assert view.menu_ui.enabled is False

    # Hover bottom -> InventoryUI shows
    view.on_mouse_motion(130, 10, 0, 0)
    assert view.inventory_ui.enabled is True
    assert view.inventory_ui.hovered_item_id == "small_key"

    # Move mouse up -> InventoryUI hides
    view.on_mouse_motion(320, 100, 0, 0)
    assert view.inventory_ui.enabled is False


def test_gameplay_view_draw_and_clicks():
    win = arcade.Window(640, 360, visible=False)
    view = GameplayView()
    win.show_view(view)
    view.setup("room_street")

    # 1. on_draw with different UI overlays active
    view.inventory_ui.enabled = True
    view.menu_ui.enabled = True
    view.dialog_ui.show_dialog("Test dialog")
    view.on_draw()

    # 2. on_mouse_press during active dialog
    view.on_mouse_press(320, 180, 1, 0)

    # 3. on_mouse_press with menu_ui enabled at top
    view.dialog_ui.active = False
    view.menu_ui.enabled = True
    view.on_mouse_press(30, 350, 1, 0)

    # 4. on_mouse_press with inventory_ui enabled at bottom
    view.inventory_ui.enabled = True
    view.on_mouse_press(30, 10, 1, 0)

    # 5. on_mouse_press in scene area
    view.menu_ui.enabled = False
    view.inventory_ui.enabled = False
    view.on_mouse_press(320, 180, 1, 0)

    # 6. on_key_press delegation
    view.dialog_ui.show_dialog("Dialog active")
    view.on_key_press(arcade.key.SPACE, 0)

    view.dialog_ui.active = False
    view.on_key_press(arcade.key.F3, 0)
