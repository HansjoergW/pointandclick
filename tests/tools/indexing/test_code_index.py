"""Unit tests for tools.indexing.code_index."""

from __future__ import annotations

import json
from pathlib import Path

from tools.indexing.code_index import (
    compute_normalized_sha256,
    determine_layer,
    update_code_index_file,
    verify_code_index_sync,
)


def test_compute_normalized_sha256(tmp_path: Path) -> None:
    """Verify compute_normalized_sha256 normalizes CRLF to LF."""
    f1 = tmp_path / "f1.txt"
    f2 = tmp_path / "f2.txt"
    f1.write_bytes(b"hello\r\nworld\r\n")
    f2.write_bytes(b"hello\nworld\n")

    hash1 = compute_normalized_sha256(file_path=f1)
    hash2 = compute_normalized_sha256(file_path=f2)
    assert hash1 == hash2
    assert hash1.startswith("sha256:")


def test_determine_layer() -> None:
    """Verify layer resolution for pacframework and pacdesigner paths."""
    assert determine_layer(source_root=Path("src/pacframework"), relative_path=Path("main.py")) == "core"
    assert determine_layer(source_root=Path("src/pacframework"), relative_path=Path("core/engine/game.py")) == "core"
    assert (
        determine_layer(source_root=Path("src/pacframework"), relative_path=Path("presentation/views/gameplay.py"))
        == "presentation"
    )
    assert determine_layer(source_root=Path("src/pacdesigner"), relative_path=Path("main.py")) == "designer"
    assert (
        determine_layer(source_root=Path("src/pacdesigner"), relative_path=Path("inspector/player_inspector.py"))
        == "designer.inspector"
    )


def test_build_code_index_and_update(tmp_path: Path) -> None:
    """Verify build_code_index, update_code_index_file, and verify_code_index_sync."""
    src_dir = tmp_path / "src" / "pacframework"
    src_dir.mkdir(parents=True)
    mod = src_dir / "sample.py"
    mod.write_text(
        '"""Sample module summary."""\n\n__all__ = ["SampleClass"]\n\nclass SampleClass:\n    pass\n',
        encoding="utf-8",
    )

    index_path = tmp_path / "docs" / "code_index.json"
    changed = update_code_index_file(index_path=index_path, root_dir=tmp_path)
    assert changed is True
    assert index_path.exists()

    data = json.loads(index_path.read_text(encoding="utf-8"))
    assert "src/pacframework/sample.py" in data["modules"]
    mod_info = data["modules"]["src/pacframework/sample.py"]
    assert mod_info["summary"] == "Sample module summary."
    assert mod_info["symbols"] == ["SampleClass"]

    # Verify no errors on sync
    errors = verify_code_index_sync(index_path=index_path, root_dir=tmp_path)
    assert errors == []

    # Re-running without changes returns False
    assert update_code_index_file(index_path=index_path, root_dir=tmp_path) is False
