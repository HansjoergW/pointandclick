"""Engine exceptions — Custom exception hierarchy for the Point & Click engine.

All engine-specific exceptions inherit from EngineError, providing
a consistent error handling pattern across the codebase.
"""


class EngineError(Exception):
    """Base exception for all engine errors."""


class SceneNotFoundError(EngineError):
    """Raised when a scene JSON file cannot be found or loaded."""

    def __init__(self, *, scene_id: str) -> None:
        self.scene_id = scene_id
        super().__init__(f"Scene not found: '{scene_id}'")


class HotspotError(EngineError):
    """Raised when a hotspot definition is invalid or missing."""

    def __init__(self, *, hotspot_id: str, message: str = "") -> None:
        self.hotspot_id = hotspot_id
        detail = f": {message}" if message else ""
        super().__init__(f"Hotspot error for '{hotspot_id}'{detail}")


class InkEvaluationError(EngineError):
    """Raised when an Ink knot evaluation fails."""

    def __init__(self, *, knot_name: str, message: str = "") -> None:
        self.knot_name = knot_name
        detail = f": {message}" if message else ""
        super().__init__(f"Ink evaluation error at knot '{knot_name}'{detail}")


class InventoryError(EngineError):
    """Raised when an inventory operation fails."""

    def __init__(self, *, item_id: str, message: str = "") -> None:
        self.item_id = item_id
        detail = f": {message}" if message else ""
        super().__init__(f"Inventory error for item '{item_id}'{detail}")


class AssetNotFoundError(EngineError):
    """Raised when a required asset file is missing."""

    def __init__(self, *, asset_path: str) -> None:
        self.asset_path = asset_path
        super().__init__(f"Asset not found: '{asset_path}'")


class InvalidAssetManifestError(EngineError):
    """Raised when a binary image or unsupported asset is passed where a YAML/JSON manifest is required."""

    def __init__(self, *, file_path: str, message: str = "") -> None:
        self.file_path = file_path
        detail = f": {message}" if message else ""
        super().__init__(f"Invalid asset manifest '{file_path}'{detail}")


class SchemaValidationError(EngineError):
    """Raised when a JSON file fails schema validation."""

    def __init__(self, *, file_path: str, message: str = "") -> None:
        self.file_path = file_path
        detail = f": {message}" if message else ""
        super().__init__(f"Schema validation failed for '{file_path}'{detail}")


class ActionNotAvailableError(EngineError):
    """Raised when an requested animation action is not available for a sprite."""

    def __init__(self, *, action: str, message: str = "") -> None:
        self.action = action
        detail = f": {message}" if message else ""
        super().__init__(f"Action '{action}' is not available{detail}")


class SaveGameError(EngineError):
    """Base exception for savegame operations."""

    def __init__(self, *, message: str = "") -> None:
        self.message = message
        super().__init__(f"Savegame error: {message}" if message else "Savegame error occurred")


class SaveGameCorruptedError(SaveGameError):
    """Raised when a savegame file is corrupted or fails schema validation."""

    def __init__(self, *, path: str, message: str = "") -> None:
        self.path = path
        detail = f": {message}" if message else ""
        super().__init__(message=f"Corrupted savegame '{path}'{detail}")


class SaveSlotNotFoundError(SaveGameError):
    """Raised when a requested save slot does not exist."""

    def __init__(self, *, slot_id: str) -> None:
        self.slot_id = slot_id
        super().__init__(message=f"Save slot '{slot_id}' not found")


class UIComponentNotFoundError(EngineError):
    """Raised when a required UI component is not registered in the UI manager."""

    def __init__(self, *, element_type_name: str) -> None:
        self.element_type_name = element_type_name
        super().__init__(f"Required UI component not registered in UI manager: '{element_type_name}'")
