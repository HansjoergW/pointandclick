"""Pytest fixtures and configuration for pacframework End-to-End (E2E) tests."""

from __future__ import annotations

import faulthandler
import os
import threading
from collections.abc import Callable, Generator
from pathlib import Path

import pytest
from tests.functional.e2e.pacframework.support.bootstrap_driver import BootstrapAppDriver
from tests.functional.e2e.pacframework.support.cli_driver import CliAppDriver
from tests.functional.e2e.pacframework.support.gameplay_driver import GameplayAppDriver
from tests.functional.e2e.pacframework.support.synthetic_game_fixture import (
    build_synthetic_game_config,
    create_synthetic_game_sandbox,
)


def pytest_addoption(parser: pytest.Parser) -> None:
    """Register CLI options for pacframework E2E testing."""
    group = parser.getgroup("pacframework-e2e")
    group.addoption(
        "--game-headed",
        action="store_true",
        default=False,
        help="Run pacframework E2E tests with a visible Arcade window instead of headless mode.",
    )


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_protocol(item: pytest.Item, nextitem: pytest.Item | None) -> Generator[None, None, None]:
    """Enforce a hard 20s per-test timeout (covering setup, call, and teardown) on framework E2E tests."""
    del nextitem

    raw_slowmo = item.config.getoption("--slowmo", default=0)
    slowmo_ms = int(raw_slowmo) if raw_slowmo is not None else 0
    timeout_s = 120.0 if slowmo_ms > 0 else 20.0

    def _on_timeout() -> None:
        log_path = Path("build") / "e2e_fw_timeout_last.log"
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with log_path.open("w", encoding="utf-8", newline="\n") as f:
            f.write(f"[FW-E2E TIMEOUT] Test '{item.nodeid}' exceeded {timeout_s:.0f}s!\n")
            faulthandler.dump_traceback(file=f, all_threads=True)
        os.write(1, f"\n[FW-E2E TIMEOUT] Test '{item.nodeid}' exceeded {timeout_s:.0f}s! See {log_path}\n".encode())
        os._exit(1)

    timer = threading.Timer(timeout_s, _on_timeout)
    timer.daemon = True
    timer.start()
    try:
        yield
    finally:
        timer.cancel()


@pytest.fixture
def gameplay_driver(request: pytest.FixtureRequest, tmp_path: Path) -> Generator[GameplayAppDriver, None, None]:
    """Yield a Player-perspective GameplayAppDriver backed by an isolated synthetic game sandbox."""
    headed = bool(request.config.getoption("--game-headed", default=False))
    raw_slowmo = request.config.getoption("--slowmo", default=0)
    slowmo_ms = int(raw_slowmo) if raw_slowmo is not None else 0

    assets_dir = create_synthetic_game_sandbox(tmp_path=tmp_path)
    config = build_synthetic_game_config(assets_dir=assets_dir, starting_scene="scene_primary")
    driver = GameplayAppDriver(config=config, headed=headed, slowmo_ms=slowmo_ms)
    try:
        yield driver
    finally:
        driver.close()


@pytest.fixture
def gameplay_driver_factory(
    request: pytest.FixtureRequest,
    tmp_path: Path,
) -> Generator[tuple[Path, Callable[..., GameplayAppDriver]], None, None]:
    """Yield ``(assets_dir, factory)`` so tests can patch sandbox scenes before booting GameplayAppDriver."""
    headed = bool(request.config.getoption("--game-headed", default=False))
    raw_slowmo = request.config.getoption("--slowmo", default=0)
    slowmo_ms = int(raw_slowmo) if raw_slowmo is not None else 0

    assets_dir = create_synthetic_game_sandbox(tmp_path=tmp_path)
    created_drivers: list[GameplayAppDriver] = []

    def _create_driver(
        *,
        starting_scene: str = "scene_primary",
        initial_items: list[str] | None = None,
    ) -> GameplayAppDriver:
        config = build_synthetic_game_config(
            assets_dir=assets_dir,
            starting_scene=starting_scene,
            initial_items=initial_items,
        )
        driver = GameplayAppDriver(config=config, headed=headed, slowmo_ms=slowmo_ms)
        created_drivers.append(driver)
        return driver

    try:
        yield (assets_dir, _create_driver)
    finally:
        for driver in created_drivers:
            driver.close()


@pytest.fixture
def bootstrap_driver(request: pytest.FixtureRequest, tmp_path: Path) -> Generator[BootstrapAppDriver, None, None]:
    """Yield a Game-Developer-perspective BootstrapAppDriver backed by an isolated tmp_path sandbox."""
    raw_slowmo = request.config.getoption("--slowmo", default=0)
    slowmo_ms = int(raw_slowmo) if raw_slowmo is not None else 0

    driver = BootstrapAppDriver(tmp_path=tmp_path, slowmo_ms=slowmo_ms)
    try:
        yield driver
    finally:
        driver.close()


@pytest.fixture
def cli_driver(request: pytest.FixtureRequest, tmp_path: Path) -> CliAppDriver:
    """Return a CLI-User-perspective CliAppDriver backed by an isolated tmp_path sandbox."""
    raw_slowmo = request.config.getoption("--slowmo", default=0)
    slowmo_ms = int(raw_slowmo) if raw_slowmo is not None else 0
    return CliAppDriver(tmp_path=tmp_path, slowmo_ms=slowmo_ms)
