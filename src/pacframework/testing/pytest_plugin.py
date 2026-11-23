"""Pytest plugin providing automated zero-boilerplate compliance checks for PAC games."""

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from pacframework.core.engine.game_config import PACGameConfig
from pacframework.testing.validators_config import (
    validate_asset_catalog,
    validate_game_config_paths,
)
from pacframework.testing.validators_i18n import (
    validate_i18n_parity,
)
from pacframework.testing.validators_items import (
    validate_item_narrative_duality,
)
from pacframework.testing.validators_scenes import (
    validate_scene_drawing_ids,
)
from pacframework.testing.validators_story import (
    validate_ink_knots,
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

    def _collect_config_items(self, *, config: PACGameConfig) -> list[pytest.Item]:
        """Collect optional compliance checks dependent on game configuration."""
        items: list[pytest.Item] = []

        # 2. i18n parity check (I18N-PAR-001)
        if config.i18n_dir is not None and config.i18n_dir.is_dir():

            def check_i18n_parity() -> None:
                assert config.i18n_dir is not None
                validate_i18n_parity(i18n_dir=config.i18n_dir, default_language=config.default_language)

            items.append(
                PACComplianceItem.from_parent(
                    self,
                    name="test_i18n_parity",
                    compliance_id="I18N-PAR-001",
                    validator_func=check_i18n_parity,
                )
            )

        # 3. Item narrative variable duality (CDE-ITM-001-C-01)
        if config.ink_story_file is not None and config.ink_story_file.is_file():

            def check_item_duality() -> None:
                assert config.ink_story_file is not None
                validate_item_narrative_duality(items_path=config.items_file, story_path=config.ink_story_file)

            items.append(
                PACComplianceItem.from_parent(
                    self,
                    name="test_item_narrative_compliance",
                    compliance_id="CDE-ITM-001-C-01",
                    validator_func=check_item_duality,
                )
            )

        # 4. Ink knots existence (CDE-INK-003-C-01)
        if config.ink_story_file is not None and config.ink_story_file.is_file():

            def check_ink_knots() -> None:
                assert config.ink_story_file is not None
                validate_ink_knots(story_json_path=config.ink_story_file, scenes_dir=config.scenes_dir)

            items.append(
                PACComplianceItem.from_parent(
                    self,
                    name="test_ink_knots",
                    compliance_id="CDE-INK-003-C-01",
                    validator_func=check_ink_knots,
                )
            )

            def check_visible_if_vars() -> None:
                assert config.ink_story_file is not None
                validate_scene_visible_if_variables(
                    story_json_path=config.ink_story_file,
                    scenes_dir=config.scenes_dir,
                )

            items.append(
                PACComplianceItem.from_parent(
                    self,
                    name="test_scene_visible_if_variables",
                    compliance_id="CDE-INK-003-C-02",
                    validator_func=check_visible_if_vars,
                )
            )

        # 5. Asset catalog schema validation (DOC-AST-001-C-01)
        assets_candidates = [
            config.assets_dir / "data" / "assets.yaml",
            config.assets_dir / "data" / "assets.yml",
            config.assets_dir / "data" / "assets.json",
        ]
        asset_file = next((p for p in assets_candidates if p.is_file()), None)
        if asset_file is not None:

            def check_asset_catalog() -> None:
                assert asset_file is not None
                validate_asset_catalog(assets_json_path=asset_file)

            items.append(
                PACComplianceItem.from_parent(
                    self,
                    name="test_asset_catalog",
                    compliance_id="DOC-AST-001-C-01",
                    validator_func=check_asset_catalog,
                )
            )

        # 6. Scene drawing identifiers uniqueness (ARC-GAM-005-C-01)
        if config.scenes_dir is not None and config.scenes_dir.is_dir():

            def check_scene_drawing_ids() -> None:
                assert config.scenes_dir is not None
                validate_scene_drawing_ids(scenes_dir=config.scenes_dir)

            items.append(
                PACComplianceItem.from_parent(
                    self,
                    name="test_scene_drawing_ids",
                    compliance_id="ARC-GAM-005-C-01",
                    validator_func=check_scene_drawing_ids,
                )
            )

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
