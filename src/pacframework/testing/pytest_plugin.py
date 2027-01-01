"""Pytest plugin providing automated zero-boilerplate compliance checks for PAC games."""

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from pacframework.core.engine.game_config import PACGameConfig
from pacframework.testing.validators_advisories import (
    check_content_file_size_advisories,
    check_i18n_key_namespace_alignment,
    check_identical_to_default_translations,
    check_orphan_i18n_keys,
    check_unreferenced_ink_knots,
)
from pacframework.testing.validators_config import (
    validate_asset_catalog,
    validate_game_config_paths,
)
from pacframework.testing.validators_i18n import (
    validate_i18n_key_references,
    validate_i18n_no_duplicate_keys,
    validate_i18n_parity,
    validate_i18n_values_and_placeholders,
)
from pacframework.testing.validators_items import (
    validate_item_narrative_duality,
)
from pacframework.testing.validators_media import (
    validate_object_sheet_manifests,
    validate_sprite_manifests,
)
from pacframework.testing.validators_parallax import (
    check_parallax_layer_coverage_advisories,
    validate_parallax_layer_coverage,
)
from pacframework.testing.validators_preproduction import (
    build_preproduction_checks,
)
from pacframework.testing.validators_scenes import (
    validate_scene_bundles,
    validate_scene_drawing_ids,
)
from pacframework.testing.validators_story import (
    validate_ink_knots,
    validate_ink_story_freshness,
    validate_scene_visible_if_variables,
)


def pytest_addoption(parser: pytest.Parser) -> None:
    """Register command-line options and configuration ini options for pacframework testing.

    Args:
        parser: The pytest CLI command-line parser instance.
    """
    group = parser.getgroup("pacframework", "PACFramework testing options")
    group.addoption(
        "--pac-game-root",
        action="store",
        default=None,
        help="Root directory of the PAC game to test (defaults to auto-discovery from test location).",
    )
    group.addoption(
        "--disable-pac-compliance",
        action="store_true",
        default=False,
        help="Disable automatic collection of PAC game compliance tests.",
    )


def _find_pac_game_root(*, start_dir: Path) -> Path | None:
    """Traverse upwards to find a directory containing game_config.yaml or game_config.json."""
    current = start_dir.resolve()
    for parent in [current, *list(current.parents)]:
        for candidate in ("game_config.yaml", "game_config.json"):
            if (parent / "assets" / "config" / candidate).is_file():
                return parent
            if (parent / candidate).is_file():
                return parent
    return None


def _resolve_game_config_file(*, game_root: Path) -> Path | None:
    """Locate the game configuration file within a given game root."""
    for candidate in ("game_config.yaml", "game_config.json"):
        cfg_in_assets = game_root / "assets" / "config" / candidate
        if cfg_in_assets.is_file():
            return cfg_in_assets
        cfg_in_root = game_root / candidate
        if cfg_in_root.is_file():
            return cfg_in_root
    return None


class PACComplianceItem(pytest.Item):
    """Custom pytest test item executing a PAC compliance validator."""

    def __init__(
        self,
        *,
        name: str,
        parent: pytest.Collector,
        compliance_id: str,
        validator_func: Callable[[], None],
    ) -> None:
        super().__init__(name=name, parent=parent)
        self.compliance_id = compliance_id
        self._validator_func = validator_func
        self.add_marker(pytest.mark.compliance(compliance_id))

    def runtest(self) -> None:
        """Execute the validator callable."""
        self._validator_func()

    def repr_failure(
        self,
        excinfo: pytest.ExceptionInfo[BaseException],
        style: Any | None = None,
    ) -> str:
        """Format test failure output.

        Args:
            excinfo: Exception information for the failure.
            style: Optional traceback display style formatting.

        Returns:
            Formatted failure string with compliance ID context.
        """
        return f"PAC Compliance [{self.compliance_id}] failed: {excinfo.value}"

    def reportinfo(self) -> tuple[Path, int, str]:
        """Return reporting coordinates.

        Returns:
            Tuple containing file path, line number offset, and human-readable test name.
        """
        return self.path, 0, f"PAC Compliance: {self.name} [{self.compliance_id}]"


