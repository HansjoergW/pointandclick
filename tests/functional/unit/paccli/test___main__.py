import runpy

import paccli.__main__ as cli_pkg_main


def test_cli_module_execution(monkeypatch: object) -> None:
    """Test that running the package module invokes main()."""
    assert cli_pkg_main is not None
    called = False

    def fake_main() -> None:
        nonlocal called
        called = True

    monkeypatch.setattr("paccli.main.main", fake_main)  # type: ignore[attr-defined]

    # Execute __main__.py in isolated namespace
    runpy.run_module("paccli", run_name="__main__")
    assert called is True
