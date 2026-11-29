"""Shared pytest CLI options and configuration for all E2E test suites."""

from __future__ import annotations

import pytest


def pytest_addoption(parser: pytest.Parser) -> None:
    """Register shared CLI options for pacdesigner and pacframework E2E suites."""
    group = parser.getgroup("e2e-shared")
    group.addoption(
        "--slowmo",
        action="store",
        type=int,
        default=0,
        help="Pacing delay in milliseconds between E2E user actions (useful with --designer-headed or --game-headed).",
    )


def pytest_configure(config: pytest.Config) -> None:
    """Disable stdout capture automatically when --slowmo is active so live step progress streams."""
    raw_slowmo = config.getoption("--slowmo", default=0)
    slowmo_ms = int(raw_slowmo) if raw_slowmo is not None else 0
    if slowmo_ms > 0:
        config.option.capture = "no"
