"""Validation helpers for game configuration paths and asset catalogs."""

from pathlib import Path

from pacframework.core.assets.models import AssetCatalogModel
from pacframework.core.engine.game_config import PACGameConfig
from pacframework.core.json.loader import load_data_file


def validate_asset_catalog(*, assets_json_path: Path, schema_path: Path | None = None) -> None:
    """Validate an assets database (YAML or JSON) against the asset catalog Pydantic model.

    Args:
        assets_json_path: Path to assets.yaml or assets.json.
        schema_path: Optional path to schema (deprecated, kept for compatibility).

    Raises:
        FileNotFoundError: If the asset database file does not exist (or provided schema_path does not exist).
        pydantic.ValidationError: If the asset database file fails Pydantic schema validation.
    """
    if schema_path is not None and not schema_path.is_file():
        msg = f"Asset schema not found at: {schema_path}"
        raise FileNotFoundError(msg)
    if not assets_json_path.is_file():
        msg = f"Asset database not found at: {assets_json_path}"
        raise FileNotFoundError(msg)

    assets_data = load_data_file(path=assets_json_path)
    AssetCatalogModel.model_validate(assets_data)


def validate_game_config_paths(*, config_path: Path, base_dir: Path | None = None) -> PACGameConfig:
    """Validate that all paths declared in game_config exist on disk.

    Args:
        config_path: Path to game_config.yaml or game_config.json.
        base_dir: Optional base directory to resolve relative paths against (defaults to config parent's parent).

    Returns:
        The validated PACGameConfig instance.

    Raises:
        FileNotFoundError: If the config file or any configured path does not exist on disk.
    """
    if not config_path.is_file():
        msg = f"Game config not found at: {config_path}"
        raise FileNotFoundError(msg)

    effective_base = base_dir if base_dir is not None else config_path.resolve().parent.parent
    config = PACGameConfig.from_file(path=config_path, base_dir=effective_base)

    if not config.assets_dir.is_dir():
        msg = f"Configured assets_dir does not exist: {config.assets_dir}"
        raise FileNotFoundError(msg)

    if not config.scenes_dir.is_dir():
        msg = f"Configured scenes_dir does not exist: {config.scenes_dir}"
        raise FileNotFoundError(msg)

    if not config.items_file.is_file():
        msg = f"Configured items_file does not exist: {config.items_file}"
        raise FileNotFoundError(msg)

    if not config.player_spritesheet.is_file():
        msg = f"Configured player_spritesheet does not exist: {config.player_spritesheet}"
        raise FileNotFoundError(msg)

    if config.ink_story_file is not None and not config.ink_story_file.is_file():
        msg = f"Configured ink_story_file does not exist: {config.ink_story_file}"
        raise FileNotFoundError(msg)

    if config.i18n_dir is not None and not config.i18n_dir.is_dir():
        msg = f"Configured i18n_dir does not exist: {config.i18n_dir}"
        raise FileNotFoundError(msg)

    return config