class PACComplianceFile(pytest.File):
    """Pytest file collector yielding standard PAC compliance test items."""

    def _make_item(self, *, name: str, compliance_id: str, validator_func: Callable[[], None]) -> PACComplianceItem:
        """Create a PACComplianceItem attached to this collector."""
        return PACComplianceItem.from_parent(
            self,
            name=name,
            compliance_id=compliance_id,
            validator_func=validator_func,
        )

    @staticmethod
    def _resolve_story_ink_path(*, config: PACGameConfig) -> Path | None:
        """Resolve the optional .ink source path paired with the configured compiled story JSON."""
        if config.ink_story_file is None:
            return None
        for candidate in (config.ink_story_file.with_suffix(".ink"), config.ink_story_file.parent / "main.ink"):
            if candidate.is_file():
                return candidate
        return None

    def _collect_i18n_items(self, *, config: PACGameConfig, story_ink_path: Path | None) -> list[pytest.Item]:
        """Collect hard i18n compliance checks."""
        if config.i18n_dir is None or not config.i18n_dir.is_dir():
            return []
        i18n_dir = config.i18n_dir
        default_lang = config.default_language
        items_path = config.items_file if config.items_file.is_file() else None
        scenes_dir = config.scenes_dir if config.scenes_dir.is_dir() else None
        story_json = config.ink_story_file if config.ink_story_file and config.ink_story_file.is_file() else None

        return [
            self._make_item(
                name="test_i18n_parity",
                compliance_id="I18N-PAR-001",
                validator_func=lambda: validate_i18n_parity(
                    i18n_dir=i18n_dir, default_language=default_lang, scenes_dir=scenes_dir
                ),
            ),
            self._make_item(
                name="test_i18n_no_duplicate_keys",
                compliance_id="I18N-DUP-001",
                validator_func=lambda: validate_i18n_no_duplicate_keys(
                    i18n_dir=i18n_dir, default_language=default_lang, scenes_dir=scenes_dir
                ),
            ),
            self._make_item(
                name="test_i18n_values_and_placeholders",
                compliance_id="I18N-VAL-001",
                validator_func=lambda: validate_i18n_values_and_placeholders(
                    i18n_dir=i18n_dir, default_language=default_lang, scenes_dir=scenes_dir
                ),
            ),
            self._make_item(
                name="test_i18n_key_references",
                compliance_id="I18N-REF-001",
                validator_func=lambda: validate_i18n_key_references(
                    i18n_dir=i18n_dir,
                    default_language=default_lang,
                    scenes_dir=scenes_dir,
                    items_path=items_path,
                    story_ink_path=story_ink_path,
                    story_json_path=story_json,
                ),
            ),
        ]

    def _collect_story_items(self, *, config: PACGameConfig, story_ink_path: Path | None) -> list[pytest.Item]:
        """Collect hard Ink narrative and item duality compliance checks."""
        if config.ink_story_file is None or not config.ink_story_file.is_file():
            return []
        story_file = config.ink_story_file
        return [
            self._make_item(
                name="test_item_narrative_compliance",
                compliance_id="CDE-ITM-001-C-01",
                validator_func=lambda: validate_item_narrative_duality(
                    items_path=config.items_file, story_path=story_file
                ),
            ),
            self._make_item(
                name="test_ink_knots",
                compliance_id="CDE-INK-003-C-01",
                validator_func=lambda: validate_ink_knots(
                    story_json_path=story_file,
                    scenes_dir=config.scenes_dir,
                    items_file=config.items_file,
                    extra_payloads=(config.gameplay.fallback_look_payload,),
                ),
            ),
            self._make_item(
                name="test_scene_visible_if_variables",
                compliance_id="CDE-INK-003-C-02",
                validator_func=lambda: validate_scene_visible_if_variables(
                    story_json_path=story_file, scenes_dir=config.scenes_dir
                ),
            ),
            self._make_item(
                name="test_ink_story_freshness",
                compliance_id="CDE-INK-003-C-03",
                validator_func=lambda: validate_ink_story_freshness(
                    story_json_path=story_file, root_ink_path=story_ink_path
                ),
            ),
        ]

    def _collect_advisory_items(self, *, config: PACGameConfig, story_ink_path: Path | None) -> list[pytest.Item]:
        """Collect non-blocking content hygiene advisory checks."""
        items: list[pytest.Item] = []
        i18n_dir = config.i18n_dir if config.i18n_dir is not None and config.i18n_dir.is_dir() else None
        scenes_dir = config.scenes_dir if config.scenes_dir.is_dir() else None
        items_path = config.items_file if config.items_file.is_file() else None
        story_json = config.ink_story_file if config.ink_story_file and config.ink_story_file.is_file() else None

        if i18n_dir is not None or story_ink_path is not None:
            items.append(
                self._make_item(
                    name="test_advisory_content_file_sizes",
                    compliance_id="ADV-SIZE-001",
                    validator_func=lambda: (
                        check_content_file_size_advisories(i18n_dir=i18n_dir, story_ink_path=story_ink_path),
                        None,
                    )[1],
                )
            )

        if i18n_dir is not None:
            default_lang = config.default_language
            items.extend(
                [
                    self._make_item(
                        name="test_advisory_orphan_i18n_keys",
                        compliance_id="ADV-I18N-001",
                        validator_func=lambda: (
                            check_orphan_i18n_keys(
                                i18n_dir=i18n_dir,
                                default_language=default_lang,
                                scenes_dir=scenes_dir,
                                items_path=items_path,
                                story_ink_path=story_ink_path,
                                story_json_path=story_json,
                            ),
                            None,
                        )[1],
                    ),
                    self._make_item(
                        name="test_advisory_i18n_namespace_alignment",
                        compliance_id="ADV-I18N-002",
                        validator_func=lambda: (
                            check_i18n_key_namespace_alignment(i18n_dir=i18n_dir, default_language=default_lang),
                            None,
                        )[1],
                    ),
                    self._make_item(
                        name="test_advisory_identical_translations",
                        compliance_id="ADV-I18N-003",
                        validator_func=lambda: (
                            check_identical_to_default_translations(i18n_dir=i18n_dir, default_language=default_lang),
                            None,
                        )[1],
                    ),
                ]
            )

        if story_json is not None:
            extra_knots: set[str] = set()
            for fallback_payload in (
                config.gameplay.fallback_use_item_payload,
                config.gameplay.fallback_combine_item_payload,
                config.gameplay.fallback_look_payload,
            ):
                if fallback_payload and fallback_payload.startswith(("ink:", "ink_knot:")):
                    extra_knots.add(fallback_payload.split(":", 1)[1].strip())
            items.append(
                self._make_item(
                    name="test_advisory_unreferenced_ink_knots",
                    compliance_id="ADV-INK-001",
                    validator_func=lambda: (
                        check_unreferenced_ink_knots(
                            story_json_path=story_json,
                            scenes_dir=scenes_dir,
                            story_ink_path=story_ink_path,
                            items_path=items_path,
                            extra_referenced_knots=extra_knots,
                        ),
                        None,
                    )[1],
                )
            )

        if scenes_dir is not None:
            items.append(
                self._make_item(
                    name="test_advisory_parallax_layer_coverage",
                    compliance_id="ADV-PRX-001",
                    validator_func=lambda: (
                        check_parallax_layer_coverage_advisories(config=config),
                        None,
                    )[1],
                )
            )
        return items

    def _collect_config_items(self, *, config: PACGameConfig) -> list[pytest.Item]:
        """Collect optional compliance checks dependent on game configuration."""
        story_ink_path = self._resolve_story_ink_path(config=config)
        items: list[pytest.Item] = []
        items.extend(self._collect_i18n_items(config=config, story_ink_path=story_ink_path))
        items.extend(self._collect_story_items(config=config, story_ink_path=story_ink_path))

        # Asset catalog schema validation (DOC-AST-001-C-01)
        assets_candidates = [
            config.assets_dir / "data" / "assets.yaml",
            config.assets_dir / "data" / "assets.yml",
            config.assets_dir / "data" / "assets.json",
        ]
        asset_file = next((p for p in assets_candidates if p.is_file()), None)
        if asset_file is not None:
            items.append(
                self._make_item(
                    name="test_asset_catalog",
                    compliance_id="DOC-AST-001-C-01",
                    validator_func=lambda: validate_asset_catalog(assets_json_path=asset_file),
                )
            )

        # Scene Bundle & drawing identifiers validation
        if config.scenes_dir is not None and config.scenes_dir.is_dir():
            items.append(
                self._make_item(
                    name="test_scene_bundles",
                    compliance_id="F-FW-PROJECT-LAYOUT-005-C-003",
                    validator_func=lambda: validate_scene_bundles(config=config),
                )
            )
            items.append(
                self._make_item(
                    name="test_scene_drawing_ids",
                    compliance_id="ARC-GAM-005-C-01",
                    validator_func=lambda: validate_scene_drawing_ids(scenes_dir=config.scenes_dir),
                )
            )
            items.append(
                self._make_item(
                    name="test_parallax_layer_coverage",
                    compliance_id="DOC-PRX-001",
                    validator_func=lambda: validate_parallax_layer_coverage(config=config),
                )
            )

        items.extend(self._collect_advisory_items(config=config, story_ink_path=story_ink_path))
        return items

    def collect(self) -> list[pytest.Item]:
        """Collect compliance test items for the game configuration.

        Returns:
            List of PACComplianceItem instances to be executed.
        """
        game_root = self.path.parent.parent.parent if self.path.parent.name == "config" else self.path.parent
        config_path = self.path

        items: list[pytest.Item] = []

        # 1. Config paths validation (DOC-CFG-001)
        def check_config_paths() -> None:
            validate_game_config_paths(config_path=config_path, base_dir=game_root)

        items.append(
            PACComplianceItem.from_parent(
                self,
                name="test_game_config_paths",
                compliance_id="DOC-CFG-001",
                validator_func=check_config_paths,
            )
        )

        # Preload config for dependent validators (if loadable)
        try:
            config = PACGameConfig.from_file(path=config_path, base_dir=game_root)
        except Exception:
            return items

        items.extend(self._collect_config_items(config=config))
        items.append(
            self._make_item(
                name="test_object_sheet_manifests",
                compliance_id="DOC-OBJ-001",
                validator_func=lambda: validate_object_sheet_manifests(game_root=game_root),
            )
        )
        items.append(
            self._make_item(
                name="test_sprite_manifests",
                compliance_id="DOC-SPR-001",
                validator_func=lambda: validate_sprite_manifests(game_root=game_root),
            )
        )
        for name, cid, check_fn in build_preproduction_checks(game_root=game_root, config=config):
            items.append(self._make_item(name=name, compliance_id=cid, validator_func=check_fn))
        return items


