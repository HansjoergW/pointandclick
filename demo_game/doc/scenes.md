# Scene Layout & Asset Specifications

This document defines the layouts, walkboxes, interactive hotspots, graphic layers, and art composition blueprints for the three game scenes.

All SVG diagrams are drawn using the game's actual coordinate system (`640x360` resolution, where the origin `(0,0)` is at the bottom-left corner). Note that SVG native rendering uses `(0,0)` at the top-left, so vertical coordinates have been flipped in the SVG definitions ($Y_{\text{SVG}} = 360 - Y_{\text{Game}}$) to represent the scenes accurately.

---

## 1. Scene: room_street (Gasse zur Taverne)

### 1.1 Layers & Asset Breakdown
- **Far Background Layer (`street_bg.png`):** Distant brick buildings, misty skies, smoking chimneys, moon.
- **Midground (Playable Area):** Cobblestone road, wooden door, Old Man leaning against the wall, street lamp.
- **Foreground Parallax Overlay (`street_fg.png`):** Heavy silhouetted archway on the left side, leaking steam pipes.
- **Interactive Sprites:** 
  - Player Character (LPC-compatible `64x64` spritesheet, e.g., generated with `lpcg-builder`).
  - Old Man NPC (LPC-compatible base body/clothes).

### 1.2 Layout & Geometry Reference
- **Walkbox (Walkable Area):** `[[80, 30], [560, 30], [560, 120], [80, 120]]`
- **Hotspots:**
  - **Old Man (`old_man`):** Polygon `[[160, 60], [200, 60], [200, 150], [160, 150]]`
  - **Wooden Door (`door`):** Polygon `[[480, 90], [544, 90], [544, 210], [480, 210]]`
  - **Exit to Alley (`exit_to_alley`):** Polygon `[[0, 30], [40, 30], [40, 120], [0, 120]]`

### 1.3 Layout Overlay Diagram
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360" width="640" height="360">
  <rect width="640" height="360" fill="#1b2230"/>
  <!-- Walkbox -->
  <polygon points="80,330 560,330 560,240 80,240" fill="none" stroke="#32cd32" stroke-width="2" stroke-dasharray="4"/>
  <text x="320" y="280" fill="#32cd32" font-family="sans-serif" font-size="12" text-anchor="middle">WALKBOX (80,30 to 560,120)</text>
  <!-- Hotspot: Old Man -->
  <rect x="160" y="210" width="40" height="90" fill="none" stroke="#ffd700" stroke-width="1.5"/>
  <text x="180" y="200" fill="#ffd700" font-family="sans-serif" font-size="10" text-anchor="middle">old_man</text>
  <!-- Hotspot: Door -->
  <rect x="480" y="150" width="64" height="120" fill="none" stroke="#ff4500" stroke-width="1.5"/>
  <text x="512" y="140" fill="#ff4500" font-family="sans-serif" font-size="10" text-anchor="middle">door</text>
  <!-- Hotspot: Exit to Alley -->
  <rect x="0" y="240" width="40" height="90" fill="none" stroke="#00bfff" stroke-width="1.5"/>
  <text x="50" y="235" fill="#00bfff" font-family="sans-serif" font-size="10">exit_to_alley</text>
</svg>

### 1.4 Composition Blueprint & Artist Reference
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360" width="640" height="360">
  <rect width="640" height="360" fill="#141822" stroke="#444" stroke-width="2"/>
  <!-- Moon & Skyline -->
  <circle cx="550" cy="70" r="25" fill="#e0e0e0" opacity="0.8"/>
  <polygon points="400,240 450,120 480,240" fill="#2d3748"/>
  <polygon points="280,240 320,80 370,240" fill="#1a202c"/>
  <!-- Street & Tavern Building -->
  <rect x="400" y="140" width="240" height="220" fill="#2c3e50"/>
  <!-- Wooden Door (Interactive) -->
  <rect x="480" y="150" width="64" height="120" fill="#8b5a2b" stroke="#dcb450" stroke-width="2"/>
  <!-- Gaslamp -->
  <line x1="180" y1="210" x2="180" y2="150" stroke="#7f8c8d" stroke-width="4"/>
  <circle cx="180" cy="140" r="10" fill="#ffd700" opacity="0.9"/>
  <!-- Foreground Silhouetted Archway -->
  <path d="M 0,0 L 120,0 L 120,60 Q 60,80 0,120 Z" fill="#0f1219"/>
  <rect x="0" y="0" width="40" height="360" fill="#0f1219"/>
