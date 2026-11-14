"""Unit tests for LpcLayerModel and LPC Z-order definitions."""

from __future__ import annotations

from pacdesigner.sprite_creator.layer_model import LPC_Z_ORDER_LAYERS, LpcLayerModel


class TestLpcLayerModel:
    """Tests for LpcLayerModel Z-ordering and selection management."""

    def test_ordered_layers_follows_canonical_z_order(self) -> None:
        """Selected layers are returned in strict bottom-to-top Z-order."""
        model = LpcLayerModel()
        model.set_selection(main_key="hat", sub_layer="formal", layer_path="hat::formal::bowler::adult::black")
        model.set_selection(main_key="body", sub_layer="bodies", layer_path="body::bodies::male::light")
        model.set_selection(main_key="backpack_back", sub_layer="backpack", layer_path="backpack::backpack::brown")
        model.set_selection(main_key="torso", sub_layer="jacket", layer_path="torso::jacket::trench::male::dark_gray")
        model.set_selection(main_key="torso", sub_layer="clothes", layer_path="torso::clothes::shortsleeve::white")

        assert model.ordered_layers() == [
            "backpack::backpack::brown",
            "body::bodies::male::light",
            "torso::clothes::shortsleeve::white",
            "torso::jacket::trench::male::dark_gray",
            "hat::formal::bowler::adult::black",
        ]

    def test_set_selection_none_clears_slot_and_updates_active_count(self) -> None:
        """Setting a slot to None removes it and decrements active_count."""
        model = LpcLayerModel()
        model.set_selection(main_key="torso", sub_layer="clothes", layer_path="torso::clothes::shirt")
        model.set_selection(main_key="torso", sub_layer="jacket", layer_path="torso::jacket::vest")
        assert model.active_count(main_key="torso") == 2

        model.set_selection(main_key="torso", sub_layer="jacket", layer_path=None)
        assert model.active_count(main_key="torso") == 1
        assert model.get_selection(main_key="torso", sub_layer="jacket") is None

    def test_z_order_contains_all_expected_categories(self) -> None:
        """Canonical Z-order includes shadow, backpack_back, body, torso, hair, and shield."""
        keys = [spec.key for spec in LPC_Z_ORDER_LAYERS]
        assert keys[0] == "shadow"
        assert keys.index("backpack_back") < keys.index("body")
        assert keys.index("body") < keys.index("torso")
        assert keys.index("torso") < keys.index("hair")
        assert keys[-1] == "shield"
