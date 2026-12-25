"""Integration tests for the root pytest per-test timeout watchdog in tests/conftest.py."""

from __future__ import annotations

from contextlib import suppress
from pathlib import Path
from unittest.mock import MagicMock, patch

from tests.conftest import (
    _handle_test_timeout,
    _resolve_test_timeout_seconds,
    pytest_runtest_protocol,
)


class TestRootConftestWatchdog:
    """Verify timeout resolution, traceback dumping, and timer lifecycle in root conftest."""

    def test_resolve_timeout_returns_default_when_slowmo_not_registered(self) -> None:
        """Verify 60s default timeout when --slowmo option is absent and raises ValueError."""
        config = MagicMock()
        config.getoption.side_effect = ValueError("no option named '--slowmo'")

        result = _resolve_test_timeout_seconds(config=config)

        assert result == 60.0

    def test_resolve_timeout_returns_default_when_slowmo_zero_or_none(self) -> None:
        """Verify 60s default timeout when --slowmo is zero or None."""
        config_zero = MagicMock()
        config_zero.getoption.return_value = 0
        config_none = MagicMock()
        config_none.getoption.return_value = None

        assert _resolve_test_timeout_seconds(config=config_zero) == 60.0
        assert _resolve_test_timeout_seconds(config=config_none) == 60.0

    def test_resolve_timeout_scales_to_120s_when_slowmo_positive(self) -> None:
        """Verify timeout scales to 120s when --slowmo pacing is positive."""
        config = MagicMock()
        config.getoption.return_value = 250

        result = _resolve_test_timeout_seconds(config=config)

        assert result == 120.0

    def test_handle_test_timeout_writes_traceback_log_and_force_exits(self, tmp_path: Path) -> None:
        """Verify timeout handler writes nodeid and thread tracebacks to log_path and calls os._exit(1)."""
        log_path = tmp_path / "build" / "test_timeout_last.log"
        nodeid = "tests/functional/unit/sample/test_hang.py::test_modal_block"

        with (
            patch("tests.conftest.os.write") as mock_write,
            patch("tests.conftest.os._exit") as mock_exit,
        ):
            _handle_test_timeout(nodeid=nodeid, timeout_s=60.0, log_path=log_path)

        assert log_path.exists()
        content = log_path.read_text(encoding="utf-8")
        assert f"[TEST TIMEOUT] Test '{nodeid}' exceeded 60s!" in content
        assert "Thread" in content
        mock_write.assert_called_once()
        assert mock_write.call_args[0][0] == 1
        assert nodeid.encode() in mock_write.call_args[0][1]
        mock_exit.assert_called_once_with(1)

    def test_pytest_runtest_protocol_starts_daemon_timer_and_cancels_on_completion(self) -> None:
        """Verify pytest_runtest_protocol starts a daemon timer and cancels it after test completion."""
        item = MagicMock()
        item.nodeid = "tests/functional/unit/sample/test_ok.py::test_fast"
        item.config.getoption.return_value = 0
        fake_timer = MagicMock()

        with patch("tests.conftest.threading.Timer", return_value=fake_timer) as mock_timer_cls:
            hook_gen = pytest_runtest_protocol(item=item, nextitem=None)
            next(hook_gen)

            mock_timer_cls.assert_called_once_with(
                60.0,
                _handle_test_timeout,
                kwargs={"nodeid": item.nodeid, "timeout_s": 60.0},
            )
            assert fake_timer.daemon is True
            fake_timer.start.assert_called_once_with()
            fake_timer.cancel.assert_not_called()

            with suppress(StopIteration):
                next(hook_gen)

            fake_timer.cancel.assert_called_once_with()
