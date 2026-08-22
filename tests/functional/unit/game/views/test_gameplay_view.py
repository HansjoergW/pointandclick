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
