"""Generate placeholder/showcase parallax background layers for wide scenes."""

from pathlib import Path
from PIL import Image, ImageDraw

def generate_assets():
    bg_dir = Path("assets/backgrounds")
    bg_dir.mkdir(parents=True, exist_ok=True)

    # 1. Distant Mountain Ridge & Night Sky (1280x720) - for repeat_x tiling
    img_mountains = Image.new("RGBA", (1280, 720), (15, 20, 35, 255))
    draw = ImageDraw.Draw(img_mountains)

    # Sky gradient
    for y in range(400):
        r = int(15 + (40 - 15) * (y / 400))
        g = int(20 + (50 - 20) * (y / 400))
        b = int(35 + (80 - 35) * (y / 400))
        draw.line([(0, y), (1280, y)], fill=(r, g, b, 255))

    # Mountains layer 1
    mountains_points_1 = [
        (0, 450), (200, 250), (450, 420), (700, 220), (950, 380),
        (1200, 260), (1280, 340), (1280, 720), (0, 720)
    ]
    draw.polygon(mountains_points_1, fill=(28, 38, 58, 255))

    # Mountains layer 2
    mountains_points_2 = [
        (0, 520), (150, 380), (380, 490), (600, 340), (850, 460),
        (1100, 360), (1280, 440), (1280, 720), (0, 720)
    ]
    draw.polygon(mountains_points_2, fill=(40, 55, 80, 255))

    out_mountains = bg_dir / "wide_mountains_bg.png"
    img_mountains.save(out_mountains)
    print(f"Saved {out_mountains}")

    # 2. Midground Skyline / Buildings (2560x720)
    img_buildings = Image.new("RGBA", (2560, 720), (0, 0, 0, 0))
    draw_b = ImageDraw.Draw(img_buildings)

    for i, x in enumerate(range(0, 2560, 160)):
        h = 220 + (i * 37) % 180
        w = 130 + (i * 23) % 40
        draw_b.rectangle([(x, 720 - h), (x + w, 720)], fill=(50, 60, 75, 255))
        if i % 2 == 0:
            draw_b.polygon(
                [(x - 10, 720 - h), (x + w // 2, 720 - h - 50), (x + w + 10, 720 - h)],
                fill=(45, 52, 65, 255)
            )
        for wx in range(x + 15, x + w - 15, 30):
            for wy in range(720 - h + 30, 650, 40):
                if (wx + wy) % 3 != 0:
                    draw_b.rectangle([(wx, wy), (wx + 15, wy + 20)], fill=(240, 210, 110, 200))

    out_buildings = bg_dir / "wide_buildings_mid.png"
    img_buildings.save(out_buildings)
    print(f"Saved {out_buildings}")

    # 3. Promenade Foreground & Ground (3840x720)
    img_street = Image.new("RGBA", (3840, 720), (0, 0, 0, 0))
    draw_s = ImageDraw.Draw(img_street)

    # Street ground
    draw_s.rectangle([(0, 600), (3840, 720)], fill=(60, 65, 70, 255))
    for x in range(0, 3840, 80):
        draw_s.line([(x, 600), (x, 720)], fill=(45, 48, 52, 255), width=2)
    for y in range(600, 720, 30):
        draw_s.line([(0, y), (3840, y)], fill=(45, 48, 52, 255), width=2)

    # Railing
    draw_s.line([(0, 610), (3840, 610)], fill=(120, 130, 140, 255), width=6)
    for rx in range(0, 3840, 60):
        draw_s.line([(rx, 610), (rx, 660)], fill=(100, 110, 120, 255), width=4)

    # Streetlamps
    for lx in range(200, 3840, 600):
        draw_s.line([(lx, 420), (lx, 660)], fill=(30, 30, 35, 255), width=8)
        draw_s.ellipse([(lx - 16, 400), (lx + 16, 432)], fill=(255, 240, 150, 230))

    out_street = bg_dir / "wide_promenade_fg.png"
    img_street.save(out_street)
    print(f"Saved {out_street}")

if __name__ == "__main__":
    generate_assets()
