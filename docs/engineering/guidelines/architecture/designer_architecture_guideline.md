"""Guidelines and architectural invariants for the Standalone Scene Designer (pacdesigner)."""

# Rule: DES-ARC-001 (Layer & Package Isolation)
# Type: Test
# Description: The pacdesigner package must remain strictly isolated from pacframework.
# pacframework and demo_game must NEVER import any symbol from pacdesigner.
# pacdesigner may import from pacframework (schema models, data structures) but never vice versa.

# Rule: DES-ARC-002 (Decoupled State / DocumentContext Pattern)
# Type: Test
# Description: Qt widgets and GraphicsItems must not mutate scene data directly.
# They must dispatch intentions / signals to DocumentContext, which performs mutations
# and broadcasts change signals to subscribers.

# Rule: DES-ARC-003 (Flow Coordinates Persistence)
# Type: Test
# Description: All 2D coordinate pairs persisted to scene YAML by pacdesigner
# must strictly follow the flow sequence format `[<x>, <y>]` (or `- [<x>, <y>]`).
