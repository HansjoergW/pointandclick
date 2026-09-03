---
id: PRD-LAYOUT
title: Layout
type: prd
status: approved
description: Product design and feature specification for Layout.
tags: [product, feature, design, layout]
---

# Game Screen & UI Layout Specification

This document defines the resolution, layout boundaries, and overlay behavior for the Point & Click Adventure Engine.

---

## 1. Screen Resolution & Coordinates

* **Target Resolution:** `640 x 360` pixels (16:9 Aspect Ratio)
* **Coordinate System:** Arcade default (Origin `(0, 0)` at bottom-left, `X` increases rightwards, `Y` increases upwards to `360`).

---

## 2. UI Layout Specifications

| UI Component | Y Bounds (px) | Height (px) | Visibility / Trigger | Content / Options |
| --- | --- | --- | --- | --- |
| **Top Menu Bar** | `Y: 325 .. 360` | `35 px` | Hover at top (`Y >= 345`) | Buttons: `Load`, `Save`, `Quit`, `About` |
| **Main Viewport** | `Y: 0 .. 360` | `360 px` | Always Active | Scene Background/Foreground, Walkbox, Hotspots |
| **Bottom Inventory Bar** | `Y: 0 .. 45` | `45 px` | Hover at bottom (`Y <= 15`) | Label: `INVENTAR:`, Item Slots (Width: 90px) |
| **Dialogue Textbox UI** | `Y: 10 .. 100` | `90 px` | Story/NPC Action Triggered | Speaker Tag, Dialogue Text, Advance Hint |

---

## 3. UI Visual Layout Mockup (SVG Diagram)

<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360" width="640" height="360">
  <!-- Background Screen -->
  <rect x="0" y="0" width="640" height="360" fill="#141822" stroke="#444" stroke-width="2"/>
  <!-- Scene Viewport Area -->
  <rect x="0" y="0" width="640" height="360" fill="#1b2230"/>
  <text x="320" y="170" fill="#4a5568" font-family="sans-serif" font-size="18" text-anchor="middle">SCENE VIEWPORT (640x360)</text>
  <!-- Walkbox Mockup Outline -->
  <polygon points="60,280 580,280 580,180 60,180" fill="none" stroke="#32cd32" stroke-width="1.5" stroke-dasharray="4"/>
  <text x="320" y="235" fill="#32cd32" font-family="sans-serif" font-size="12" text-anchor="middle">WALKBOX AREA</text>
  <!-- Top Menu Bar (Hover Top) -->
  <g id="top-menu">
    <rect x="0" y="0" width="640" height="35" fill="#141822" fill-opacity="0.9" stroke="#505a6e" stroke-width="1"/>
    <rect x="15" y="5" width="70" height="25" fill="none" stroke="#505a6e" rx="3"/>
    <text x="50" y="21" fill="#e0e0e0" font-family="sans-serif" font-size="11" text-anchor="middle">Load</text>
    <rect x="95" y="5" width="70" height="25" fill="none" stroke="#505a6e" rx="3"/>
    <text x="130" y="21" fill="#e0e0e0" font-family="sans-serif" font-size="11" text-anchor="middle">Save</text>
    <rect x="175" y="5" width="70" height="25" fill="none" stroke="#505a6e" rx="3"/>
    <text x="210" y="21" fill="#e0e0e0" font-family="sans-serif" font-size="11" text-anchor="middle">Quit</text>
    <rect x="255" y="5" width="70" height="25" fill="none" stroke="#505a6e" rx="3"/>
    <text x="290" y="21" fill="#e0e0e0" font-family="sans-serif" font-size="11" text-anchor="middle">About</text>
    <text x="625" y="22" fill="#a0aec0" font-family="sans-serif" font-size="10" text-anchor="end">[ Top Menu (Y >= 345) ]</text>
  </g>
  <!-- Dialogue Box Overlay -->
  <g id="dialog-box">
    <rect x="10" y="260" width="620" height="90" fill="#141822" fill-opacity="0.9" stroke="#dcb450" stroke-width="2" rx="4"/>
    <text x="25" y="280" fill="#ffd700" font-family="sans-serif" font-size="12" font-weight="bold">【 Alter Mann 】</text>
    <text x="25" y="302" fill="#f0f0f0" font-family="sans-serif" font-size="11">Guten Tag, Abenteurer! Suche nach dem Schlüssel in der dunklen Gasse...</text>
    <text x="615" y="338" fill="#a0a0a0" font-family="sans-serif" font-size="9" text-anchor="end">[ Klick / LEERTASTE ]</text>
  </g>
  <!-- Bottom Inventory Bar (Hover Bottom) -->
  <g id="bottom-inventory">
    <rect x="0" y="315" width="640" height="45" fill="#141822" fill-opacity="0.9" stroke="#505a6e" stroke-width="1"/>
    <text x="15" y="342" fill="#b4bec8" font-family="sans-serif" font-size="10" font-weight="bold">INVENTAR:</text>
    <!-- Item Slot 1 -->
    <rect x="90" y="320" width="90" height="35" fill="#283040" stroke="#ffd700" stroke-width="1.5" rx="3"/>
    <text x="135" y="341" fill="#ffe178" font-family="sans-serif" font-size="10" font-weight="bold" text-anchor="middle">Schlüssel</text>
    <!-- Item Slot 2 -->
    <rect x="190" y="320" width="90" height="35" fill="#283040" stroke="#5a6478" stroke-width="1" rx="3"/>
    <text x="235" y="341" fill="#e0e0e0" font-family="sans-serif" font-size="10" text-anchor="middle">Kleine Lampe</text>
    <text x="625" y="342" fill="#a0aec0" font-family="sans-serif" font-size="10" text-anchor="end">[ Inventory (Y <= 15) ]</text>
  </g>
</svg>

---

## 4. Scaled Scene Geometries (800x600 -> 640x360)

To transition from `800x600` to `640x360`:
* Horizontal Coordinates ($X$): Scaled by `0.8` ($640 / 800$)
* Vertical Coordinates ($Y$): Scaled by `0.6` ($360 / 600$)
