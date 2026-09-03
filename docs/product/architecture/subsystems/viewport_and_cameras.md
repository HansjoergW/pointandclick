---
id: ARC-VIEWPORT-AND-CAMERAS
title: Viewport And Cameras
type: architecture
status: approved
description: Architecture specification for Viewport And Cameras.
tags: [architecture, subsystem, viewport, and, cameras]
---

# Subsystem: Viewport, Virtual Resolution & Camera System

## 1. Überblick & Motivation

In modernen 2D Point-and-Click Adventures müssen Entwickler mit **unterschiedlichen Bildschirmauflösungen**, **Seitenverhältnissen** und **Szenengrößen** umgehen. Um pixel-perfekte Grafiken, konsistente UI-Größen und saubere Physik/Maus-Interaktionen zu garantieren, setzt das `pacframework` auf ein **Dreistufiges Koordinaten- und Projektionssystem**:

```mermaid
graph LR
    subgraph Physical["1. Physical Window Space"]
        Win[Hardware Screen / Window<br/>z. B. 1920x1080, 2560x1440]
    end
    
    subgraph Virtual["2. Virtual Screen Space (GUI)"]
        UI[Festes virtuelles Canvas<br/>z. B. 640x360 oder 1280x720<br/>Letterbox / Pillarbox]
    end
    
    subgraph World["3. World Coordinate Space (Scene)"]
        Scene[Szenen-Weltkoordinaten<br/>Kamera-Ausschnitt, Scrolling, Parallax<br/>z. B. 2000x360 Weltgröße]
    end

    Win -->|ViewportManager.window_to_virtual| UI
    UI -->|CameraController.screen_to_world| Scene
```

---

## 2. Das Drei-Ebenen-Koordinatensystem im Detail

### 1. Physischer Fensterraum (`Physical Window Space`)
* **Definition:** Die tatsächliche Pixelauflösung des OS-Fensters (z. B. 1920×1080 im Vollbild oder 800×600 im skalierten Fenster).
* **Problem:** Unterschiedliche Monitore haben unterschiedliche Aspect Ratios (16:9, 16:10, 21:9). Ein direktes Zeichnen würde Grafiken verzerren.
* **Lösung:** `ViewportManager` berechnet einen zentrierten Letterbox-/Pillarbox-Ausschnitt (`ViewportRect`), der das virtuelle Seitenverhältnis exakt bewahrt (schwarze Balken bei abweichendem Verhältnis).

### 2. Virtueller Bildschirmraum (`Virtual Screen Space` / GUI-Ebene)
* **Definition:** Das feste logische Koordinatensystem für die Darstellung von UI-Elementen (z. B. $640 \times 360$).
* **Verwendung:**
  - Menüleisten, Inventarbalken, Dialogboxen und Maus-Cursor.
  - Diese Elemente bleiben unabhängig von Kamerafahrten immer an festen Bildschirmpositionen.
  - Die Kamera für diesen Raum ist statisch: Ursprung $(0,0)$ ist immer unten links, $(W, H)$ oben rechts.

### 3. Szenen-Weltraum (`World Coordinate Space` / Gameplay-Ebene)
* **Definition:** Die unbegrenzte (bzw. durch `WorldBoundsModel` beschränkte) Spielwelt.
* **Verwendung:**
  - Spielerposition, NPC-Patrouillen, Hotspots, Walkbox-Polygone und Hintergrundgrafiken.
  - Eine Szene kann viel breiter oder höher sein als der Bildschirm (z. B. $2400 \times 360$ für horizontal scrollende Räume).
  - Der `CameraController` steuert, welches Rechteck der Spielwelt auf den virtuellen Bildschirm projiziert wird.

---

## 3. Mathematische Koordinatentransformation (Pipeline)

Wenn der Spieler mit der Maus auf den Bildschirm klickt, durchläuft das Ereignis folgende Rückrechnung:

```mermaid
sequenceDiagram
    autonumber
    actor Player as Spieler-Mausklick
    participant Win as Arcade Window (Physical: 1920x1080)
    participant VM as ViewportManager
    participant UI as Virtual Screen (640x360)
    participant Cam as CameraController
    participant World as World Space (2400x360)

    Player->>Win: on_mouse_press(px, py)
    Win->>VM: window_to_virtual(px, py, viewport_rect)
    VM-->>UI: vx, vy (Virtuelle GUI-Koordinaten)
    Note over UI: UI-Klickprüfung (z. B. Inventarslot getroffen?)
    alt Klick nicht von UI konsumiert
        UI->>Cam: unproject / screen_to_world(vx, vy)
        Cam-->>World: wx, wy (Welt-Koordinaten für Pfadfindung & Hotspots)
        Note over World: Hotspot-Trefferprüfung & Walk-To Ausführung
    end
```

