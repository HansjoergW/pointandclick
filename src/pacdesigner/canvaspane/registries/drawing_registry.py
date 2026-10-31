"""Drawing projector registry managing canvas drawing projection factories."""

import logging

from pacdesigner.canvaspane.elements.drawable_element import DrawableElement
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.registries.registry import ComponentRegistry
from pacframework.core.scene.drawings import DrawingBaseModel

logger = logging.getLogger(__name__)

# Module singleton registry for drawing projectors
drawing_projector_registry = ComponentRegistry[DrawingBaseModel, DrawableElement](name="drawing_projectors")


def create_projected_drawing(
    *,
    context: DocumentContext,
    drawing_id: str,
    model: DrawingBaseModel,
    layer_visible: bool,
    scene_height: float,
) -> DrawableElement | None:
    """Projects a DrawingBaseModel into a DrawableElement via the registry with graceful fallback.

    Args:
        context: DocumentContext for assets and entity visibility.
        drawing_id: Unique drawing identifier.
        model: Concrete DrawingBaseModel.
        layer_visible: Master visibility of the drawings layer.
        scene_height: Scene height for inverted-Y calculations.

    Returns:
        Projected DrawableElement, or None if projection fails or type is unregistered.
    """
    try:
        factory = drawing_projector_registry.create(
            config=model,
            context=context,
            drawing_id=drawing_id,
            scene_height=scene_height,
            layer_visible=layer_visible,
        )
        return factory  # type: ignore[no-any-return]
    except ValueError:
        logger.warning(
            "Unregistered drawing model type '%s' for drawing '%s'. Gracefully ignoring.",
            type(model),
            drawing_id,
        )
        return None
