# Art Style & Asset Guidelines

This document defines the visual style, camera perspective, camera setup, and generative AI prompt templates to establish and maintain a consistent visual standard for the Point & Click Adventure Game.

---

## 1. Core Visual Style: Retro Cyber-Noir Pixel Art

To establish a moody, classic atmosphere, the game uses a low-resolution but high-fidelity **Retro Cyber-Noir Pixel Art** style.

### Art Style Constraints
- **Target Resolution:** `640 x 360` pixels. Assets must be generated or downscaled to fit this exact 16:9 viewport.
- **Color Palette:** Dominated by cold dark tones (deep blues, charcoal greys, cyans) accented with vibrant neon lights (golden yellow, cyan, electric magenta).
- **Pixel Scale:** 1x (no double-scaling of source artwork).
- **Atmosphere:** Wet streets reflecting neon signs, misty alleyways, warm dim interior tavern lighting.

---

## 2. Viewpoint, Perspective & Character Scaling

### Camera Setup & Viewpoint
- **Perspective:** Flat, orthographic side-view (2.5D layered depth). 
- **Layers:** 
  1. **Far Background:** Distant buildings, night sky, moon.
  2. **Playable Midground:** Streets, doors, NPCs, walkboxes.
  3. **Foreground Parallax Overlay:** Silhouetted objects (e.g., street lamps, signposts) passing close to the screen.

### Walkboxes & Depth Scaling
To simulate three-dimensional depth within the 2D walkbox:
- **Horizon Line:** Set at $Y = 280$ (scaled coordinate).
- **Foreground Boundary:** Set at $Y = 180$.
- **Depth Scaling Formula:** The player character scales down dynamically by up to 30% as they move further back towards the horizon ($Y = 280$).
  $$\text{Scale}(Y) = 1.0 - 0.3 \times \frac{Y - 180}{280 - 180}$$

---

## 3. Image Generator Prompt Templates

These prompts are optimized for text-to-image systems (like DALL-E 3) to generate matching game assets.

### 3.1 Background Landscapes

> **Prompt Template:**
> `"A retro pixel art background scene for a side-scrolling adventure game. Cyber-noir city street, rain-slicked pavement reflecting glowing neon signs, wet asphalt. Dimly lit dark alleyway on the side, neon sign saying 'BAR'. High-fidelity pixel art, 640x360 aspect ratio, limited color palette, deep blues, cyans, and dark purple shadows, accented by warm gold and magenta neon lights. Clean lines, flat 2D projection, side view."`

### 3.2 Directional Player Character Sprites

> **Prompt Template:**
> `"A retro pixel art character sprite sheet of a noir detective wearing a trench coat and a fedora. Shown in flat 2D side profile view. Contains three walk-cycle frames facing left, and three walk-cycle frames facing right. Clean pixel art, solid black background for easy transparency masking, limited colors, retro game aesthetic, 8-bit game character."`

### 3.3 Inventory Icons

> **Prompt Template:**
> `"A retro pixel art game icon of a shiny brass key, isolated on a solid dark grey square background. Retro 16-bit game asset, pixel art style, highlights and shadows, clean outlines, gold and brass colors, 32x32 pixel representation."`

---

## 4. Verification Checklists

### Background Graphics Integration
- [ ] Aspect ratio is exactly 16:9 (`640x360`).
- [ ] Saved as a lossless 24-bit PNG with transparency for overlay/foreground layers.
- [ ] Fits the cyber-noir palette (blues, greys, neon highlights).

### Sprites & Walk Animation
- [ ] Character walks to left and right with correct frame cycles.
- [ ] Masked transparent backgrounds are clean.
- [ ] Scaled properly based on the walkbox Y coordinates.
