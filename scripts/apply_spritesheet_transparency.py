"""Script to process player_sheet.png to make the solid background color transparent and optionally resize frames."""

from pathlib import Path
from PIL import Image

def main():
    sheet_path = Path("assets/sprites/player/player_sheet.png")
    if not sheet_path.exists():
        print("Error: player_sheet.png not found")
        return

    # Open image
    img = Image.open(sheet_path).convert("RGBA")
    
    # We want to make the background color transparent.
    # The background in the image is solid white (255, 255, 255) and black borders around grids.
    # Let's inspect the pixels and make background pixels transparent.
    # Specifically, the borders are black and the cell backgrounds inside the cells are white.
    # Let's find white and pure black grid border colors and replace them with transparent pixels.
    # The cell borders are black (0, 0, 0) and outside regions might be black/white.
    # We will make anything that is pure white (255, 255, 255) or pure black grid borders transparent.
    # To be safe, we can make pixels with color close to white or grid lines transparent.
    datas = img.getdata()
    
    new_data = []
    for item in datas:
        # Check if it is white background or black grid border
        # The detective character does not have pure white or pure black as skin/coat colors.
        # Let's check for pure white (255, 255, 255) or very light gray, or pure black (0, 0, 0)
        # grid lines.
        r, g, b, a = item
        if (r > 240 and g > 240 and b > 240) or (r == 0 and g == 0 and b == 0):
            new_data.append((0, 0, 0, 0)) # Make transparent
        else:
            new_data.append(item)
            
    img.putdata(new_data)
    img.save(sheet_path, "PNG")
    print("Successfully processed transparency for player_sheet.png")

if __name__ == "__main__":
    main()
