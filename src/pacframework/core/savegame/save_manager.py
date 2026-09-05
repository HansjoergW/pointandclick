"""Savegame manager — Headless serialization, slot management, and atomic disk persistence."""

import json
import logging
from pathlib import Path

import yaml

from pacframework.core.json.loader import load_data_file
from pacframework.core.savegame.models import SaveGameDataModel, SaveMetadataModel
from pacframework.exceptions import SaveGameCorruptedError, SaveGameError, SaveSlotNotFoundError

logger = logging.getLogger(__name__)


class SaveGameManager:
    """Manages game state persistence, slots, thumbnails, and atomic disk operations."""

    def __init__(self, *, save_dir: Path | str = "saves", max_slots: int = 10) -> None:
        """Initialize the SaveGameManager.

        Args:
            save_dir: Base directory for storing savegames.
            max_slots: Maximum number of numbered slots supported.
        """
        self.save_dir = Path(save_dir)
        self.max_slots = max_slots
        self.ensure_save_directory()

    def ensure_save_directory(self) -> None:
        """Ensure that the save directory exists on disk.

        Raises:
            SaveGameError: If creating the save directory fails.
        """
        try:
            self.save_dir.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            raise SaveGameError(message=f"Failed to create save directory '{self.save_dir}': {e}") from e

    def _get_slot_base_path(self, *, slot_id: str) -> Path:
        """Get the base path (without extension) for a slot ID.

        Args:
            slot_id: Unique slot identifier.

        Returns:
            Path object to the slot basename inside save_dir.

        Raises:
            SaveGameError: If the slot ID is empty.
        """
        clean_id = slot_id.strip()
        if not clean_id:
            raise SaveGameError(message="Slot ID cannot be empty.")
        return self.save_dir / clean_id

    def find_slot_file(self, *, slot_id: str) -> Path | None:
        """Find the savegame file for a given slot ID (.yaml, .yml, or .json).

        Args:
            slot_id: Unique slot identifier.

        Returns:
            Path to the existing save file, or None if it doesn't exist.
        """
        base = self._get_slot_base_path(slot_id=slot_id)
        for ext in (".yaml", ".yml", ".json"):
            candidate = base.with_suffix(ext)
            if candidate.is_file():
                return candidate
        return None

    def slot_exists(self, *, slot_id: str) -> bool:
        """Check whether a save slot already contains data.

        Args:
            slot_id: Slot identifier.

        Returns:
            True if a save file exists for the slot, False otherwise.
        """
        return self.find_slot_file(slot_id=slot_id) is not None

    def save_to_file(
        self,
        *,
        path: Path | str,
        game_state: SaveGameDataModel,
        thumbnail_data: bytes | None = None,
    ) -> Path:
        """Atomically save state to an arbitrary path with optional companion thumbnail.

        Args:
            path: Target file path (.yaml, .yml, or .json).
            game_state: Complete save state data model.
            thumbnail_data: Optional PNG image byte payload.

        Returns:
            Resolved Path of the saved state file.

        Raises:
            SaveGameError: If serializing or writing fails.
        """
        target_path = Path(path).resolve()
        target_path.parent.mkdir(parents=True, exist_ok=True)

        suffix = target_path.suffix.lower()
        if suffix not in (".yaml", ".yml", ".json"):
            suffix = ".yaml"
            target_path = target_path.with_suffix(".yaml")

        # Save companion thumbnail if provided
        if thumbnail_data is not None:
            thumb_path = target_path.with_suffix(".png")
            tmp_thumb = target_path.with_suffix(".png.tmp")
            try:
                tmp_thumb.write_bytes(thumbnail_data)
                tmp_thumb.replace(thumb_path)
                game_state.metadata.thumbnail_file = thumb_path.name
                logger.debug("Saved thumbnail to '%s'", thumb_path)
            except Exception as e:
                logger.warning("Failed to save thumbnail for '%s': %e", target_path, e)
                if tmp_thumb.exists():
                    tmp_thumb.unlink(missing_ok=True)

        payload = game_state.model_dump(mode="json")

        tmp_path = target_path.with_suffix(f"{suffix}.tmp")
        try:
            with tmp_path.open("w", encoding="utf-8") as f:
                if suffix in (".yaml", ".yml"):
                    yaml.safe_dump(payload, f, sort_keys=False, allow_unicode=True)
                else:
                    json.dump(payload, f, indent=2, ensure_ascii=False)

            # Atomic rename / replace
            tmp_path.replace(target_path)
            logger.info("Successfully saved game to '%s'", target_path)
            return target_path
        except Exception as e:
            if tmp_path.exists():
                tmp_path.unlink(missing_ok=True)
            raise SaveGameError(message=f"Failed to write savegame to '{target_path}': {e}") from e

    def load_from_file(self, *, path: Path | str) -> SaveGameDataModel:
        """Load and validate savegame data from a file.

        Args:
            path: Path to the save file.

        Returns:
            Validated SaveGameDataModel instance.

        Raises:
            SaveSlotNotFoundError: If the file does not exist.
            SaveGameCorruptedError: If parsing or Pydantic validation fails.
        """
        target_path = Path(path).resolve()
        if not target_path.is_file():
            raise SaveSlotNotFoundError(slot_id=str(target_path))

        try:
            data = load_data_file(path=target_path)
            return SaveGameDataModel.model_validate(data)
        except Exception as e:
            raise SaveGameCorruptedError(path=str(target_path), message=str(e)) from e

    def save_slot(
        self,
        *,
        slot_id: str,
        game_state: SaveGameDataModel,
        thumbnail_data: bytes | None = None,
        use_yaml: bool = True,
    ) -> Path:
        """Save game state to a specific slot ID.

        Args:
            slot_id: Slot identifier.
            game_state: SaveGameDataModel instance.
            thumbnail_data: Optional PNG bytes for thumbnail.
            use_yaml: If True, writes .yaml; otherwise writes .json.

        Returns:
            Resolved Path of the saved file.
        """
        game_state.metadata.slot_id = slot_id
        ext = ".yaml" if use_yaml else ".json"
        target_path = self._get_slot_base_path(slot_id=slot_id).with_suffix(ext)
        return self.save_to_file(path=target_path, game_state=game_state, thumbnail_data=thumbnail_data)

    def load_slot(self, *, slot_id: str) -> SaveGameDataModel:
        """Load game state from a specific slot ID.

        Args:
            slot_id: Slot identifier.

        Returns:
            Validated SaveGameDataModel instance.

        Raises:
            SaveSlotNotFoundError: If slot doesn't exist.
            SaveGameCorruptedError: If slot file is corrupted.
        """
        slot_file = self.find_slot_file(slot_id=slot_id)
        if not slot_file:
            raise SaveSlotNotFoundError(slot_id=slot_id)
        return self.load_from_file(path=slot_file)

    def get_slot_metadata(self, *, slot_id: str) -> SaveMetadataModel | None:
        """Retrieve metadata for a slot without loading full custom state.

        Args:
            slot_id: Slot identifier.

        Returns:
            SaveMetadataModel if slot exists, None otherwise.
        """
        slot_file = self.find_slot_file(slot_id=slot_id)
        if not slot_file:
            return None
        try:
            state = self.load_from_file(path=slot_file)
            return state.metadata
        except Exception as e:
            logger.warning("Failed to load metadata for slot '%s': %s", slot_id, e)
            return None

    def list_slots(self) -> list[SaveMetadataModel]:
        """Discover and list metadata for all existing save slots.

        Returns:
            List of SaveMetadataModel sorted descending by timestamp.
        """
        if not self.save_dir.is_dir():
            return []

        results: list[SaveMetadataModel] = []
        seen_slot_ids: set[str] = set()

        for file_path in self.save_dir.iterdir():
            if file_path.suffix.lower() in (".yaml", ".yml", ".json"):
                slot_id = file_path.stem
                if slot_id in seen_slot_ids:
                    continue
                try:
                    meta = self.get_slot_metadata(slot_id=slot_id)
                    if meta:
                        results.append(meta)
                        seen_slot_ids.add(slot_id)
                except Exception as e:
                    logger.debug("Skipping unreadable slot file '%s': %s", file_path, e)

        # Sort newest first
        results.sort(key=lambda m: m.timestamp, reverse=True)
        return results

    def delete_slot(self, *, slot_id: str) -> bool:
        """Delete a save slot and its companion thumbnail.

        Args:
            slot_id: Slot identifier.

        Returns:
            True if files were deleted, False if slot did not exist.
        """
        deleted = False
        slot_file = self.find_slot_file(slot_id=slot_id)
        if slot_file and slot_file.exists():
            slot_file.unlink(missing_ok=True)
            deleted = True

        thumb_file = self._get_slot_base_path(slot_id=slot_id).with_suffix(".png")
        if thumb_file.exists():
            thumb_file.unlink(missing_ok=True)
            deleted = True

        return deleted
