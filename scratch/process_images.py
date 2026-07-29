import os
from pathlib import Path
from PIL import Image

def process_image(src_path: Path, dest_path: Path, target_size=(32, 32)):
    print(f"Processing {src_path} -> {dest_path}")
    if not src_path.exists():
        print(f"Error: {src_path} does not exist.")
        return

    # Open image
    img = Image.open(src_path).convert("RGBA")
    
    # Get background color from top-left pixel
    corner_pixel = img.getpixel((0, 0))
    print(f"Top-left corner pixel color (assumed background): {corner_pixel}")
    
    # We want to replace the green screen.
    # Green screen pixels typically have high green value, and low red/blue,
    # or they are very close to the corner pixel.
    # Let's do a robust chroma keying:
    # A pixel is background if it's close to the corner pixel,
    # OR if its green channel is extremely dominant.
    r_bg, g_bg, b_bg, a_bg = corner_pixel
    
    pixels = img.load()
    width, height = img.size
    
    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]
            
            # Distance from corner pixel
            dist = ((r - r_bg)**2 + (g - g_bg)**2 + (b - b_bg)**2)**0.5
            
            # Green screen check: g is much larger than r and b
            is_green_screen = (g > 100 and g > r * 1.3 and g > b * 1.3)
            
            if dist < 60 or is_green_screen:
                # Set to transparent
                pixels[x, y] = (r, g, b, 0)
                
    # Resize with high-quality resampling
    resized_img = img.resize(target_size, Image.Resampling.LANCZOS)
    
    # Ensure destination directory exists
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Save the result
    resized_img.save(dest_path, "PNG")
    print(f"Saved processed image to {dest_path}")

def main():
    root = Path(r"c:\ieu\projects\pointAndClick")
    src_dir = root / "data" / "pics_orig"
    dest_dir = root / "assets" / "data" / "inventory"
    
    process_image(src_dir / "key_rusty_green_bg.png", dest_dir / "key.png")
    process_image(src_dir / "key_silver_green_bg.png", dest_dir / "small_key.png")

if __name__ == "__main__":
    main()
