import runpy

import pacframework.cli.__main__  # ruff: ignore[unused-import]


def test_cli_module_execution(monkeypatch: object) -> None:
    """Test that running the package module invokes main()."""
    called = False

    def fake_main() -> None:
        nonlocal called
        called = True

    monkeypatch.setattr("pacframework.cli.main.main", fake_main)  # type: ignore[attr-defined]

    # Execute __main__.py in isolated namespace
    runpy.run_module("pacframework.cli", run_name="__main__")
    assert called is True
