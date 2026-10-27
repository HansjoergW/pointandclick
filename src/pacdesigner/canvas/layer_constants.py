"""Z-order stacking layer constants for pacdesigner canvas viewport.

.. deprecated:: 0.2.0
    DEPRECATED: Legacy canvas architecture scheduled for decommissioning in favor of pacdesigner.canvaspane.
"""


class CanvasLayerZ:
    """Z-plane constants strictly enforcing the 5-layer canvas stacking architecture.

    Layers:
    - Layer 1 (Z=0.0): Background scenery pixmap.
    - Layer 2 (Z=100.0..999.0): Object Plane (static/animated drawings sorted by anchor Y).
    - Layer 3 (Z=1000.0): Foreground scenery pixmap (disabled by default on load).
    - Layer 4 (Z=2000.0): Passive Guide Lines (neutral, non-interactive, mouse hit-testing disabled).
    - Layer 5 (Z=3000.0): Edit Plane (interactive manipulation handles strictly for the single selected item).
    """

    BACKGROUND: float = 0.0
    OBJECT_BASE: float = 100.0
    OBJECT_MAX: float = 999.0
    FOREGROUND: float = 1000.0
    PASSIVE_GUIDES: float = 2000.0
    EDIT_PLANE: float = 3000.0
