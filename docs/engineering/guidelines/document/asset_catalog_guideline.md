---
id: GDL-ASSET-CATALOG
title: Guidelines for Asset Cataloging
type: guideline
status: approved
description: Guidelines for Asset Cataloging
tags: [guidelines, engineering, asset, catalog]
enforcement: [tool, test, agent]
prefix: DOC-AST
---

# Asset Cataloging Guidelines

## DOC-AST-001 Asset Catalog Schema Standardization
**Description:** All project assets must be registered in the central asset catalog database (`assets/data/assets.json` or `data/assets.json`) and validate against the Pydantic asset catalog model (`AssetCatalogModel`). This ensures consistent licensing, tracking, and paths. JSON schemas can be exported on demand via `pac schema export`.

### Examples
#### Good
> [!TIP]
> Correctly formatted JSON asset entry conforming to the standard.
```json
{
  "asset_id": "key_gold",
  "source_provider": "graphics_kenney",
  "file_path": "assets/sprites/items/key_gold.png",
  "type": "sprite_item",
  "license": "CC0"
}
```

#### Bad
> [!WARNING]
> Missing required license, provider, type, or wrong path key names.
```json
{
  "id": "key_gold",
  "path": "sprites/items/key_gold.png"
}
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-AST-001-C-01 | Verify `assets/data/assets.json` is successfully validated against `AssetCatalogModel`. | Test | demo_game/tests/compliance/test_asset_catalog.py |



---

## DOC-AST-002 Resource Directory Organization
**Description:** All runtime resources required during game execution must reside under the `assets/` directory (e.g., scenes, items, sprites, compiled story JSON). Build-time configurations, schemas, and source files (e.g., `.ink` files, character spritesheet source JSONs) must reside outside `assets/`.

### Examples
#### Good
> [!TIP]
> Runtime resources are nested in the assets folder.
```
assets/data/scenes/room_street.json
assets/data/items.json
assets/story/main_story.json
```

#### Bad
> [!WARNING]
> Runtime resources are mixed with schemas or developer configs in the project root data directory.
```
data/scenes/room_street.json
dialogue/main_story.json
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-AST-002-C-01 | Verify that no runtime resources (scenes, items, compiled story JSON) exist outside the `assets/` directory. | Test | tests/compliance/document/test_asset_catalog.py::test_runtime_resources_are_inside_assets |


