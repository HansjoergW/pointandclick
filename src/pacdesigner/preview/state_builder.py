"""Builder transforming PreviewConfigModel into SaveGameDataModel payload."""

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from pacdesigner.preview.models import PreviewConfigModel
from pacframework.core.savegame.models import SaveGameDataModel, SaveMetadataModel


class PreviewStateBuilder:
    """Serializes preview configuration into SaveGameDataModel payloads."""

    @staticmethod
    def build_savegame_payload(
        *,
        config: PreviewConfigModel,
        default_spawn: tuple[float, float] = (100.0, 100.0),
    ) -> SaveGameDataModel:
        """Construct SaveGameDataModel from preview configuration.

        Args:
            config: Complete preview configuration profile.
            default_spawn: Fallback coordinates if no spawn position is specified.

        Returns:
            Constructed SaveGameDataModel ready for JSON serialization.
        """
        spawn = config.spawn_position if config.spawn_position is not None else default_spawn

        metadata = SaveMetadataModel(
            slot_id="preview",
            scene_id=config.scene_id,
            scene_title=f"Preview: {config.scene_id}",
            timestamp=datetime.now(UTC),
            thumbnail_file=None,
            playtime_seconds=0.0,
        )

        ink_state_payload = json.dumps(config.narrative_variables) if config.narrative_variables else "{}"

        custom_data: dict[str, Any] = {
            "preview_mode": True,
            "isolate_scene": config.isolate_scene,
            "disable_menu": config.disable_menu,
            "use_spawn_position": config.spawn_position is not None,
            "narrative_variables": dict(config.narrative_variables),
        }
        if config.entrance_id:
            custom_data["entrance_id"] = config.entrance_id
        if config.scene_file_path:
            custom_data["scene_file_path"] = config.scene_file_path
        if config.initial_cutscene_override:
            custom_data["initial_cutscene_override"] = config.initial_cutscene_override

        return SaveGameDataModel(
            metadata=metadata,
            scene_id=config.scene_id,
            player_position=spawn,
            player_facing=config.player_facing,
            inventory=list(config.inventory),
            ink_state=ink_state_payload,
            custom_data=custom_data,
        )

    @classmethod
    def write_state_file(
        cls,
        *,
        config: PreviewConfigModel,
        destination_path: Path,
        default_spawn: tuple[float, float] = (100.0, 100.0),
    ) -> Path:
        """Serialize configuration into a temporary savegame JSON file.

        Args:
            config: Preview configuration profile.
            destination_path: Path to target JSON file.
            default_spawn: Fallback coordinates if no spawn position is specified.

        Returns:
            Absolute destination Path.
        """
        payload = cls.build_savegame_payload(config=config, default_spawn=default_spawn)
        destination_path.parent.mkdir(parents=True, exist_ok=True)
        destination_path.write_text(payload.model_dump_json(indent=2), encoding="utf-8")
        return destination_path.resolve()
