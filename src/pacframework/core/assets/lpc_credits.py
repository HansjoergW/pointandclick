"""Per-character Universal LPC attribution credits resolver and exporter."""

from __future__ import annotations

import csv
import logging
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

logger = logging.getLogger(__name__)

LPC_CREDITS_CSV_FIELDNAMES: tuple[str, ...] = ("filename", "notes", "authors", "licenses", "urls")


@dataclass(frozen=True, kw_only=True)
class LpcCreditEntry:
    """Single attribution row parsed from an upstream Universal LPC ``CREDITS.csv``."""

    filename: str
    notes: str
    authors: str
    licenses: str
    urls: str


@dataclass(frozen=True, kw_only=True)
class LpcCreditsResolution:
    """Resolved attributions and unmatched layer paths for an LPC character."""

    matched_entries: tuple[LpcCreditEntry, ...]
    unmatched_layers: tuple[str, ...]


@dataclass(frozen=True, kw_only=True)
class LpcCreditsExportResult:
    """Result returned by ``export_lpc_character_credits``."""

    csv_path: Path | None
    txt_path: Path | None
    matched_count: int
    unmatched_layers: tuple[str, ...]
    skipped_reason: str | None = None


def _normalize_posix_path(*, raw_path: str) -> str:
    """Normalize separators to POSIX ``/`` and strip empty/leading/trailing segments."""
    cleaned = raw_path.strip().replace("::", "/").replace("\\", "/")
    parts = [part for part in cleaned.split("/") if part]
    return "/".join(parts)


def normalize_lpc_layer_path(*, layer_path: str) -> str:
    """Normalize an LPC ``::`` or filesystem layer path to a POSIX ``.png`` relative path.

    Args:
        layer_path: Raw layer identifier (e.g. ``body::bodies::male::light``).

    Returns:
        Normalized POSIX relative path ending with ``.png`` (or empty string if blank).
    """
    normalized = _normalize_posix_path(raw_path=layer_path)
    if not normalized:
        return ""
    if not normalized.lower().endswith(".png"):
        return f"{normalized}.png"
    return normalized


def load_lpc_credits_index(*, credits_csv_path: Path) -> dict[str, LpcCreditEntry]:
    """Load and index attribution rows from an upstream LPC ``CREDITS.csv`` file.

    Args:
        credits_csv_path: Path to ``CREDITS.csv`` inside the LPC assets directory.

    Returns:
        Mapping from normalized POSIX path keys to ``LpcCreditEntry`` instances.

    Raises:
        ValueError: If ``CREDITS.csv`` is missing, empty, lacks required headers, or has no rows.
    """
    if not credits_csv_path.is_file() or credits_csv_path.stat().st_size == 0:
        raise ValueError(f"CREDITS.csv not found or empty: {credits_csv_path}")

    index: dict[str, LpcCreditEntry] = {}
    with credits_csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(f=handle)
        fieldnames = reader.fieldnames or []
        if "filename" not in fieldnames or "authors" not in fieldnames:
            raise ValueError(f"CREDITS.csv missing required headers ('filename', 'authors'): {credits_csv_path}")

        for row in reader:
            raw_filename = (row.get("filename") or "").strip()
            normalized_key = _normalize_posix_path(raw_path=raw_filename)
            if not normalized_key:
                continue
            index[normalized_key] = LpcCreditEntry(
                filename=normalized_key,
                notes=(row.get("notes") or "").strip(),
                authors=(row.get("authors") or "").strip(),
                licenses=(row.get("licenses") or "").strip(),
                urls=(row.get("urls") or "").strip(),
            )

    if not index:
        raise ValueError(f"CREDITS.csv contains no valid attribution rows: {credits_csv_path}")
    return index


def _candidate_credit_keys(*, normalized_layer: str) -> list[str]:
    """Build ordered lookup keys from exact ``.png`` path down to top-level folder prefix."""
    candidates: list[str] = [normalized_layer]
    stem_path = normalized_layer[:-4] if normalized_layer.lower().endswith(".png") else normalized_layer
    if stem_path != normalized_layer:
        candidates.append(stem_path)

    parts = stem_path.split("/")
    for depth in range(len(parts) - 1, 0, -1):
        candidates.append("/".join(parts[:depth]))
    return candidates


