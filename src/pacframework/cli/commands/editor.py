"""CLI commands for launching PACFramework editor views."""

from pathlib import Path

import click


@click.group(name="editor", help="Visual authoring tools and editors.")
def editor_group() -> None:
    """Group for developer visual tools."""


@editor_group.command(name="scene")
@click.option(
    "-p",
    "--path",
    "scene_path",
    type=click.Path(exists=False),
    required=False,
    help="Optional path to an existing or new scene YAML file.",
)
def scene_cmd(*, scene_path: str | None = None) -> None:
    """Launch the interactive visual Scene Editor.

    Args:
        scene_path: Optional path to an existing or new scene YAML file.
    """
    import arcade

    from pacframework.editor.state.editor_context import EditorContext
    from pacframework.editor.views.scene_editor_view import SceneEditorView

    if scene_path and Path(scene_path).is_file():
        target_path = Path(scene_path).resolve()
        click.echo(f"Loading scene: {target_path}")
        context = EditorContext.from_file(path=target_path)
    elif scene_path:
        target_path = Path(scene_path).resolve()
        scene_id = target_path.stem.replace(".scene", "")
        click.echo(f"Creating new scene '{scene_id}' at: {target_path}")
        context = EditorContext.create_new(scene_id=scene_id, file_path=target_path)
    else:
        click.echo("Creating empty default scene...")
        context = EditorContext.create_new(scene_id="new_scene")

    window_title = f"PAC Scene Editor - {context.scene.id}"
    window = arcade.Window(width=1280, height=720, title=window_title, resizable=True)
    view = SceneEditorView(context=context, window=window)
    window.show_view(new_view=view)
    arcade.run()
