"""Unit tests for pure documentation lookup service (`paccli.commands.docs_service`)."""

from pathlib import Path

import pytest

from paccli.commands.docs_service import (
    ENV_DOCS_DIR,
    DocsLookupError,
    list_doc_topics,
    read_doc_topic,
    resolve_docs_root,
    search_doc_topics,
)


def _create_sample_docs_tree(root: Path) -> Path:
    """Populate a synthetic user documentation tree covering all three sections."""
    (root / "framework" / "content-author").mkdir(parents=True)
    (root / "designer").mkdir(parents=True)
    (root / "gamedev").mkdir(parents=True)

    (root / "framework" / "README.md").write_text(
        "---\ntitle: Framework Overview\n---\n\n# Framework Overview\nCore engine docs.\n",
        encoding="utf-8",
    )
    (root / "framework" / "content-author" / "scenes.md").write_text(
        "# Scenes & Rendering\nDefine Walkbox polygons and Hotspots.\n",
        encoding="utf-8",
    )
    (root / "designer" / "canvas.md").write_text(
        "---\ntitle: Canvas and Manipulation\n---\n\nThree-pane GamePane, GuidePane, EditorPane.\n",
        encoding="utf-8",
    )
    (root / "gamedev" / "story-and-puzzles.md").write_text(
        "---\ntitle: Story and Puzzles\n---\n\nDesign Puzzle Dependency Graphs and DR-006 flags.\n",
        encoding="utf-8",
    )
    return root