def resolve_lpc_credits(
    *,
    layers: Sequence[str],
    credits_index: Mapping[str, LpcCreditEntry],
) -> LpcCreditsResolution:
    """Match ordered LPC layer paths against a loaded ``CREDITS.csv`` index.

    Matching checks exact normalized ``.png`` path first, then path without ``.png``,
    and finally parent folder prefixes from most specific to least specific.
    Matched entries are deduplicated while preserving order of first match.

    Args:
        layers: Ordered LPC layer identifiers (``::`` or ``/`` separated).
        credits_index: Mapping returned by ``load_lpc_credits_index``.

    Returns:
        ``LpcCreditsResolution`` containing deduplicated matched entries and unmatched layers.
    """
    matched: list[LpcCreditEntry] = []
    seen_filenames: set[str] = set()
    unmatched: list[str] = []
    seen_unmatched: set[str] = set()

    for raw_layer in layers:
        normalized = normalize_lpc_layer_path(layer_path=raw_layer)
        if not normalized:
            continue

        entry: LpcCreditEntry | None = None
        for candidate in _candidate_credit_keys(normalized_layer=normalized):
            if candidate in credits_index:
                entry = credits_index[candidate]
                break

        if entry is not None:
            if entry.filename not in seen_filenames:
                seen_filenames.add(entry.filename)
                matched.append(entry)
        elif normalized not in seen_unmatched:
            seen_unmatched.add(normalized)
            unmatched.append(normalized)

    return LpcCreditsResolution(
        matched_entries=tuple(matched),
        unmatched_layers=tuple(unmatched),
    )


def format_lpc_credits_txt(*, character_id: str, resolution: LpcCreditsResolution) -> str:
    """Format a human-readable attribution summary for an LPC character.

    Args:
        character_id: Character identifier used in the report header.
        resolution: Resolved matched attributions and any unmatched layers.

    Returns:
        LF-terminated attribution text ready for writing to ``<character_id>_credits.txt``.
    """
    header = f"LPC Credits for {character_id}"
    lines: list[str] = [header, "=" * len(header), ""]

    if resolution.matched_entries:
        for entry in resolution.matched_entries:
            lines.append(f"- {entry.filename}")
            lines.append(f"  Authors: {entry.authors}")
            if entry.licenses:
                lines.append(f"  Licenses: {entry.licenses}")
            if entry.urls:
                lines.append(f"  URLs: {entry.urls}")
            if entry.notes:
                lines.append(f"  Notes: {entry.notes}")
    else:
        lines.append("No matching attributions found in CREDITS.csv.")

    if resolution.unmatched_layers:
        lines.append("")
        lines.append("Unmatched Layers:")
        for layer in resolution.unmatched_layers:
            lines.append(f"- {layer}")

    return "\n".join(lines) + "\n"


def export_lpc_character_credits(
    *,
    character_id: str,
    assets_dir: Path,
    layers: Sequence[str],
    output_dir: Path,
) -> LpcCreditsExportResult:
    """Resolve and write ``<character_id>_credits.csv`` and ``<character_id>_credits.txt``.

    If ``<assets_dir>/CREDITS.csv`` is missing or invalid, logs a warning and returns
    a skipped result without raising so spritesheet generation can still complete.

    Args:
        character_id: Character identifier for output filenames and report header.
        assets_dir: Root LPC spritesheets directory containing ``CREDITS.csv``.
        layers: Ordered LPC layer paths used to composite the character.
        output_dir: Target directory where credit files are written.

    Returns:
        ``LpcCreditsExportResult`` detailing written paths, match count, and warnings.
    """
    credits_csv_source = assets_dir / "CREDITS.csv"
    try:
        credits_index = load_lpc_credits_index(credits_csv_path=credits_csv_source)
    except (OSError, ValueError, csv.Error) as exc:
        reason = f"Skipping per-character LPC credits export: {exc}"
        logger.warning(reason)
        return LpcCreditsExportResult(
            csv_path=None,
            txt_path=None,
            matched_count=0,
            unmatched_layers=(),
            skipped_reason=reason,
        )

    resolution = resolve_lpc_credits(layers=layers, credits_index=credits_index)
    if resolution.unmatched_layers:
        logger.warning(
            "Unmatched LPC layers in CREDITS.csv for %s: %s",
            character_id,
            ", ".join(resolution.unmatched_layers),
        )

    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / f"{character_id}_credits.csv"
    txt_path = output_dir / f"{character_id}_credits.txt"

    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(f=handle, fieldnames=LPC_CREDITS_CSV_FIELDNAMES, lineterminator="\n")
        writer.writeheader()
        for entry in resolution.matched_entries:
            writer.writerow(
                rowdict={
                    "filename": entry.filename,
                    "notes": entry.notes,
                    "authors": entry.authors,
                    "licenses": entry.licenses,
                    "urls": entry.urls,
                }
            )

    txt_content = format_lpc_credits_txt(character_id=character_id, resolution=resolution)
    txt_path.write_text(data=txt_content, encoding="utf-8", newline="\n")

    return LpcCreditsExportResult(
        csv_path=csv_path,
        txt_path=txt_path,
        matched_count=len(resolution.matched_entries),
        unmatched_layers=resolution.unmatched_layers,
        skipped_reason=None,
    )
