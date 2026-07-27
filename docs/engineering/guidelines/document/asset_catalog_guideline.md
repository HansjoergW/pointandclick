---
description: "Guidelines for Asset Cataloging"
prefix: "DOC-AST"
---

# Asset Cataloging Guidelines

## DOC-AST-001 Asset Catalog Schema Standardization
**Description:** All project assets must be registered in the central asset catalog database (`data/assets.json`) and validate against the asset JSON schema (`data/schemas/asset.schema.json`). This ensures consistent licensing, tracking, and paths.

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
| DOC-AST-001-C-01 | Verify `data/assets.json` is successfully validated against `data/schemas/asset.schema.json`. | Test | tests/compliance/document/test_asset_catalog.py |