class TestResolveDocsRoot:
    """Tests for deterministic documentation root resolution."""

    @pytest.mark.feature("F-FW-CLI-005", hash="3217d")
    @pytest.mark.constraint("F-FW-CLI-005-C-001", hash="5d2c9")
    def test_env_override_takes_precedence(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        """PAC_DOCS_DIR takes highest precedence over bundled and editable paths."""
        env_docs = tmp_path / "env_docs"
        env_docs.mkdir()
        pkg_root = tmp_path / "src" / "paccli"
        (pkg_root / "_bundled_docs" / "user").mkdir(parents=True)
        monkeypatch.setenv(ENV_DOCS_DIR, str(env_docs))

        resolved = resolve_docs_root(package_root=pkg_root)
        assert resolved == env_docs.resolve()

    @pytest.mark.constraint("F-FW-CLI-005-C-001", hash="5d2c9")
    def test_invalid_env_override_fails_fast(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        """Non-existent PAC_DOCS_DIR raises DocsLookupError instead of silently falling back."""
        missing_dir = tmp_path / "does_not_exist"
        monkeypatch.setenv(ENV_DOCS_DIR, str(missing_dir))

        with pytest.raises(DocsLookupError, match=ENV_DOCS_DIR):
            resolve_docs_root()

    @pytest.mark.constraint("F-FW-CLI-005-C-001", hash="5d2c9")
    def test_bundled_package_data_takes_precedence_over_editable(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Bundled paccli/_bundled_docs/user takes precedence over editable repo docs/user."""
        monkeypatch.delenv(ENV_DOCS_DIR, raising=False)
        pkg_root = tmp_path / "src" / "paccli"
        bundled = pkg_root / "_bundled_docs" / "user"
        editable = tmp_path / "docs" / "user"
        bundled.mkdir(parents=True)
        editable.mkdir(parents=True)

        resolved = resolve_docs_root(package_root=pkg_root)
        assert resolved == bundled.resolve()

    @pytest.mark.constraint("F-FW-CLI-005-C-001", hash="5d2c9")
    def test_editable_repo_fallback_resolves_when_unbundled(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Editable checkout falls back to <repo_root>/docs/user when no bundled docs exist."""
        monkeypatch.delenv(ENV_DOCS_DIR, raising=False)
        pkg_root = tmp_path / "src" / "paccli"
        pkg_root.mkdir(parents=True)
        editable = tmp_path / "docs" / "user"
        editable.mkdir(parents=True)

        resolved = resolve_docs_root(package_root=pkg_root)
        assert resolved == editable.resolve()

    @pytest.mark.constraint("F-FW-CLI-005-C-001", hash="5d2c9")
    def test_raises_when_no_docs_root_exists(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        """Raises DocsLookupError when env, bundled, and editable paths are all absent."""
        monkeypatch.delenv(ENV_DOCS_DIR, raising=False)
        pkg_root = tmp_path / "isolated" / "paccli"
        pkg_root.mkdir(parents=True)

        with pytest.raises(DocsLookupError, match="Unable to locate"):
            resolve_docs_root(package_root=pkg_root)


class TestListReadAndSearchDocs:
    """Tests for listing, reading, and searching documentation topics."""

    @pytest.mark.constraint("F-FW-CLI-005-C-003", hash="e5458")
    def test_list_doc_topics_sorted_and_filtered(self, tmp_path: Path) -> None:
        """list_doc_topics returns deterministically sorted POSIX paths and supports section filtering."""
        docs_root = _create_sample_docs_tree(tmp_path / "docs_user")

        all_entries = list_doc_topics(docs_root=docs_root)
        assert [e.topic for e in all_entries] == [
            "designer/canvas.md",
            "framework/README.md",
            "framework/content-author/scenes.md",
            "gamedev/story-and-puzzles.md",
        ]
        assert all_entries[0].title == "Canvas and Manipulation"
        assert all_entries[2].title == "Scenes & Rendering"

        gamedev_entries = list_doc_topics(docs_root=docs_root, section="gamedev")
        assert [e.topic for e in gamedev_entries] == ["gamedev/story-and-puzzles.md"]

    @pytest.mark.constraint("F-FW-CLI-005-C-003", hash="e5458")
    def test_list_doc_topics_rejects_unknown_section(self, tmp_path: Path) -> None:
        """Unknown section names raise DocsLookupError."""
        docs_root = _create_sample_docs_tree(tmp_path / "docs_user")

        with pytest.raises(DocsLookupError, match="Unknown documentation section"):
            list_doc_topics(docs_root=docs_root, section="unknown")

    @pytest.mark.constraint("F-FW-CLI-005-C-004", hash="0154b")
    def test_read_doc_topic_with_and_without_md_suffix(self, tmp_path: Path) -> None:
        """read_doc_topic accepts topics with or without the .md extension."""
        docs_root = _create_sample_docs_tree(tmp_path / "docs_user")

        content_with_ext = read_doc_topic(docs_root=docs_root, topic="gamedev/story-and-puzzles.md")
        content_without_ext = read_doc_topic(docs_root=docs_root, topic="gamedev/story-and-puzzles")
        assert content_with_ext == content_without_ext
        assert "Puzzle Dependency Graphs" in content_with_ext

    @pytest.mark.constraint("F-FW-CLI-005-C-004", hash="0154b")
    @pytest.mark.parametrize(
        "bad_topic", ["../secret.md", "gamedev/../../secret.md", "/etc/passwd", "C:/Windows/win.ini", ""]
    )
    def test_read_doc_topic_blocks_path_traversal(self, tmp_path: Path, bad_topic: str) -> None:
        """Path traversal and absolute paths are rejected with DocsLookupError."""
        docs_root = _create_sample_docs_tree(tmp_path / "docs_user")
        (tmp_path / "secret.md").write_text("SECRET", encoding="utf-8")

        with pytest.raises(DocsLookupError):
            read_doc_topic(docs_root=docs_root, topic=bad_topic)

    @pytest.mark.constraint("F-FW-CLI-005-C-004", hash="0154b")
    def test_read_doc_topic_unknown_raises(self, tmp_path: Path) -> None:
        """Missing topic raises DocsLookupError."""
        docs_root = _create_sample_docs_tree(tmp_path / "docs_user")

        with pytest.raises(DocsLookupError, match="Documentation topic not found"):
            read_doc_topic(docs_root=docs_root, topic="gamedev/nonexistent")

    @pytest.mark.constraint("F-FW-CLI-005-C-005", hash="16cfb")
    def test_search_doc_topics_case_insensitive_and_capped(self, tmp_path: Path) -> None:
        """search_doc_topics matches titles and body lines case-insensitively and enforces max_results."""
        docs_root = _create_sample_docs_tree(tmp_path / "docs_user")

        matches = search_doc_topics(docs_root=docs_root, query="walkbox")
        assert len(matches) == 1
        assert matches[0].topic == "framework/content-author/scenes.md"
        assert matches[0].line_number == 2
        assert "Walkbox" in matches[0].excerpt

        capped = search_doc_topics(docs_root=docs_root, query="a", max_results=2)
        assert len(capped) == 2

        filtered = search_doc_topics(docs_root=docs_root, query="gamepane", section="designer")
        assert len(filtered) == 1
        assert filtered[0].topic == "designer/canvas.md"

    @pytest.mark.constraint("F-FW-CLI-005-C-005", hash="16cfb")
    def test_search_doc_topics_rejects_empty_query_and_invalid_limit(self, tmp_path: Path) -> None:
        """Empty query or max_results < 1 raises DocsLookupError."""
        docs_root = _create_sample_docs_tree(tmp_path / "docs_user")

        with pytest.raises(DocsLookupError, match="must not be empty"):
            search_doc_topics(docs_root=docs_root, query="   ")

        with pytest.raises(DocsLookupError, match="at least 1"):
            search_doc_topics(docs_root=docs_root, query="walkbox", max_results=0)
