# Engineering Learnings & Retrospectives

This document collects architectural, workflow, and tooling learnings from completed tasks and task efficiency audits. It serves as a persistent knowledge base to avoid repeating pitfalls, refine guidelines, and guide future implementation phases.

---

## [TASK-162] Scene Designer Phase 1 Fixes & Visual Alignment
**Date:** 2026-10-06  
**Context:** Standalone PySide6 Scene Designer (`pacdesigner`), Y-axis inversion, zoom/pan navigation, project root management, and image resolution scaling.

### 1. Visual Geometry & Virtual Resolution Parity
- **Asset Resolution vs. Canvas World Space:**
  - Artwork in 2D point-and-click games is often authored at high resolutions (e.g., $2752 \times 1536$), whereas game logic, walkboxes, waypoints, and hotspot coordinates are authored against the virtual game resolution (e.g., $640 \times 360$ or $1280 \times 720$).
  - *Rule of thumb:* When rendering background or foreground layers in authoring tools or viewports, images must immediately be scaled to the virtual scene resolution (`scenery.world_bounds` or `game_config.yaml`) with smooth transformation (`Qt.TransformationMode.SmoothTransformation`). Never assume visual assets match geometric world units 1:1 natively.

### 2. Proactive Method Decomposition in Qt/UI Code
- **Branch and Statement Complexity Limits (Ruff `CDE-PYT`):**
  - Appending layer rendering, coordinate transformation, walkbox updates, and hotspot item updates inside a single monolithic method (`rebuild_scene_items()`) quickly breaches the 12-branch and 50-statement thresholds.
  - *Pattern:* Decompose UI rebuild routines upfront into small, focused private helper methods (e.g., `_load_background_layer()`, `_load_foreground_layer()`, `_update_walkbox_item()`, `_update_hotspot_items()`).

### 3. AST-First Tooling vs. Exploratory File Viewing
- **Preventing `view_file` Thrashing & Loop-Prevention Triggers:**
  - Repeatedly inspecting large source files just to verify method signatures, return types, or class names inflates orientation token cost and risks tripping anti-loop hooks.
  - *Best Practice:* Use `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py find <Symbol>` or `symbol <file> <Class>` to resolve internal dependencies in seconds rather than reading whole files.

### 4. PySide6 Testing & Headless Modals
- **Native File Dialogs in Tests:**
  - Native file/folder dialogs (`QFileDialog.getExistingDirectory`, `QFileDialog.getOpenFileName`) can stall test suites if triggered without mocking.
  - *Best Practice:* Always patch dialog methods via `monkeypatch.setattr(QFileDialog, "...", ...)` in unit tests.
- **Fixture Consistency:**
  - Ensure synthetic scenes created in tests define complete dimensions (`WorldBoundsModel(width=..., height=...)`) so coordinate transformations behave predictably across assertions.

---
