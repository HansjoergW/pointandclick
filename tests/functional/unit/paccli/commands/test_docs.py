"""Unit tests for `pac docs` Click subcommands (`paccli.commands.docs`)."""

from pathlib import Path

import pytest
from click.testing import CliRunner

from paccli.commands.docs import docs_group
from paccli.commands.docs_service import ENV_DOCS_DIR


def _build_docs_fixture(root: Path) -> Path:
    """Create a synthetic documentation directory for CLI tests."""
    (root / "framework").mkdir(parents=True)
    (root / "designer").mkdir(parents=True)
    (root / "gamedev").mkdir(parents=True)

    (root / "framework" / "quickstart.md").write_text(
        "---\ntitle: Quickstart Guide\n---\n\n# Quickstart Guide\nRun pac preview to test your Scene.\n",
        encoding="utf-8",
    )
    (root / "designer" / "canvas.md").write_text(
        "# Canvas Editing\nUse GamePane, GuidePane, and EditorPane.\n",
        encoding="utf-8",
    )
    (root / "gamedev" / "README.md").write_text(
        "---\ntitle: Game Production Playbook\n---\n\nSeven-phase adventure production workflow.\n",
        encoding="utf-8",
    )
    return root


class TestDocsCliCommands:
    """Tests for `pac docs path|list|read|search` commands."""

    @pytest.mark.feature("F-FW-CLI-005", hash="3217d")
    @pytest.mark.constraint("F-FW-CLI-005-C-002", hash="18a67")
    def test_docs_path_prints_resolved_root(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        """pac docs path echoes the resolved documentation root path."""
        docs_root = _build_docs_fixture(tmp_path / "docs_user")
        monkeypatch.setenv(ENV_DOCS_DIR, str(docs_root))

        runner = CliRunner()
        result = runner.invoke(docs_group, ["path"])

        assert result.exit_code == 0
        assert result.output.strip() == str(docs_root.resolve())

    @pytest.mark.constraint("F-FW-CLI-005-C-001", hash="5d2c9")
    def test_docs_path_fails_on_invalid_env_override(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        """pac docs path exits non-zero when PAC_DOCS_DIR does not exist."""
        monkeypatch.setenv(ENV_DOCS_DIR, str(tmp_path / "missing_docs"))

        runner = CliRunner()
        result = runner.invoke(docs_group, ["path"])

        assert result.exit_code != 0
        assert ENV_DOCS_DIR in result.output

    @pytest.mark.constraint("F-FW-CLI-005-C-003", hash="e5458")
    def test_docs_list_all_and_section_filtered(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        """pac docs list outputs deterministically sorted topics and filters by --section."""
        docs_root = _build_docs_fixture(tmp_path / "docs_user")
        monkeypatch.setenv(ENV_DOCS_DIR, str(docs_root))

        runner = CliRunner()
        all_result = runner.invoke(docs_group, ["list"])
        assert all_result.exit_code == 0
        lines = all_result.output.strip().splitlines()
        assert lines == [
            "designer/canvas.md — Canvas Editing",
            "framework/quickstart.md — Quickstart Guide",
            "gamedev/README.md — Game Production Playbook",
        ]

        filtered = runner.invoke(docs_group, ["list", "--section", "gamedev"])
        assert filtered.exit_code == 0
        assert filtered.output.strip().splitlines() == ["gamedev/README.md — Game Production Playbook"]

    @pytest.mark.constraint("F-FW-CLI-005-C-004", hash="0154b")
    def test_docs_read_prints_content_and_rejects_traversal(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """pac docs read outputs topic content (with/without .md) and rejects traversal."""
        docs_root = _build_docs_fixture(tmp_path / "docs_user")
        monkeypatch.setenv(ENV_DOCS_DIR, str(docs_root))

        runner = CliRunner()
        ok_result = runner.invoke(docs_group, ["read", "framework/quickstart"])
        assert ok_result.exit_code == 0
        assert "Run pac preview to test your Scene." in ok_result.output

        bad_result = runner.invoke(docs_group, ["read", "../secret.md"])
        assert bad_result.exit_code != 0
        assert "path traversal" in bad_result.output.lower()

        missing_result = runner.invoke(docs_group, ["read", "gamedev/missing"])
        assert missing_result.exit_code != 0
        assert "not found" in missing_result.output.lower()

    @pytest.mark.constraint("F-FW-CLI-005-C-005", hash="16cfb")
    def test_docs_search_prints_matches_and_no_match_message(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """pac docs search prints topic:line: excerpt matches and clean no-match messages."""
        docs_root = _build_docs_fixture(tmp_path / "docs_user")
        monkeypatch.setenv(ENV_DOCS_DIR, str(docs_root))

        runner = CliRunner()
        found = runner.invoke(docs_group, ["search", "guidepane", "--section", "designer", "--max-results", "5"])
        assert found.exit_code == 0
        assert "designer/canvas.md:2:" in found.output
        assert "GuidePane" in found.output

        empty = runner.invoke(docs_group, ["search", "zzzz_no_such_term"])
        assert empty.exit_code == 0
        assert "No matches found" in empty.output