def pytest_collect_file(file_path: Path, parent: pytest.Collector) -> pytest.Collector | None:
    """Collect game_config.yaml or game_config.json as PACComplianceFile.

    Args:
        file_path: Path of the candidate test/config file.
        parent: The parent pytest collector node.

    Returns:
        PACComplianceFile collector instance if path matches game config, else None.
    """
    if parent.config.getoption("--disable-pac-compliance", default=False):
        return None

    explicit_root = parent.config.getoption("--pac-game-root", default=None)
    if explicit_root:
        root_path = Path(explicit_root).resolve()
        config_file = _resolve_game_config_file(game_root=root_path)
        if config_file and file_path.resolve() == config_file.resolve():
            return PACComplianceFile.from_parent(parent, path=file_path)
        return None

    # Default auto-discovery: match game_config files in standard locations
    if file_path.name in ("game_config.yaml", "game_config.json") and file_path.parent.name in ("config", "assets"):
        return PACComplianceFile.from_parent(parent, path=file_path)
    return None


def pytest_collection_modifyitems(session: pytest.Session, config: pytest.Config, items: list[pytest.Item]) -> None:
    """Automatically ensure PAC compliance items are collected when running tests for a PAC game.

    Args:
        session: The active pytest test session.
        config: The pytest configuration object.
        items: The list of currently collected test items.
    """
    if config.getoption("--disable-pac-compliance", default=False):
        return

    # Check if compliance items are already present
    if any(isinstance(item, PACComplianceItem) for item in items):
        return

    # Resolve game root from CLI option or config rootpath
    explicit_root = config.getoption("--pac-game-root", default=None)
    game_root = Path(explicit_root).resolve() if explicit_root else _find_pac_game_root(start_dir=Path(config.rootpath))
    if game_root is None:
        return

    config_file = _resolve_game_config_file(game_root=game_root)
    if config_file is None:
        return

    collector = PACComplianceFile.from_parent(session, path=config_file)
    compliance_items = collector.collect()
    items.extend(compliance_items)


@pytest.fixture
def pac_game_root(request: pytest.FixtureRequest) -> Path:
    """Fixture resolving the root directory of the tested PAC game.

    Args:
        request: The active pytest fixture request.

    Returns:
        Absolute Path to the resolved PAC game project root.
    """
    explicit = request.config.getoption("--pac-game-root", default=None)
    if explicit:
        return Path(explicit).resolve()

    discovered = _find_pac_game_root(start_dir=Path(str(request.path)))
    if discovered is not None:
        return discovered

    return Path.cwd()


@pytest.fixture
def pac_game_config(pac_game_root: Path) -> PACGameConfig:
    """Fixture loading the PACGameConfig instance for the current game root.

    Args:
        pac_game_root: The root directory of the PAC game.

    Returns:
        The validated PACGameConfig instance.

    Raises:
        FileNotFoundError: If no game configuration file exists in the game root.
    """
    config_file = _resolve_game_config_file(game_root=pac_game_root)
    if config_file is None:
        msg = f"No game_config file found in game root: {pac_game_root}"
        raise FileNotFoundError(msg)
    return PACGameConfig.from_file(path=config_file, base_dir=pac_game_root)
