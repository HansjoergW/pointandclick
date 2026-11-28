"""Script to compile built-in Arcade character resources into a single CC0 player spritesheet and JSON manifest."""

import json
import os
from pathlib import Path
from PIL import Image
import arcade


def main() -> None:
    # Source path in arcade library resources
    arcade_path = Path(arcade.__file__).parent
    source_dir = (
        arcade_path
        / "resources"
        / "assets"
        / "images"
        / "animated_characters"
        / "female_person"
    )

    if not source_dir.exists():
        print(f"Error: Source directory '{source_dir}' not found.")
        return

    # Output paths
    output_dir = Path("assets") / "sprites" / "player"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_sheet = output_dir / "player_sheet.png"
    output_manifest = output_dir / "player.json"

    # Gather frame files
    # Frame 0: idle
    # Frame 1-8: walk0 to walk7
    frame_files = [source_dir / "femalePerson_idle.png"]
    for i in range(8):
        frame_files.append(source_dir / f"femalePerson_walk{i}.png")

    # Dimensions
    frame_width = 96
    frame_height = 128
    total_width = frame_width * len(frame_files)
    total_height = frame_height

    # Create sheet image
    sheet = Image.new("RGBA", (total_width, total_height))

    for idx, filepath in enumerate(frame_files):
        if not filepath.exists():
            print(f"Error: Frame file '{filepath}' missing.")
            return
        frame_img = Image.open(filepath).convert("RGBA")
        sheet.paste(frame_img, (idx * frame_width, 0))

    # Save spritesheet
    sheet.save(output_sheet)
    print(f"Spritesheet successfully compiled and saved to: {output_sheet}")

    # Write manifest conforming to sprite.schema.json
    manifest_data = {
        "sprite_id": "player",
        "image": "assets/sprites/player/player_sheet.png",
        "frame_size": {"width": frame_width, "height": frame_height},
        "animations": {
            "idle": {"frames": [0], "fps": 1.0, "loop": True},
            "walk": {"frames": [1, 2, 3, 4, 5, 6, 7, 8], "fps": 10.0, "loop": True},
        },
    }

    with open(output_manifest, "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest_data, f, indent=2)

    print(f"Manifest successfully written to: {output_manifest}")


if __name__ == "__main__":
    main()
