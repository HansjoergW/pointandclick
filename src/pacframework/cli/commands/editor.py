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
@click.option(
    "-d",
    "--project",
    "project_path",
    type=click.Path(exists=True, file_okay=False, dir_okay=True),
    required=False,
    help="Optional root directory of the game project.",
)
def scene_cmd(*, scene_path: str | None = None, project_path: str | None = None) -> None:
    """Launch the interactive visual Scene Editor.

    Args:
        scene_path: Optional path to an existing or new scene YAML file.
        project_path: Optional root directory of the game project.
    """
    import arcade

    from pacframework.editor.state.editor_context import EditorContext
    from pacframework.editor.state.project_context import ProjectRootContext
    from pacframework.editor.views.scene_editor_view import SceneEditorView

    # Resolve project context
    search_start = project_path or scene_path or Path.cwd()
    project_ctx = ProjectRootContext.from_path(path=search_start)

    show_picker_on_startup = False

    if scene_path and Path(scene_path).is_file():
        target_path = Path(scene_path).resolve()
        click.echo(f"Loading scene: {target_path}")
        context = EditorContext.from_file(path=target_path, project_context=project_ctx)
    elif scene_path:
        target_path = Path(scene_path).resolve()
        scene_id = target_path.stem.replace(".scene", "")
        click.echo(f"Creating new scene '{scene_id}' at: {target_path}")
        context = EditorContext.create_new(scene_id=scene_id, file_path=target_path, project_context=project_ctx)
    else:
        # Discover existing scenes in project
        discovered = project_ctx.discover_scenes()
        if discovered:
            # Load default scene from game config or first discovered scene
            target_scene_path = discovered[0][1]
            if project_ctx.game_config is not None:
                start_id = project_ctx.game_config.gameplay.starting_scene
                matched = [p for sid, p in discovered if sid == start_id]
                if matched:
                    target_scene_path = matched[0]

            click.echo(f"Opening project scene: {target_scene_path}")
            context = EditorContext.from_file(path=target_scene_path, project_context=project_ctx)
            show_picker_on_startup = True
        else:
            click.echo("Creating empty default scene...")
            context = EditorContext.create_new(scene_id="new_scene", project_context=project_ctx)

    window_title = f"PAC Scene Editor - {context.scene.id}"
    window = arcade.Window(width=1280, height=720, title=window_title, resizable=True)
    view = SceneEditorView(context=context, window=window)
    if show_picker_on_startup:
        view.open_scene_switcher()
    window.show_view(new_view=view)
    arcade.run()
