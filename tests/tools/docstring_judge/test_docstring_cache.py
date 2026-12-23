"""Tests for docstring audit cache support utilities."""

from pathlib import Path

import pytest

from tools.docstring_judge.cache import (
    chunk_docstrings,
    compute_audit_delta,
    extract_public_docstrings,
    hash_docstring,
    load_audit_cache,
    normalize_docstring,
    save_audit_cache,
)


def test_normalize_and_hash_docstring() -> None:
    """Verifies that CRLF and trailing spaces are normalized consistently."""
    doc_crlf = "Summary line.\r\n\r\nArgs:\r\n    x: int  \r\n"
    doc_lf = "Summary line.\n\nArgs:\n    x: int\n"
    assert normalize_docstring(docstring=doc_crlf) == normalize_docstring(docstring=doc_lf)
    assert hash_docstring(docstring=doc_crlf) == hash_docstring(docstring=doc_lf)
    assert len(hash_docstring(docstring=doc_crlf)) == 64


def test_save_and_load_audit_cache(tmp_path: Path) -> None:
    """Verifies serialization and deserialization of the JSON audit cache."""
    cache_file = tmp_path / "cache.json"
    symbols = {
        "pacframework.core.sample.func_a": "hash_a",
        "pacframework.core.sample.ClassB.method_c": "hash_b",
    }
    save_audit_cache(symbols=symbols, cache_path=cache_file, timestamp="2026-10-27T00:00:00Z")
    loaded = load_audit_cache(cache_path=cache_file)
    assert loaded == symbols


def test_load_audit_cache_missing_or_corrupt(tmp_path: Path) -> None:
    """Verifies graceful handling of non-existent or corrupted cache files."""
    missing = tmp_path / "does_not_exist.json"
    assert load_audit_cache(cache_path=missing) == {}

    corrupt = tmp_path / "corrupt.json"
    corrupt.write_text("NOT_JSON", encoding="utf-8")
    assert load_audit_cache(cache_path=corrupt) == {}


def test_compute_audit_delta() -> None:
    """Verifies that only missing or modified docstrings are reported in the delta."""
    doc_a = "Description for function A."
    doc_b = "Description for function B."
    doc_b_modified = "Updated description for function B."
    doc_c = "Description for function C."

    cache = {
        "mod.func_a": hash_docstring(docstring=doc_a),
        "mod.func_b": hash_docstring(docstring=doc_b),
    }

    extracted = {
        "mod.func_a": doc_a,  # unchanged -> skip
        "mod.func_b": doc_b_modified,  # modified -> include
        "mod.func_c": doc_c,  # new -> include
    }

    delta = compute_audit_delta(extracted=extracted, cache=cache)
    assert set(delta.keys()) == {"mod.func_b", "mod.func_c"}
    assert delta["mod.func_b"] == doc_b_modified
    assert delta["mod.func_c"] == doc_c


def test_chunk_docstrings() -> None:
    """Verifies that dictionary chunking produces correct batch sizes."""
    docstrings = {f"sym_{i}": f"doc_{i}" for i in range(45)}
    chunks = chunk_docstrings(docstrings=docstrings, batch_size=20)
    assert len(chunks) == 3
    assert len(chunks[0]) == 20
    assert len(chunks[1]) == 20
    assert len(chunks[2]) == 5

    with pytest.raises(ValueError, match="batch_size must be positive"):
        chunk_docstrings(docstrings=docstrings, batch_size=0)


def test_extract_public_docstrings(tmp_path: Path) -> None:
    """Verifies AST-based extraction of public functions and class methods."""
    src_dir = tmp_path / "src" / "sample_pkg"
    src_dir.mkdir(parents=True)
    module_file = src_dir / "mod.py"
    module_file.write_text(
        '"""Module doc."""\n\n'
        "def public_func():\n"
        '    """Public function doc."""\n'
        "    pass\n\n"
        "def _private_func():\n"
        '    """Private doc."""\n'
        "    pass\n\n"
        "def on_draw():\n"
        '    """Framework hook."""\n'
        "    pass\n\n"
        "class PublicClass:\n"
        '    """Class doc."""\n'
        "    def public_method(self):\n"
        '        """Method doc."""\n'
        "        pass\n"
        "    def _private_method(self):\n"
        '        """Private method."""\n'
        "        pass\n",
        encoding="utf-8",
    )

    extracted = extract_public_docstrings(src_roots=[src_dir], repo_root=tmp_path)
    assert "sample_pkg.mod.public_func" in extracted
    assert "sample_pkg.mod.PublicClass.public_method" in extracted
    assert "sample_pkg.mod._private_func" not in extracted
    assert "sample_pkg.mod.on_draw" not in extracted
    assert "sample_pkg.mod.PublicClass._private_method" not in extracted
