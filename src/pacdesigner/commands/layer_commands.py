"""Reversible commands for parallax scenery layer manipulations."""

from typing import Any, override

from pacdesigner.commands.base_command import BaseCommand
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.scene.models import SceneryLayerModel


class AddLayerCommand(BaseCommand):
    """Add a new SceneryLayerModel to scene.scenery.layers."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        layer: SceneryLayerModel,
        text: str = "Add Layer",
    ) -> None:
        """Initialize AddLayerCommand.

        Args:
            context: Reference to DocumentContext.
            layer: Layer model to append.
            text: Human-readable command description.
        """
        super().__init__(context=context, text=text)
        self._layer: SceneryLayerModel = layer.model_copy(deep=True)

    @override
    def redo(self) -> None:
        """Append the layer and select it."""
        self._context.scene.scenery.layers.append(self._layer.model_copy(deep=True))
        self._context._set_dirty(is_dirty=True)
        self._context.environment_changed.emit()
        self._context.set_selection(item_id=f"layer:{self._layer.id}")

    @override
    def undo(self) -> None:
        """Remove the added layer."""
        layers = self._context.scene.scenery.layers
        self._context.scene.scenery.layers = [layer for layer in layers if layer.id != self._layer.id]
        if self._context.selected_item_id == f"layer:{self._layer.id}":
            self._context.set_selection(item_id=None)
        self._context._set_dirty(is_dirty=True)
        self._context.environment_changed.emit()


class DeleteLayerCommand(BaseCommand):
    """Remove an existing SceneryLayerModel from scene.scenery.layers."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        layer_id: str,
        text: str = "Delete Layer",
    ) -> None:
        """Initialize DeleteLayerCommand.

        Args:
            context: Reference to DocumentContext.
            layer_id: Unique identifier of the layer to remove.
            text: Human-readable command description.
        """
        super().__init__(context=context, text=text)
        self._layer_id: str = layer_id
        self._saved_layer: SceneryLayerModel | None = None
        self._saved_index: int = -1
        for idx, layer in enumerate(context.scene.scenery.layers):
            if layer.id == layer_id:
                self._saved_layer = layer.model_copy(deep=True)
                self._saved_index = idx
                break

    @override
    def redo(self) -> None:
        """Remove the layer by ID."""
        if self._saved_layer is None:
            return
        layers = self._context.scene.scenery.layers
        self._context.scene.scenery.layers = [layer for layer in layers if layer.id != self._layer_id]
        if self._context.selected_item_id == f"layer:{self._layer_id}":
            self._context.set_selection(item_id=None)
        self._context._set_dirty(is_dirty=True)
        self._context.environment_changed.emit()

    @override
    def undo(self) -> None:
        """Restore the removed layer at its original index."""
        if self._saved_layer is None:
            return
        layers = self._context.scene.scenery.layers
        insert_idx = min(max(self._saved_index, 0), len(layers))
        layers.insert(insert_idx, self._saved_layer.model_copy(deep=True))
        self._context._set_dirty(is_dirty=True)
        self._context.environment_changed.emit()


class UpdateLayerPropertyCommand(BaseCommand):
    """Update a single property on an existing SceneryLayerModel."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        layer_id: str,
        field_name: str,
        new_value: Any,
        text: str = "Update Layer Property",
    ) -> None:
        """Initialize UpdateLayerPropertyCommand.

        Args:
            context: Reference to DocumentContext.
            layer_id: Unique identifier of the target layer.
            field_name: Attribute name on SceneryLayerModel.
            new_value: New value to assign.
            text: Human-readable command description.
        """
        super().__init__(context=context, text=text)
        self._layer_id: str = layer_id
        self._field_name: str = field_name
        self._new_value: Any = new_value
        self._old_value: Any = None
        for layer in context.scene.scenery.layers:
            if layer.id == layer_id:
                self._old_value = layer.model_dump()[field_name]
                break

    @override
    def redo(self) -> None:
        """Apply the new property value."""
        self._apply_value(value=self._new_value)

    @override
    def undo(self) -> None:
        """Restore the previous property value."""
        self._apply_value(value=self._old_value)

    def _apply_value(self, *, value: Any) -> None:
        layers = self._context.scene.scenery.layers
        for idx, layer in enumerate(layers):
            if layer.id == self._layer_id:
                layers[idx] = layer.model_copy(update={self._field_name: value})
                self._context._set_dirty(is_dirty=True)
                self._context.environment_changed.emit()
                break
