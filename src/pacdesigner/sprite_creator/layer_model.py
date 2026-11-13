"""Z-order layer and sub-layer model for the LPC Sprite Creator."""

from __future__ import annotations

from dataclasses import dataclass

BODY_TYPES: tuple[str, ...] = ("male", "female", "teen", "muscular", "pregnant", "child")

BODY_MESH_LAYERS: frozenset[str] = frozenset(
    {"body", "torso", "legs", "feet", "arms", "shoulders", "bauldron", "dress", "shield"}
)

HEAD_SHARED_LAYERS: frozenset[str] = frozenset({"hair", "hat", "eyes", "facial", "beards"})


@dataclass(frozen=True, kw_only=True)
class MainLayerSpec:
    """Definition of a top-level LPC layer category in Z-order."""

    key: str
    folder: str
    label: str
    sub_layers: tuple[str, ...]


LPC_Z_ORDER_LAYERS: tuple[MainLayerSpec, ...] = (
    MainLayerSpec(key="shadow", folder="shadow", label="1. shadow", sub_layers=("adult", "child")),
    MainLayerSpec(
        key="cape_behind",
        folder="cape",
        label="2. cape (behind)",
        sub_layers=("solid_behind", "tattered_behind"),
    ),
    MainLayerSpec(key="quiver", folder="quiver", label="3. quiver", sub_layers=("",)),
    MainLayerSpec(
        key="backpack_back",
        folder="backpack",
        label="4. backpack (back)",
        sub_layers=("backpack", "basket", "basket_contents", "squarepack", "jetpack", "jetpack_fins"),
    ),
    MainLayerSpec(
        key="body",
        folder="body",
        label="5. body",
        sub_layers=("bodies", "wound", "prosthesis", "tail", "wings"),
    ),
    MainLayerSpec(
        key="head",
        folder="head",
        label="6. head",
        sub_layers=("heads", "ears", "fins", "nose", "wrinkles", "horns"),
    ),
    MainLayerSpec(key="eyes", folder="eyes", label="7. eyes", sub_layers=("human", "cyclops", "eyebrows")),
    MainLayerSpec(
        key="facial",
        folder="facial",
        label="8. facial",
        sub_layers=("patches", "earrings", "glasses", "monocle", "masks"),
    ),
    MainLayerSpec(key="beards", folder="beards", label="9. beards", sub_layers=("mustache", "beard")),
    MainLayerSpec(
        key="feet",
        folder="feet",
        label="10. feet",
        sub_layers=(
            "socks",
            "shoes",
            "shoes2",
            "sandals",
            "slippers",
            "ghillies",
            "hoofs",
            "boots",
            "boots2",
            "boots_fold",
            "boots_rim",
            "boots_plating",
            "armour",
        ),
    ),
    MainLayerSpec(
        key="legs",
        folder="legs",
        label="11. legs",
        sub_layers=(
            "hose",
            "leggings",
            "leggings2",
            "pants",
            "pants2",
            "pantaloons",
            "shorts",
            "cuffed",
            "formal",
            "formal_striped",
            "fur",
            "skirts",
            "armour",
        ),
    ),
    MainLayerSpec(key="dress", folder="dress", label="12. dress", sub_layers=("bodice", "kimono", "slit", "sash")),
    MainLayerSpec(
        key="torso",
        folder="torso",
        label="13. torso",
        sub_layers=("bandage", "clothes", "chainmail", "armour", "jacket", "aprons", "waist"),
    ),
    MainLayerSpec(key="arms", folder="arms", label="14. arms", sub_layers=("hands", "gloves", "bracers", "armour")),
    MainLayerSpec(key="wrists", folder="wrists", label="15. wrists", sub_layers=("cuffs", "lace")),
    MainLayerSpec(
        key="shoulders",
        folder="shoulders",
        label="16. shoulders",
        sub_layers=("leather", "epaulets", "mantal", "legion", "plate"),
    ),
    MainLayerSpec(key="bauldron", folder="bauldron", label="17. bauldron", sub_layers=("male", "female")),
    MainLayerSpec(key="backpack_front", folder="backpack", label="18. backpack (front)", sub_layers=("straps",)),
    MainLayerSpec(
        key="cape_front",
        folder="cape",
        label="19. cape (front)",
        sub_layers=("solid", "tattered", "trim"),
    ),
    MainLayerSpec(
        key="neck",
        folder="neck",
        label="20. neck",
        sub_layers=("necklace", "amulet", "charm", "gem", "tie", "cravat", "jabot", "scarf", "capeclip", "capetie"),
    ),
    MainLayerSpec(key="hair", folder="hair", label="21. hair", sub_layers=("",)),
    MainLayerSpec(
        key="hat",
        folder="hat",
        label="22. hat",
        sub_layers=("headband", "accessory", "cloth", "formal", "magic", "pirate", "holiday", "helmet", "visor"),
    ),
    MainLayerSpec(key="tools", folder="tools", label="23. tools", sub_layers=("rod", "thrust", "whip")),
    MainLayerSpec(
        key="weapon",
        folder="weapon",
        label="24. weapon",
        sub_layers=("sword", "blunt", "polearm", "ranged", "magic"),
    ),
    MainLayerSpec(
        key="shield",
        folder="shield",
        label="25. shield",
        sub_layers=(
            "crusader",
            "heater",
            "kite",
            "scutum",
            "scutum_trim",
            "spartan",
            "two_engrailed",
            "two_engrailed_trim",
            "plus",
            "male",
            "female",
        ),
    ),
)


class LpcLayerModel:
    """Manages selected LPC assets across the canonical Z-order layer stack."""

    def __init__(self) -> None:
        """Initialize an empty layer selection map."""
        self._selections: dict[tuple[str, str], str] = {}

    def set_selection(self, *, main_key: str, sub_layer: str, layer_path: str | None) -> None:
        """Set or clear the selected LPC asset path for a main/sub-layer pair."""
        slot = (main_key, sub_layer)
        if layer_path is None or layer_path == "":
            self._selections.pop(slot, None)
        else:
            self._selections[slot] = layer_path

    def get_selection(self, *, main_key: str, sub_layer: str) -> str | None:
        """Return the selected LPC asset path for a main/sub-layer pair, or None."""
        return self._selections.get((main_key, sub_layer))

    def active_count(self, *, main_key: str) -> int:
        """Return the number of active sub-layers for a given main layer key."""
        return sum(1 for (m_key, _sub) in self._selections if m_key == main_key)

    def ordered_layers(self) -> list[str]:
        """Return all selected LPC layer paths in canonical bottom-to-top Z-order."""
        ordered: list[str] = []
        for spec in LPC_Z_ORDER_LAYERS:
            if spec.sub_layers == ("",):
                val = self._selections.get((spec.key, ""))
                if val is not None:
                    ordered.append(val)
                continue
            for sub in spec.sub_layers:
                val = self._selections.get((spec.key, sub))
                if val is not None:
                    ordered.append(val)
        return ordered

    def clear(self) -> None:
        """Clear all layer selections."""
        self._selections.clear()

