"""Pure suggestion provider for Hotspot action verbs and payload autocomplete."""

import re
from collections.abc import Iterable
from pathlib import Path

import yaml
from pydantic import ValidationError

from pacdesigner.state.document_context import DocumentContext
from pacdesigner.state.project_resolver import ProjectResolver
from pacframework.core.inventory.models import InventoryDatabaseModel

_AUDIO_EXTENSIONS: frozenset[str] = frozenset({".wav", ".ogg", ".mp3", ".flac"})
_INK_KNOT_PATTERN: re.Pattern[str] = re.compile(r"^\s*===\s*([A-Za-z_][A-Za-z0-9_]*)\s*=*")


class HotspotActionSuggestionProvider:
    """Builds verb and payload autocomplete suggestions from the active Scene and project."""

    STANDARD_VERBS: tuple[str, ...] = ("look", "use", "talk", "walk")
    CANONICAL_PREFIXES: tuple[str, ...] = ("ink:", "cutscene:", "change_scene:", "audio:")

    @staticmethod
    def build_verb_suggestions(*, context: DocumentContext, existing_verbs: Iterable[str]) -> list[str]:
        """Return unused standard verbs followed by unused `use_item_<id>` inventory verbs.

        Args:
            context: Active DocumentContext providing project root context.
            existing_verbs: Verb keys already present on the target Hotspot.

        Returns:
            Ordered list of suggested verb keys not already in `existing_verbs`.
        """
        existing = set(existing_verbs)
        suggestions: list[str] = [
            verb for verb in HotspotActionSuggestionProvider.STANDARD_VERBS if verb not in existing
        ]
        for item_id in HotspotActionSuggestionProvider._discover_item_ids(project_root=context.project_root):
            verb_key = f"use_item_{item_id}"
            if verb_key not in existing and verb_key not in suggestions:
                suggestions.append(verb_key)
        return suggestions

    @staticmethod
    def build_payload_suggestions(*, context: DocumentContext) -> list[str]:
        """Return payload completions for `cutscene:`, `change_scene:`, `audio:`, `ink:`, and prefixes.

        Args:
            context: Active DocumentContext providing scene, file path, and project root.

        Returns:
            Deduplicated list of payload completion strings.
        """
        suggestions: list[str] = list(HotspotActionSuggestionProvider.CANONICAL_PREFIXES)
        seen: set[str] = set(suggestions)

        def _append_unique(*, items: Iterable[str]) -> None:
            for item in items:
                if item not in seen:
                    seen.add(item)
                    suggestions.append(item)

        _append_unique(items=(f"cutscene:{cid}" for cid in sorted(context.scene.cutscenes.keys())))
        bundles = ProjectResolver.discover_scene_bundles(project_root=context.project_root)
        _append_unique(items=(f"change_scene:{bundle.scene_id}" for bundle in bundles))
        _append_unique(
            items=(
                f"audio:{rel_path}"
                for rel_path in HotspotActionSuggestionProvider._discover_audio_paths(context=context)
            )
        )
        _append_unique(
            items=(f"ink:{knot}" for knot in HotspotActionSuggestionProvider._discover_ink_knots(context=context))
        )
        return suggestions

    @staticmethod
    def _discover_item_ids(*, project_root: Path | None) -> list[str]:
        """Load sorted item IDs from the project's inventory database if present."""
        if project_root is None or not project_root.exists():
            return []
        candidates = [
            project_root / "assets" / "shared" / "data" / "items.yaml",
            project_root / "assets" / "shared" / "data" / "items.yml",
            project_root / "assets" / "shared" / "data" / "items.json",
            project_root / "assets" / "data" / "items.yaml",
            project_root / "assets" / "data" / "items.yml",
            project_root / "assets" / "data" / "items.json",
        ]
        for path in candidates:
            if not path.is_file():
                continue
            try:
                raw = yaml.safe_load(path.read_text(encoding="utf-8"))
                db = InventoryDatabaseModel.model_validate(raw)
            except (OSError, yaml.YAMLError, ValidationError):
                return []
            return sorted(item.id for item in db.items)
        return []

    @staticmethod
    def _discover_audio_paths(*, context: DocumentContext) -> list[str]:
        """Discover scene-local and shared audio relative paths."""
        found: set[str] = set()
        roots: list[tuple[Path, str]] = []
        if context.file_path is not None:
            roots.append((context.file_path.parent / "audio", "audio"))
        if context.project_root is not None:
            roots.append((context.project_root / "assets" / "shared" / "audio", "shared/audio"))
            roots.append((context.project_root / "assets" / "audio", "audio"))

        for directory, prefix in roots:
            if not directory.is_dir():
                continue
            for file_path in directory.rglob("*"):
                if file_path.is_file() and file_path.suffix.lower() in _AUDIO_EXTENSIONS:
                    rel = file_path.relative_to(directory).as_posix()
                    found.add(f"{prefix}/{rel}")
        return sorted(found)

    @staticmethod
    def _discover_ink_knots(*, context: DocumentContext) -> list[str]:
        """Discover Ink knot names from scene-local and shared `.ink` files."""
        ink_files: list[Path] = []
        if context.file_path is not None:
            local_ink = context.file_path.parent / "story.ink"
            if local_ink.is_file():
                ink_files.append(local_ink)
        if context.project_root is not None:
            for story_dir in (
                context.project_root / "assets" / "shared" / "story",
                context.project_root / "assets" / "story",
            ):
                if story_dir.is_dir():
                    ink_files.extend(sorted(story_dir.rglob("*.ink")))

        knots: set[str] = set()
        for ink_file in ink_files:
            try:
                content = ink_file.read_text(encoding="utf-8")
            except OSError:
                continue
            for line in content.splitlines():
                match = _INK_KNOT_PATTERN.match(line)
                if match is not None:
                    knots.add(match.group(1))
        return sorted(knots)