</svg>

### 1.5 Image Generator Prompt
> `"A retro pixel art background scene for a side-scrolling adventure game. Victorian cyber-noir brick street at night. A large tavern building on the right side with a dark wooden door and glowing copper electric lanterns. To the left, a dark foggy alleyway entrance. Heavy silhouetted stone archway in the immediate foreground framing the left side. High-fidelity pixel art, 640x360 resolution, deep Prussian blues, dark copper/rust shadows, and warm gaslight gold accents. Clean flat 2D side projection."`

---

## 2. Scene: room_alley (Dunkle Gasse)

### 2.1 Layers & Asset Breakdown
- **Far Background Layer (`alley_bg.png`):** Narrow towering brick walls on both sides, blocking the sky. Overhead copper wires and washing lines.
- **Midground (Playable Area):** Puddles, a dented metal trash can (interactive), fire escape ladder.
- **Foreground Parallax Overlay:** None.
- **Interactive Sprites:**
  - Player Character (LPC-compatible `64x64` spritesheet)
  - Key (hidden in the trash can).

### 2.2 Layout & Geometry Reference
- **Walkbox (Walkable Area):** `[[40, 30], [560, 30], [560, 120], [40, 120]]`
- **Hotspots:**
  - **Trash Can (`trash_can`):** Polygon `[[240, 48], [296, 48], [296, 120], [240, 120]]`
  - **Exit to Street (`exit_to_street`):** Polygon `[[560, 30], [600, 30], [600, 120], [560, 120]]`

### 2.3 Layout Overlay Diagram
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360" width="640" height="360">
  <rect width="640" height="360" fill="#1b2230"/>
  <!-- Walkbox -->
  <polygon points="40,330 560,330 560,240 40,240" fill="none" stroke="#32cd32" stroke-width="2" stroke-dasharray="4"/>
  <text x="300" y="280" fill="#32cd32" font-family="sans-serif" font-size="12" text-anchor="middle">WALKBOX (40,30 to 560,120)</text>
  <!-- Hotspot: Trash Can -->
  <rect x="240" y="240" width="56" height="72" fill="none" stroke="#ffd700" stroke-width="1.5"/>
  <text x="268" y="230" fill="#ffd700" font-family="sans-serif" font-size="10" text-anchor="middle">trash_can</text>
  <!-- Hotspot: Exit to Street -->
  <rect x="560" y="240" width="40" height="90" fill="none" stroke="#00bfff" stroke-width="1.5"/>
  <text x="540" y="235" fill="#00bfff" font-family="sans-serif" font-size="10" text-anchor="end">exit_to_street</text>
</svg>

### 2.4 Composition Blueprint & Artist Reference
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360" width="640" height="360">
  <rect width="640" height="360" fill="#141822" stroke="#444" stroke-width="2"/>
  <!-- Alley Walls -->
  <rect x="0" y="0" width="80" height="360" fill="#1e272e"/>
  <rect x="560" y="0" width="80" height="360" fill="#1e272e"/>
  <!-- Overhead Pipes & Wires -->
  <line x1="80" y1="50" x2="560" y2="80" stroke="#7f8c8d" stroke-width="2"/>
  <line x1="80" y1="70" x2="560" y2="100" stroke="#7f8c8d" stroke-width="1"/>
  <!-- Fire Escape (Left) -->
  <rect x="40" y="40" width="30" height="240" fill="none" stroke="#34495e" stroke-width="3"/>
  <line x1="40" y1="80" x2="70" y2="80" stroke="#34495e" stroke-width="2"/>
  <line x1="40" y1="120" x2="70" y2="120" stroke="#34495e" stroke-width="2"/>
  <line x1="40" y1="160" x2="70" y2="160" stroke="#34495e" stroke-width="2"/>
  <!-- Trash Can (Interactive) -->
  <rect x="240" y="240" width="56" height="72" fill="#7f8c8d" rx="5"/>
  <line x1="245" y1="245" x2="245" y2="305" stroke="#34495e" stroke-width="2"/>
  <line x1="255" y1="245" x2="255" y2="305" stroke="#34495e" stroke-width="2"/>
  <line x1="265" y1="245" x2="265" y2="305" stroke="#34495e" stroke-width="2"/>
  <line x1="275" y1="245" x2="275" y2="305" stroke="#34495e" stroke-width="2"/>
  <line x1="285" y1="245" x2="285" y2="305" stroke="#34495e" stroke-width="2"/>
  <!-- Steam Vent -->
  <path d="M 120,100 Q 150,80 180,100" fill="none" stroke="#ecf0f1" stroke-width="5" opacity="0.3"/>
