---
name: lpcg-builder
description: Generates 2D pixel art spritesheets following the LPC standard from JSON configuration files using the helper script `build_lpc_character.py` and the CLI tool `lpcg-build`.
---

# LPCG Builder Skill (JSON-Based)

This skill describes how new character spritesheets are defined using JSON configuration files and generated via the Python wrapper.

## When to Use This Skill

- When a new NPC or main character needs to be created as a PNG spritesheet.
- When the clothing, armor, hair, or race of a sprite needs to be changed.

## Workflow & Command Execution

1. Create a JSON file in the folder `data/characters/<character_id>.json`.
2. Run the Python script in the terminal:

```bash
python .agents/skills/lpcg-builder/scripts/build_lpc_character.py --config data/characters/<character_id>.json
```

The Python script invokes the Rust CLI tool `lpcg-build` to composite the character PNG from various layers.

## JSON Schema for Character Definitions

Each character JSON must conform to the following format:

```json
{
  "character_id": "<string>",
  "assets_dir": "localtools/lpc-spritesheets",
  "output_path": "assets/sprites/<character_id>/<character_id>_sheet.png",
  "layers": ["<layer_path_1>", "<layer_path_2>"]
}
```

## Layer Array Rules (From Bottom to Top)

Layers must be specified in the correct order so that clothing and hair overlay the body properly:

1. shadow
2. body
3. head / face (head / face / eyes)
4. legs / feet (pants / shoes)
5. torso (shirt / armor)
6. hair / helmet (hair / helmet)
7. weapon / shield (weapons / shield)

## Layer Path Syntax & Wildcards

- Path Separator: Double colons (::), e.g., "body::bodies::female::fur_tan"
- Random Selection (_): "legs::pantaloons::_" selects a random pair of pants.
- Filtered Random Selection (_(filter)): "legs::pantaloons::_(light)" selects only light-colored pants.

## Critical Troubleshooting & Guidelines

- **Verify Layer Existence:** Before running the build command, always verify that the target PNG file exists inside the `localtools/lpc-spritesheets/` structure by replacing `::` with path separators (e.g., `body/bodies/male/light.png`). If the file is missing, the generator will fail or silently skip the layer.
- **Windows Console Encoding:** On Windows systems, `lpcg-build` output can contain UTF-8 checkmark symbols. The python script handles this gracefully by fallback encoding, but you must ensure the layers listed in the JSON match the actual filesystem casing and naming conventions.

## Execution Steps for the Agent

1. Create JSON: Create the configuration file under `data/characters/`.
2. Verify Files: Check that all layers correspond to actual files inside `localtools/lpc-spritesheets/`.
3. Execute Script: Run `python .agents/skills/lpcg-builder/scripts/build_lpc_character.py --config <path_to_json>`.
4. Verify Result: Ensure the Python script returns the status `[LPC-Builder Erfolg]`.

