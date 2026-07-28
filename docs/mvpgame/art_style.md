# Art Style & Asset Guidelines

This document defines the visual style, camera perspective, camera setup, and generative AI prompt templates to establish and maintain a consistent visual standard for the Point & Click Adventure Game.

---

## 1. Core Visual Style: Victorian Cyber-Noir / Steampunk Pixel Art

To establish a moody, classic atmosphere, the game is set in an **alternative late Victorian era (approx. 1890s)**, fusing classic gothic steampunk with cyber-noir elements.

### Era & Setting Specification
- **Era:** Alternative 1890s. Heavy industrial revolution driven by high-pressure steam, clockwork automation, and early, experimental "arc-electric" technology.
- **Thematic Elements:** Cobblestone streets, dark brick alleyways, visible brass and copper piping running along external building walls, thick coal smoke/smog, glowing gaslights, and humming glass vacuum tubes or glowing blue electric arcs.
- **Atmosphere:** A dark, damp, fog-choked London-style metropolis at night. Rain-slicked cobblestones reflecting flickering copper gaslamps and early electric shop signs.

### Art Style Constraints
- **Target Resolution:** `640 x 360` pixels. Assets must be generated or downscaled to fit this exact 16:9 viewport.
- **Color Palette:** Dominated by deep, cold tones (charcoal greys, deep Prussian blues, dark copper/rust shadows) accented by warm gaslight gold, flickering amber, and cold arc-electric blue/cyan highlights.
- **Pixel Scale:** 1x (no double-scaling of source artwork).

---

## 2. Viewpoint, Perspective & Character Scaling

### Camera Setup & Viewpoint
- **Perspective:** Flat, orthographic side-view (2.5D layered depth). 
- **Layers:** 
  1. **Far Background:** Distant smoking chimneys, Gothic spires, foggy night sky, large full moon.
  2. **Playable Midground:** Cobblestone streets, brick storefronts, gaslamps, interactive hotspots, walkboxes.
  3. **Foreground Parallax Overlay:** Silhouetted objects (e.g., iron railings, dangling copper pipes, signposts) passing close to the screen.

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
> `"A retro pixel art background scene for a side-scrolling adventure game. Alternating Victorian steampunk and cyber-noir city street at night. Wet cobblestones reflecting glowing gaslamps and blue vacuum-tube electrical signs. Dark brick buildings with exterior brass pipes, copper valves, and venting steam. A dark foggy alleyway on the side with a sign saying 'TAVERNE'. High-fidelity pixel art, 640x360 aspect ratio, limited color palette, deep Prussian blues, charcoal greys, and copper shadows, accented by warm gaslight gold and electric blue. Clean lines, flat 2D projection, side view."`

### 3.2 Directional Player Character Sprites

> [!WARNING]
> **Generative AI Exception:** Do NOT use generative AI (such as text-to-image generators) to create player character walking animations or spritesheets. Image generators are currently unable to maintain the frame-by-frame structural consistency, limb positions, clothing details, and orientation requirements necessary for animation sheets. Character spritesheets must always be sourced from hand-drawn open-source pixel art resources (such as LPC - Liberated Pixel Cup) or drawn manually.

### 3.3 Inventory Icons

> **Prompt Template:**
> `"A retro pixel art game icon of an ornate, heavy brass Victorian clockwork key, isolated on a solid dark grey square background. Retro 16-bit game asset, pixel art style, highlights and shadows, clean outlines, gold and brass colors, 32x32 pixel representation."`

---

## 4. Verification Checklists

### Background Graphics Integration
- [ ] Aspect ratio is exactly 16:9 (`640x360`).
- [ ] Saved as a lossless 24-bit PNG with transparency for overlay/foreground layers.
- [ ] Fits the Victorian cyber-noir palette (Prussian blues, charcoal, copper, gold/amber light).

### Sprites & Walk Animation
- [ ] Character walks to left and right with correct frame cycles.
- [ ] Masked transparent backgrounds are clean.
- [ ] Scaled properly based on the walkbox Y coordinates.
