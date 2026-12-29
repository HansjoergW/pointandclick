"""Pure-Python Universal LPC spritesheet setup, verification, and example generation service."""

from __future__ import annotations

import csv
import logging
import shutil
import subprocess
import tempfile
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

import yaml
from PIL import Image

from paccli.commands.sprite import generate_lpc_manifest_dict
from pacframework.core.assets.lpc_credits import export_lpc_character_credits
from pacframework.rendering.animation.models import dump_sprite_manifest_yaml

logger = logging.getLogger(__name__)

DEFAULT_LPC_ASSETS_DIR = Path("localtools/lpc-spritesheets")
ULPC_REPO_URL = "https://github.com/sanderfrenken/Universal-LPC-Spritesheet-Character-Generator.git"
REQUIRED_CATEGORY_DIRS: tuple[str, ...] = ("body", "head", "torso", "legs", "hair")
UPSTREAM_LICENSE_FILES: tuple[str, ...] = ("CREDITS.csv", "LICENSE", "cc-by-sa-3_0.txt", "gpl-3_0.txt")
LPC_SHEET_SIZE: tuple[int, int] = (832, 1344)


@dataclass(frozen=True, kw_only=True)
class ExampleCharacterSpec:
    """Declarative specification for an initial example LPC character."""

    character_id: str
    layers: tuple[str, ...]


DEFAULT_EXAMPLE_CHARACTERS: tuple[ExampleCharacterSpec, ...] = (
    ExampleCharacterSpec(
        character_id="example_detective",
        layers=(
            "body::bodies::male::light",
            "head::heads::human::male::light",
            "eyes::human::adult::brown",
            "feet::shoes::male::brown",
            "legs::pants::male::charcoal",
            "torso::clothes::shortsleeve::shortsleeve::male::white",
            "torso::jacket::trench::male::dark_gray",
            "torso::waist::belt_leather::male",
            "hair::buzzcut::adult::black",
            "hat::formal::bowler::adult::black",
        ),
    ),
    ExampleCharacterSpec(
        character_id="example_elder",
        layers=(
            "body::bodies::male::light",
            "head::heads::human::male::light",
            "head::wrinkles::light",
            "eyes::human::adult::brown",
            "beards::beard::medium::white",
            "feet::shoes::male::black",
            "legs::pants::male::brown",
            "torso::clothes::longsleeve::laced::male::green",
            "hair::balding::adult::white",
        ),
    ),
)


@dataclass(frozen=True, kw_only=True)
class LpcVerificationReport:
    """Verification summary for a populated LPC spritesheets directory."""

    assets_dir: Path
    category_count: int
    png_count: int
    credits_rows: int
    missing_items: tuple[str, ...]


@dataclass(frozen=True, kw_only=True)
class LpcSetupResult:
    """Aggregated outcome returned by ``setup_lpc_assets``."""

    assets_dir: Path
    imported_pngs: int
    copied_license_files: tuple[str, ...]
    verification: LpcVerificationReport
    generated_examples: tuple[Path, ...]


