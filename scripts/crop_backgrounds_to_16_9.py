from PIL import Image
from pathlib import Path

bg_dir = Path("assets/backgrounds")

for img_path in bg_dir.glob("*.png"):
    with Image.open(img_path) as img:
        w, h = img.size
        # Calculate 16:9 target height for current width
        target_h = int(w * (9 / 16)) # e.g. 1200 * 9 / 16 = 675
        if h > target_h:
            # Crop vertically centered or from bottom
            # For adventure games, keep bottom/ground area
            top = h - target_h
            bottom = h
            cropped = img.crop((0, top, w, bottom))
            cropped.save(img_path)
            print(f"Cropped {img_path.name} from ({w}x{h}) to ({w}x{target_h}) [16:9]")
