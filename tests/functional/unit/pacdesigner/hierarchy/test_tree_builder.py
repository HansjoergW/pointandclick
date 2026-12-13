"""Unit tests for TreeBuilder hierarchy construction."""

import pytest

from pacdesigner.hierarchy.tree_builder import TreeBuilder
from pacdesigner.hierarchy.tree_node import TreeNode
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.scene.models import SceneryLayerModel


@pytest.mark.spec("F-DSN-HIERARCHY-006-C-001")
def test_tree_builder_layers_node_sorted_by_z_index() -> None:
    """TreeBuilder places Layers under Environment sorted ascending by z_index."""
    ctx = DocumentContext()
    scene = ctx.scene
    scene.scenery.layers = [
        SceneryLayerModel(id="fg_mist", image="mist.png", z_index=10),
        SceneryLayerModel(id="bg_sky", image="sky.png", z_index=-30),
        SceneryLayerModel(id="bg_hills", image="hills.png", z_index=-10),
    ]
    root = TreeNode(title="Root", item_id="root", category=None)
    TreeBuilder.build_scene_tree(scene=scene, root=root)

    scene_node = root.children[0]
    env_node = next(child for child in scene_node.children if child.item_id == "environment")
    layers_node = next(child for child in env_node.children if child.item_id == "layers")

    assert [child.item_id for child in layers_node.children] == [
        "layer:bg_sky",
        "layer:bg_hills",
        "layer:fg_mist",
    ]
    assert layers_node.children[0].title == "[-30] bg_sky"


@pytest.mark.constraint("F-DSN-HIERARCHY-001-C-006", hash="145ec")
@pytest.mark.constraint("F-DSN-HIERARCHY-003-C-003", hash="09ea7")
def test_tree_builder_drawing_audio_component_node() -> None:
    """TreeBuilder adds Audio child node iff a drawing has a bound AudioEmitterModel with GuidePane-only toggle."""
    from pacdesigner.hierarchy.tree_visibility_helper import TreeVisibilityHelper
    from pacframework.core.audio.models import AudioBus, AudioEmitterModel
    from pacframework.core.scene.models import SceneAudioConfig
    from pacframework.rendering.drawables.static_image import StaticImageDrawingModel

    ctx = DocumentContext()
    ctx.scene.scenery.drawings = [
        StaticImageDrawingModel(id="fountain", image="fountain.png"),
        StaticImageDrawingModel(id="bench", image="bench.png"),
    ]
    ctx.scene.audio = SceneAudioConfig(
        emitters=[
            AudioEmitterModel(
                id="fountain_audio",
                file="assets/audio/ambience/water.wav",
                bus=AudioBus.AMBIENCE,
                target_entity_id="fountain",
            )
        ]
    )

    root = TreeNode(title="Root", item_id="root", category=None)
    TreeBuilder.build_scene_tree(scene=ctx.scene, root=root)

    scene_node = root.children[0]
    drawings_node = next(c for c in scene_node.children if c.item_id == "drawings")
    fountain_node = next(c for c in drawings_node.children if c.item_id == "fountain")
    bench_node = next(c for c in drawings_node.children if c.item_id == "bench")

    fountain_audio_nodes = [c for c in fountain_node.children if c.component_type == "audio"]
    assert len(fountain_audio_nodes) == 1
    audio_node = fountain_audio_nodes[0]
    assert audio_node.title == "Audio"
    assert audio_node.item_id == "fountain:audio"
    assert not TreeVisibilityHelper.is_column_checkable(node=audio_node, column=TreeVisibilityHelper.COL_GAME)
    assert TreeVisibilityHelper.is_column_checkable(node=audio_node, column=TreeVisibilityHelper.COL_GUIDE)

    assert not any(c.component_type == "audio" for c in bench_node.children)


def test_tree_builder_static_audio_emitters_under_environment_audio() -> None:
    """TreeBuilder places static emitters under Environment -> Audio with COL_GUIDE toggle only."""
    from pacdesigner.hierarchy.tree_visibility_helper import TreeVisibilityHelper
    from pacframework.core.audio.models import AudioBus, AudioEmitterModel
    from pacframework.core.navigation.pixel_geometry import PixelPoint
    from pacframework.core.scene.models import SceneAudioConfig

    ctx = DocumentContext()
    ctx.scene.audio = SceneAudioConfig(
        emitters=[
            AudioEmitterModel(
                id="fountain_hum",
                file="assets/audio/ambience/water.wav",
                bus=AudioBus.AMBIENCE,
                position=PixelPoint(x=320, y=180),
            ),
            AudioEmitterModel(
                id="bat_chirp",
                file="assets/audio/sfx/bat.wav",
                bus=AudioBus.SFX,
                target_entity_id="bat_1",
            ),
        ]
    )

    root = TreeNode(title="Root", item_id="root", category=None)
    TreeBuilder.build_scene_tree(scene=ctx.scene, root=root)

    scene_node = root.children[0]
    env_node = next(c for c in scene_node.children if c.item_id == "environment")
    audio_node = next(c for c in env_node.children if c.item_id == "audio")

    assert not TreeVisibilityHelper.is_column_checkable(node=audio_node, column=TreeVisibilityHelper.COL_GAME)
    assert not TreeVisibilityHelper.is_column_checkable(node=audio_node, column=TreeVisibilityHelper.COL_GUIDE)

    assert [c.title for c in audio_node.children] == ["fountain_hum"]
    child = audio_node.children[0]
    assert child.item_id == "audio_emitter:fountain_hum"
    assert child.category == "environment"
    assert child.component_type == "audio"
    assert not TreeVisibilityHelper.is_column_checkable(node=child, column=TreeVisibilityHelper.COL_GAME)
    assert TreeVisibilityHelper.is_column_checkable(node=child, column=TreeVisibilityHelper.COL_GUIDE)