def clone_ulpc_repository(*, target_dir: Path, repo_url: str = ULPC_REPO_URL) -> Path:
    """Shallow-clone the upstream Universal LPC repository into ``target_dir``.

    Args:
        target_dir: Destination directory for the temporary git checkout.
        repo_url: Upstream git repository URL.

    Returns:
        Path to the cloned repository root.

    Raises:
        RuntimeError: If ``git`` is unavailable or the clone command fails.
    """
    cmd = ["git", "clone", "--depth", "1", repo_url, str(target_dir)]
    logger.info("Cloning upstream LPC repository into %s", target_dir)
    try:
        subprocess.run(
            args=cmd,
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except FileNotFoundError as exc:
        raise RuntimeError("Git executable not found on PATH. Install Git and retry 'pac lpc setup'.") from exc
    except subprocess.CalledProcessError as exc:
        stderr = (exc.stderr or "").strip()
        raise RuntimeError(f"Failed to clone LPC repository ({repo_url}): {stderr}") from exc
    return target_dir


def _collect_flattened_png_pairs(*, folder: Path, pairs: list[tuple[Path, Path]]) -> None:
    """Recursively collect ``(source_png, virtual_dest_png)`` pairs, flattening ``universal/`` directories."""
    entries = sorted(folder.iterdir(), key=lambda p: p.name)
    universal_dir = folder / "universal"
    if universal_dir.is_dir():
        for image_path in sorted(universal_dir.glob("*.png"), key=lambda p: p.name):
            pairs.append((image_path, folder / image_path.name))
        return

    for entry in entries:
        if entry.is_dir():
            _collect_flattened_png_pairs(folder=entry, pairs=pairs)
        elif entry.is_file() and entry.suffix.lower() == ".png":
            pairs.append((entry, entry))


def flatten_ulpc_spritesheets(*, source_spritesheets_dir: Path, target_assets_dir: Path) -> int:
    """Import and flatten ULPC spritesheet PNGs into ``target_assets_dir`` without size filtering.

    Args:
        source_spritesheets_dir: Path to ``spritesheets/`` inside the cloned ULPC repository.
        target_assets_dir: Destination LPC assets directory.

    Returns:
        Total number of PNG files imported.

    Raises:
        FileNotFoundError: If ``source_spritesheets_dir`` does not exist.
    """
    if not source_spritesheets_dir.is_dir():
        raise FileNotFoundError(f"Upstream spritesheets directory not found: {source_spritesheets_dir}")

    pairs: list[tuple[Path, Path]] = []
    _collect_flattened_png_pairs(folder=source_spritesheets_dir, pairs=pairs)

    target_assets_dir.mkdir(parents=True, exist_ok=True)
    for source_png, virtual_dest in pairs:
        dest_path = target_assets_dir / virtual_dest.relative_to(source_spritesheets_dir)
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(src=str(source_png), dst=str(dest_path))

    return len(pairs)


def copy_license_and_credits(*, repo_root: Path, target_assets_dir: Path) -> tuple[str, ...]:
    """Copy ``CREDITS.csv`` and upstream license files into ``target_assets_dir``.

    Args:
        repo_root: Root directory of the cloned ULPC repository.
        target_assets_dir: Destination LPC assets directory.

    Returns:
        Tuple of copied filenames.
    """
    target_assets_dir.mkdir(parents=True, exist_ok=True)
    copied: list[str] = []
    for filename in UPSTREAM_LICENSE_FILES:
        source_file = repo_root / filename
        if source_file.is_file():
            shutil.copy2(source_file, target_assets_dir / filename)
            copied.append(filename)
    return tuple(copied)


def generate_background_png(*, target_assets_dir: Path) -> Path:
    """Generate the transparent ``832x1344`` RGBA ``background.png`` required by ``lpcg-build``.

    Args:
        target_assets_dir: Destination LPC assets directory.

    Returns:
        Path to the created ``background.png`` file.
    """
    target_assets_dir.mkdir(parents=True, exist_ok=True)
    bg_path = target_assets_dir / "background.png"
    image = Image.new(mode="RGBA", size=LPC_SHEET_SIZE, color=(0, 0, 0, 0))
    image.save(bg_path)
    return bg_path


def _count_valid_credits_rows(*, credits_path: Path) -> int:
    """Return attribution row count in ``CREDITS.csv``, or ``0`` if missing/invalid."""
    if not credits_path.is_file() or credits_path.stat().st_size == 0:
        return 0
    with credits_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(f=handle)
        fieldnames = reader.fieldnames or []
        if "filename" not in fieldnames or "authors" not in fieldnames:
            return 0
        return sum(1 for _ in reader)


def verify_lpc_assets_dir(*, assets_dir: Path) -> LpcVerificationReport:
    """Verify that ``assets_dir`` contains required LPC files, credits, and category folders.

    Args:
        assets_dir: LPC spritesheets root directory to verify.

    Returns:
        Structured ``LpcVerificationReport`` detailing counts and any missing items.
    """
    missing: list[str] = []

    bg_path = assets_dir / "background.png"
    if not bg_path.is_file():
        missing.append("background.png")

    credits_rows = _count_valid_credits_rows(credits_path=assets_dir / "CREDITS.csv")
    if credits_rows == 0:
        missing.append("CREDITS.csv (missing, empty, or invalid header)")

    for category in REQUIRED_CATEGORY_DIRS:
        cat_dir = assets_dir / category
        if not cat_dir.is_dir() or not any(cat_dir.rglob("*.png")):
            missing.append(f"category:{category}")

    category_dirs = (
        [entry for entry in assets_dir.iterdir() if entry.is_dir() and entry.name != "examples"]
        if assets_dir.is_dir()
        else []
    )
    png_count = sum(1 for p in assets_dir.rglob("*.png") if p.name != "background.png") if assets_dir.is_dir() else 0

    return LpcVerificationReport(
        assets_dir=assets_dir,
        category_count=len(category_dirs),
        png_count=png_count,
        credits_rows=credits_rows,
        missing_items=tuple(missing),
    )


def composite_lpc_layers(*, assets_dir: Path, layers: Sequence[str], output_png: Path) -> Path:
    """Composite ordered LPC ``::`` layer paths onto an ``832x1344`` RGBA PNG using Pillow.

    Args:
        assets_dir: Populated LPC spritesheets root directory.
        layers: Ordered bottom-to-top layer paths using ``::`` separators.
        output_png: Destination PNG file path.

    Returns:
        Path to the written spritesheet PNG.

    Raises:
        FileNotFoundError: If any referenced layer PNG does not exist.
    """
    canvas = Image.new(mode="RGBA", size=LPC_SHEET_SIZE, color=(0, 0, 0, 0))
    for layer_spec in layers:
        layer_path = assets_dir
        for part in layer_spec.split("::"):
            layer_path = layer_path / part
        layer_path = layer_path.with_suffix(".png")
        if not layer_path.is_file():
            raise FileNotFoundError(f"LPC layer PNG not found for '{layer_spec}': {layer_path}")
        with Image.open(fp=layer_path) as raw_layer:
            rgba_layer = raw_layer.convert(mode="RGBA")
            if rgba_layer.size != LPC_SHEET_SIZE:
                rgba_layer = rgba_layer.crop(box=(0, 0, LPC_SHEET_SIZE[0], LPC_SHEET_SIZE[1]))
            canvas = Image.alpha_composite(im1=canvas, im2=rgba_layer)

    output_png.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output_png)
    return output_png


