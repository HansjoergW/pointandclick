from PIL import Image

folder = "./demo_game/assets/sprites/ninja"

# 1. Bild laden
img = Image.open(f"{folder}/ninja_orig.png")

# 2. Exakte Zielgröße für 13 Spalten x 21 Zeilen à 64 px berechnen
target_width = 13 * 64   # 832 px
target_height = 21 * 64  # 1344 px

# 3. Mit Nearest-Neighbor herunterskalieren (kein Blur!)
resized_img = img.resize((target_width, target_height), Image.Resampling.NEAREST)

# 4. Speichern
resized_img.save(f"{folder}/ninja.png")
print(f"Erfolgreich skaliert auf: {resized_img.size} ({target_width}x{target_height} px)")
print("Jeder Frame ist nun exakt 64x64 Pixel groß.")