</svg>

### 2.5 Image Generator Prompt
> `"A retro pixel art background scene of a dark, narrow Victorian alleyway at night. Towering brick buildings on both sides, steam venting from wall-mounted copper pipes, overhead electric wires cutting across the sky. A dented, metallic trash can stands near the center on wet, shining cobblestones. The right end opens up to a slightly brighter street. High-fidelity pixel art, 640x360 resolution, dark charcoal greys, Prussian blues, and copper hues, foggy and moody atmosphere, side-scrolling projection."`

---

## 3. Scene: room_inside (Taverne "Zum Zahnrad")

### 3.1 Layers & Asset Breakdown
- **Far Background Layer (`inside_bg.png`):** Tavern interior wall, wood paneling, shelves lined with glass bottles, glowing clockwork mechanisms behind the bar.
- **Midground (Playable Area):** Wooden floor, heavy bar counter (interactive/decorative), warm fireplace glowing on the right.
- **Foreground Parallax Overlay:** None.
- **Interactive Sprites:**
  - Player Character (LPC-compatible `64x64` spritesheet)

### 3.2 Layout & Geometry Reference
- **Walkbox (Walkable Area):** `[[40, 30], [600, 30], [600, 150], [40, 150]]`
- **Hotspots:**
  - **Exit to Street (`exit_to_street`):** Polygon `[[0, 60], [40, 60], [40, 150], [0, 150]]`

### 3.3 Layout Overlay Diagram
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360" width="640" height="360">
  <rect width="640" height="360" fill="#1b2230"/>
  <!-- Walkbox -->
  <polygon points="40,330 600,330 600,210 40,210" fill="none" stroke="#32cd32" stroke-width="2" stroke-dasharray="4"/>
  <text x="320" y="270" fill="#32cd32" font-family="sans-serif" font-size="12" text-anchor="middle">WALKBOX (40,30 to 600,150)</text>
  <!-- Hotspot: Exit to Street -->
  <rect x="0" y="210" width="40" height="90" fill="none" stroke="#00bfff" stroke-width="1.5"/>
  <text x="50" y="200" fill="#00bfff" font-family="sans-serif" font-size="10">exit_to_street</text>
</svg>

### 3.4 Composition Blueprint & Artist Reference
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360" width="640" height="360">
  <rect width="640" height="360" fill="#2c1e14" stroke="#444" stroke-width="2"/>
  <!-- Tavern Back Wall & Bottles -->
  <rect x="40" y="40" width="560" height="160" fill="#4a2e1b"/>
  <rect x="100" y="60" width="200" height="20" fill="#8b5a2b"/>
  <rect x="120" y="45" width="15" height="15" fill="#27ae60"/>
  <rect x="150" y="45" width="15" height="15" fill="#e67e22"/>
  <rect x="180" y="45" width="15" height="15" fill="#9b59b6"/>
  <!-- Bar Counter (Middle ground / Center-Left) -->
  <rect x="80" y="200" width="300" height="80" fill="#5c3a21" stroke="#dcb450" stroke-width="2"/>
  <text x="230" y="245" fill="#dcb450" font-family="sans-serif" font-size="12" text-anchor="middle">THEKE (Bar Counter)</text>
  <!-- Fireplace (Right Wall - Ambient Light Source) -->
  <rect x="520" y="140" width="80" height="140" fill="#1e272e"/>
  <path d="M 520,280 Q 560,220 600,280 Z" fill="#e67e22"/>
  <text x="560" y="130" fill="#e67e22" font-family="sans-serif" font-size="10" text-anchor="middle">Kamin</text>
  <!-- Exit Door Outline (Left) -->
  <rect x="0" y="210" width="40" height="90" fill="none" stroke="#7f8c8d" stroke-width="2"/>
</svg>

### 3.5 Image Generator Prompt
> `"A retro pixel art background scene of a cozy, dimly lit Victorian steampunk tavern interior. Dark wood paneled walls, a large fireplace on the right side casting a warm amber glow. A heavy wooden bar counter with brass trims on the left. In the background, shelves filled with colorful glass bottles and glowing, clockwork mechanical gears. High-fidelity pixel art, 640x360 resolution, limited palette of deep mahogany browns, warm copper, amber fireglow, and soft cyan highlight lines. Flat 2D side perspective."`
