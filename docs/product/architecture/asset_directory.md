---
id: ARC-ASSET-DIRECTORY
title: Asset Directory
type: architecture
status: approved
description: Architecture specification for Asset Directory.
tags: [architecture, subsystem, asset, directory]
---

# Open-Source Asset Directory (2D Graphics & Audio)

When searching and integrating new assets, the agent prioritizes the following indexes:

## 1. Graphics and Sprites

| ID | Source | License | Types | Formats | Access / Interface |
| --- | --- | --- | --- | --- | --- |
| `graphics_kenney` | Kenney Assets | CC0 1.0 | Sprites, UI, Tilesets | PNG, SVG, JSON | Direct ZIP / Git (kenney.nl/assets) |
| `graphics_oga_2d` | OpenGameArt 2D | CC0, CC-BY, GPL | Animations, Backgrounds | PNG, SVG, PSD, Aseprite | Search URL (opengameart.org/art-search-advanced) |
| `graphics_gameicons` | Game-Icons.net | CC-BY 3.0 | UI & Item Icons | SVG, PNG | GitHub Repo (github.com/game-icons/icons) |
| `graphics_lpc` | Liberated Pixel Cup | CC-BY-SA / GPLv3 | 4-Way Walk Cycles | PNG | Grid Sheets Universal LPC Character Generator |
| `graphics_itch_free` | Itch.io 2D Free | CC0, Custom Free | Parallax BGs, UI, VFX | PNG, GIF, Aseprite | Search URL (itch.io/game-assets/free/tag-2d) |
| `graphics_craftpix` | CraftPix Freebies | Custom Free | Scene Backgrounds, UI | PNG, PSD | Direct Download (craftpix.net/freebies/) |

## 2. Audio & Sound Effects

| ID | Source | License | Types | Formats | Access / Interface |
| --- | --- | --- | --- | --- | --- |
| `audio_freesound` | Freesound.org | CC0, CC-BY | SFX, Footsteps, Ambiance | WAV, OGG, MP3 | CLI Tool: [search_freesound.py](file:///c:/ieu/projects/pointAndClick/scripts/search_freesound.py) (REST API v2) |
| `audio_kenney` | Kenney Audio | CC0 1.0 | UI Clicks, SFX, Voice | WAV, OGG | Direct ZIP (kenney.nl/assets/category:Audio) |
| `audio_sonniss_gdc` | Sonniss GDC | Royalty-Free High-End Studio | SFX | WAV (24bit/96kHz) | Direct Torrent / Drive Archive |
| `audio_incompetech` | Incompetech | CC-BY 4.0 | Background Music (BGM) | MP3 | Search URL (incompetech.com/music/) |
| `audio_fma` | Free Music Archive | CC-BY, CC0 | Ambient Tracks, BGM | MP3, OGG | Search URL (freemusicarchive.org/search) |

## 3. Local Demo Game Sprites & Backgrounds (`demo_game/assets/`)

| ID | Relative Path (to `demo_game/assets/`) | Description | Frame Size | Animations / Properties |
| --- | --- | --- | --- | --- |
| `player_sprite` | `assets/sprites/player/player_sheet.png` | Player character (8 frames) | 96x128 px | Idle (0), Walk (1..7) |
| `player_manifest` | `assets/sprites/player/player.yaml` | Spritesheet manifest | N/A | Metadata & FPS Config |
| `wide_mountains_bg` | `assets/backgrounds/wide_mountains_bg.png` | Parallax background: mountains & sky | 1280x720 px | `repeat_x: true`, `scroll_factor_x: 0.2` |
| `wide_buildings_mid` | `assets/backgrounds/wide_buildings_mid.png` | Parallax midground: buildings / skyline | 2560x720 px | `scroll_factor_x: 0.6` |
| `wide_promenade_fg` | `assets/backgrounds/wide_promenade_fg.png` | Parallax gameplay: promenade & streetlamps | 3840x720 px | `scroll_factor_x: 1.0` |
