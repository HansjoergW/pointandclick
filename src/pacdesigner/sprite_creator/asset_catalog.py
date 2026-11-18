"""Asset catalog scanner and filter for LPC spritesheet resources."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path

from pacdesigner.sprite_creator.layer_model import BODY_MESH_LAYERS, BODY_TYPES, HEAD_SHARED_LAYERS

logger = logging.getLogger(__name__)


@dataclass(frozen=True, kw_only=True)
class LpcAssetEntry:
    """Represents a single LPC layer PNG asset on disk."""

    layer_path: str
    file_path: Path
    main_folder: str
    sub_layer: str


class LpcAssetCatalog:
    """Scans and filters LPC spritesheet assets from a configured root directory."""

    def __init__(self, *, assets_dir: Path) -> None:
        """Initialize the catalog for the given LPC spritesheets directory."""
        self._assets_dir = assets_dir
        self._entries_by_folder: dict[str, list[LpcAssetEntry]] = {}

    @property
    def assets_dir(self) -> Path:
        """Return the configured LPC spritesheets root directory."""
        return self._assets_dir

    def scan(self) -> None:
        """Scan the assets directory and index all PNG layer files."""
        self._entries_by_folder.clear()
        if not self._assets_dir.is_dir():
            logger.warning("LPC assets directory does not exist: %s", self._assets_dir)
            return

        for png_path in sorted(self._assets_dir.rglob("*.png")):
            rel = png_path.relative_to(self._assets_dir)
            parts = rel.with_suffix("").parts
            if len(parts) < 2:
                continue
            main_folder = parts[0]
            sub_layer = parts[1] if len(parts) > 2 else ""
            layer_path = "::".join(parts)
            entry = LpcAssetEntry(
                layer_path=layer_path,
                file_path=png_path,
                main_folder=main_folder,
                sub_layer=sub_layer,
            )
            self._entries_by_folder.setdefault(main_folder, []).append(entry)

    def list_assets(
        self,
        *,
        main_folder: str,
        sub_layer: str,
        body_type: str,
        search_text: str = "",
        extended_only: bool = False,
    ) -> list[LpcAssetEntry]:
        """Return filtered assets for a given main folder, sub-layer, body type, and search query."""
        entries = self._entries_by_folder.get(main_folder, [])
        query = search_text.strip().lower()
        other_bodies = {b for b in BODY_TYPES if b != body_type}
        results: list[LpcAssetEntry] = []

        for entry in entries:
            if sub_layer and entry.sub_layer != sub_layer:
                continue
            if not self._matches_body_type(
                main_folder=main_folder,
                layer_path=entry.layer_path,
                body_type=body_type,
                other_bodies=other_bodies,
            ):
                continue
            if query and query not in entry.layer_path.lower():
                continue
            if extended_only:
                from PySide6.QtGui import QImage

                if QImage(str(entry.file_path)).height() <= 1344:
                    continue
            results.append(entry)
        return results

    @staticmethod
    def _matches_body_type(
        *,
        main_folder: str,
        layer_path: str,
        body_type: str,
        other_bodies: set[str],
    ) -> bool:
        """Check whether an asset path is compatible with the selected body type."""
        if main_folder in HEAD_SHARED_LAYERS:
            return True
        if main_folder not in BODY_MESH_LAYERS:
            return True
        tokens = set(layer_path.lower().split("::"))
        if body_type in tokens:
            return True
        return not any(other in tokens for other in other_bodies)