def generate_example_spritesheets(
    *,
    assets_dir: Path,
    examples_dir: Path | None = None,
    specs: Sequence[ExampleCharacterSpec] = DEFAULT_EXAMPLE_CHARACTERS,
) -> tuple[Path, ...]:
    """Generate initial example character spritesheets, definitions, and companion manifests.

    Args:
        assets_dir: Populated LPC spritesheets root directory.
        examples_dir: Optional output directory (defaults to ``<assets_dir>/examples``).
        specs: Example character specifications to generate.

    Returns:
        Tuple of generated spritesheet PNG paths.
    """
    target_examples_dir = examples_dir if examples_dir is not None else assets_dir / "examples"
    generated: list[Path] = []

    for spec in specs:
        char_dir = target_examples_dir / spec.character_id
        char_dir.mkdir(parents=True, exist_ok=True)
        sheet_path = char_dir / f"{spec.character_id}_sheet.png"
        definition_path = char_dir / f"{spec.character_id}_definition.yaml"
        manifest_path = char_dir / f"{spec.character_id}.yaml"

        composite_lpc_layers(assets_dir=assets_dir, layers=spec.layers, output_png=sheet_path)

        definition_payload = {
            "character_id": spec.character_id,
            "assets_dir": str(assets_dir),
            "output_path": str(sheet_path),
            "layers": list(spec.layers),
        }
        definition_path.write_text(
            data=yaml.safe_dump(definition_payload, sort_keys=False),
            encoding="utf-8",
        )

        manifest_payload = generate_lpc_manifest_dict(
            character_id=spec.character_id,
            image_filename=sheet_path.name,
        )
        manifest_path.write_text(
            data=dump_sprite_manifest_yaml(manifest_data=manifest_payload),
            encoding="utf-8",
        )
        export_lpc_character_credits(
            character_id=spec.character_id,
            assets_dir=assets_dir,
            layers=spec.layers,
            output_dir=char_dir,
        )
        generated.append(sheet_path)

    return tuple(generated)


def setup_lpc_assets(
    *,
    assets_dir: Path = DEFAULT_LPC_ASSETS_DIR,
    force: bool = False,
    skip_examples: bool = False,
    repo_url: str = ULPC_REPO_URL,
) -> LpcSetupResult:
    """Download, flatten, license, verify, and optionally generate example LPC spritesheets.

    Args:
        assets_dir: Target directory for converted LPC spritesheets.
        force: If ``True``, overwrite an already non-empty ``assets_dir``.
        skip_examples: If ``True``, skip generating initial example character spritesheets.
        repo_url: Upstream git repository URL.

    Returns:
        Structured ``LpcSetupResult`` with counts and generated file paths.

    Raises:
        RuntimeError: If ``assets_dir`` is non-empty without ``force``, git fails, or verification fails.
    """
    if assets_dir.exists() and any(assets_dir.iterdir()):
        if not force:
            raise RuntimeError(f"Target LPC assets directory is not empty: {assets_dir}. Pass --force to overwrite.")
        shutil.rmtree(assets_dir)

    with tempfile.TemporaryDirectory(prefix="pac_lpc_setup_") as tmp_dir:
        clone_dir = Path(tmp_dir) / "ulpcscg"
        clone_ulpc_repository(target_dir=clone_dir, repo_url=repo_url)
        imported_pngs = flatten_ulpc_spritesheets(
            source_spritesheets_dir=clone_dir / "spritesheets",
            target_assets_dir=assets_dir,
        )
        copied_licenses = copy_license_and_credits(repo_root=clone_dir, target_assets_dir=assets_dir)

    generate_background_png(target_assets_dir=assets_dir)
    verification = verify_lpc_assets_dir(assets_dir=assets_dir)
    if verification.missing_items:
        missing_str = ", ".join(verification.missing_items)
        raise RuntimeError(f"LPC assets verification failed; missing: {missing_str}")

    generated_examples: tuple[Path, ...] = ()
    if not skip_examples:
        generated_examples = generate_example_spritesheets(assets_dir=assets_dir)

    return LpcSetupResult(
        assets_dir=assets_dir,
        imported_pngs=imported_pngs,
        copied_license_files=copied_licenses,
        verification=verification,
        generated_examples=generated_examples,
    )
