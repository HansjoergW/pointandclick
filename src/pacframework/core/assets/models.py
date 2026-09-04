"""Data models for asset catalog management."""

from pydantic import BaseModel, Field


class AssetItemModel(BaseModel):
    """Model representing an individual registered asset."""

    asset_id: str = Field(description="Unique identifier for the asset.")
    source_provider: str = Field(description="Name of the provider from the open-source asset directory.")
    file_path: str = Field(description="Path to the asset file inside the project.")
    type: str = Field(description="Asset type identifier, e.g. sprite_item, background, etc.")
    license: str = Field(description="Asset license, e.g. CC0, CC-BY 3.0, etc.")
    properties: dict[str, object] = Field(
        default_factory=dict, description="Optional type-specific dimensions or features."
    )


class AssetCatalogModel(BaseModel):
    """Model representing the asset catalog database."""

    assets: list[AssetItemModel] = Field(default_factory=list, description="List of all registered assets.")


__all__ = ["AssetCatalogModel", "AssetItemModel"]