### Formeln:
1. **Window zu Virtual:**
   $$vx = \frac{px - \text{offset\_x}}{\text{scale}}, \quad vy = \frac{py - \text{offset\_y}}{\text{scale}}$$
2. **Virtual zu World:**
   $$wx = vx + (\text{cam\_center\_x} - \frac{\text{viewport\_w}}{2 \cdot \text{zoom}}), \quad wy = vy + (\text{cam\_center\_y} - \frac{\text{viewport\_h}}{2 \cdot \text{zoom}})$$

---

## 4. Kamera-Tracking, Zoom & Begrenzung (`CameraController`)

Der `CameraController` berechnet pro Frame (`update(dt)`) die optimale Kameraposition:

```text
┌────────────────────────────────────────────────────────────────────────┐
│ World Bounds (z. B. 2400 x 360)                                        │
│                                                                        │
│                    ┌──────────────────────┐                            │
│                    │ Camera Viewport      │                            │
│                    │ (640 x 360)          │                            │
│                    │       ┌──────────┐   │                            │
│                    │       │ Deadzone │   │                            │
│                    │       │    ★     │   │                            │
│                    │       │ (Player) │   │                            │
│                    │       └──────────┘   │                            │
│                    │                      │                            │
│                    └──────────────────────┘                            │
│                                                                        │
└────────────────────────────────────────────────────────────────────────┘
```

### Kernfunktionen:
1. **Smooth Lerp Tracking (Weiche Verfolgung):**
   - Die Kamera springt nicht abrupt zum Ziel, sondern folgt per linearer Interpolation:
     $$\text{pos} = \text{pos} + (\text{target} - \text{pos}) \cdot (1 - e^{-\text{speed} \cdot dt})$$
2. **Deadzone-Handling:**
   - Bewegungen des Spielers innerhalb der Deadzone-Box lösen kein Kameraschieben aus. Erst beim Verlassen der Deadzone wird die Kamera sanft nachgeführt.
3. **World Clamping (Schrankenprüfung):**
   - Die Kamera kann niemals über den Rand der Szene hinausschauen (keine schwarzen Ränder an den Szenenkanten):
     $$\text{cam\_min\_x} = \frac{\text{viewport\_w}}{2 \cdot \text{zoom}}, \quad \text{cam\_max\_x} = \text{world\_w} - \frac{\text{viewport\_w}}{2 \cdot \text{zoom}}$$
4. **Dynamischer Zoom (Cutscenes & Fokus):**
   - Weiches Ein- und Auszoomen per `set_zoom_target(zoom, duration)` mit automatischer Anpassung der Clamping-Grenzen.
5. **Pixel-Snapping:**
   - Bei Pixelart-Spielen rundet der Controller finale Koordinaten auf ganze Integer ab, um Subpixel-Jitter und Texturverzerrungen zu verhindern.

---

## 5. Parallax-Scrolling & Tiefenwirkung

In mehrschichtigen Szenen (`SceneryLayerModel`) wird der Kamera-Offset mit einem `parallax_factor` multipliziert:

```mermaid
graph TD
    CamPos[CameraController: Cam X = 500] --> BG[Hintergrund / Berge: parallax = 0.2<br/>Layer Scroll = 100px]
    CamPos --> Mid[Mittelebene / Raum: parallax = 1.0<br/>Layer Scroll = 500px (1:1)]
    CamPos --> FG[Vordergrund / Säulen: parallax = 1.4<br/>Layer Scroll = 700px (Schneller)]
```

* **Faktor $< 1.0$ (Hintergrund):** Bewegt sich langsamer als die Kamera (erzeugt Distanz/Tiefe).
* **Faktor $= 1.0$ (Hauptebene):** 1:1 Bewegung mit der Spielfläche.
* **Faktor $> 1.0$ (Vordergrund):** Bewegt sich schneller als die Kamera (Objekte nah am Betrachter).

---

## 6. Schichten-Zuordnung der Komponenten

| Schicht | Modul | Klasse | Verantwortung |
| :--- | :--- | :--- | :--- |
| **Core** | `core/config/resolution.py` | `ResolutionConfig` | Pydantic-Konfiguration für Standardauflösungen & Skalierungsmodi. |
| **Presentation** | `presentation/camera_controller.py` | `CameraController` | Berechnung von Kamera-Mittelpunkt, Zoom, Lerp, Deadzones & Bounds. |
| **Presentation** | `presentation/viewport.py` | `ViewportManager`, `ViewportRect` | Mathematische Letterbox-/Pillarbox-Berechnung & Fenster-Projektion. |
| **Presentation** | `presentation/views/gameplay_view.py` | `PACGameplayView` | Orchestriert 2D Arcade-Kameras (World-Camera vs. UI-Camera) & Event-Dispatching. |
