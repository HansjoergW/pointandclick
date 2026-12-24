"""Unit tests for specification text normalization and hashing (ase_compliance.governance.spec.hasher)."""

from __future__ import annotations

from pathlib import Path

from tools.ase_compliance.cli import run_cli
from tools.ase_compliance.governance.spec.hasher import (
    compute_spec_hash,
    normalize_spec_text,
    sync_spec_file_hashes,
)


def test_normalize_spec_text_lowercasing_and_whitespace() -> None:
    """Validate that text normalization converts to lower case and collapses whitespace."""
    raw = "  The User   can toggle \n  visibility of   the foreground  layer.  "
    normalized = normalize_spec_text(text=raw)
    assert normalized == "the user can toggle visibility of the foreground layer"


def test_normalize_spec_text_removes_punctuation() -> None:
    """Validate that all punctuation is stripped from text during normalization."""
    raw = "Hello, world! (This is a test: [feature-1] & constraint-2.)"
    normalized = normalize_spec_text(text=raw)
    assert normalized == "hello world this is a test feature1 constraint2"


def test_compute_spec_hash_length_and_determinism() -> None:
    """Validate that computed hash is 5 characters long and deterministic regardless of whitespace/casing."""
    raw1 = "The user can toggle the visibility of the canvas foreground layer."
    raw2 = "  the  user can toggle the visibility of the canvas foreground layer! \n"

    hash1 = compute_spec_hash(text=raw1)
    hash2 = compute_spec_hash(text=raw2)

    assert len(hash1) == 5
    assert hash1 == hash2
    assert hash1.isalnum()


def test_compute_spec_hash_different_texts_produce_different_hashes() -> None:
    """Validate that different feature descriptions produce different hashes."""
    hash_a = compute_spec_hash(text="Visibility state must persist across canvas redraws.")
    hash_b = compute_spec_hash(text="Visibility state resets on application reload.")
    assert hash_a != hash_b


def test_sync_spec_file_hashes_updates_feature_and_constraints(tmp_path: Path) -> None:
    """Verify sync_spec_file_hashes replaces placeholder/stale hashes with computed 5-char hashes."""
    spec_file = tmp_path / "FW-DEMO.md"
    feature_desc = "The framework supports declarative widgets."
    c1_desc = "Widgets load from YAML configuration."
    c2_desc = "Invalid widget specs raise SchemaValidationError."
    expected_f = compute_spec_hash(text=feature_desc)
    expected_c1 = compute_spec_hash(text=c1_desc)
    expected_c2 = compute_spec_hash(text=c2_desc)

    spec_file.write_text(
        (
            "### F-FW-DEMO-001: Declarative Widgets\n"
            "- **Status:** IMPLEMENTED\n"
            "- **Tested:** true\n"
            "- **Hash:** `pending`\n\n"
            f"{feature_desc}\n\n"
            "#### Constraints\n"
            "| Constraint ID | Description | Status | Tested | Hash |\n"
            "| :--- | :--- | :--- | :--- | :--- |\n"
            f"| `F-FW-DEMO-001-C-001` | {c1_desc} | `IMPLEMENTED` | `true` | `00000` |\n"
            f"| `F-FW-DEMO-001-C-002` | {c2_desc} | `IMPLEMENTED` | `true` | `{expected_c2}` |\n"
        ),
        encoding="utf-8",
        newline="\n",
    )

    dry_updates = sync_spec_file_hashes(file_path=spec_file, dry_run=True)
    assert [(u.spec_id, u.old_hash, u.new_hash) for u in dry_updates] == [
        ("F-FW-DEMO-001", "pending", expected_f),
        ("F-FW-DEMO-001-C-001", "00000", expected_c1),
    ]
    assert "`pending`" in spec_file.read_text(encoding="utf-8")

    applied_updates = sync_spec_file_hashes(file_path=spec_file, dry_run=False)
    assert len(applied_updates) == 2
    updated_text = spec_file.read_text(encoding="utf-8")
    assert f"- **Hash:** `{expected_f}`" in updated_text
    assert f"| `{expected_c1}` |" in updated_text
    assert f"| `{expected_c2}` |" in updated_text
    assert "\r\n" not in spec_file.read_bytes().decode("utf-8")

    # Idempotent on second run
    assert sync_spec_file_hashes(file_path=spec_file, dry_run=False) == []


def test_sync_spec_file_hashes_accepts_empty_backticks_placeholder(tmp_path: Path) -> None:
    """Verify sync_spec_file_hashes populates empty backtick `` placeholders on features and constraints."""
    spec_file = tmp_path / "FW-EMPTY.md"
    feature_desc = "Newly authored feature awaiting hash sync."
    c1_desc = "Newly authored constraint with empty backticks."
    expected_f = compute_spec_hash(text=feature_desc)
    expected_c1 = compute_spec_hash(text=c1_desc)

    spec_file.write_text(
        (
            "### F-FW-EMPTY-001: Empty Backticks Feature\n"
            "- **Status:** DEFINED\n"
            "- **Tested:** false\n"
            "- **Hash:** ``\n\n"
            f"{feature_desc}\n\n"
            "#### Constraints\n"
            "| Constraint ID | Description | Status | Tested | Hash |\n"
            "| :--- | :--- | :--- | :--- | :--- |\n"
            f"| `F-FW-EMPTY-001-C-001` | {c1_desc} | `DEFINED` | `false` | `` |\n"
        ),
        encoding="utf-8",
        newline="\n",
    )

    updates = sync_spec_file_hashes(file_path=spec_file, dry_run=False)
    assert [(u.spec_id, u.old_hash, u.new_hash) for u in updates] == [
        ("F-FW-EMPTY-001", "", expected_f),
        ("F-FW-EMPTY-001-C-001", "", expected_c1),
    ]
    updated_text = spec_file.read_text(encoding="utf-8")
    assert f"- **Hash:** `{expected_f}`" in updated_text
    assert f"| `F-FW-EMPTY-001-C-001` | {c1_desc} | `DEFINED` | `false` | `{expected_c1}` |" in updated_text
    assert sync_spec_file_hashes(file_path=spec_file, dry_run=False) == []


def test_cli_sync_spec_hashes_end_to_end(tmp_path: Path) -> None:
    """Verify `ase-compliance sync-spec-hashes` CLI subcommand updates specs in workspace."""
    specs_dir = tmp_path / "docs" / "product" / "specs" / "fw"
    specs_dir.mkdir(parents=True)
    spec_file = specs_dir / "FW-SAMPLE.md"
    desc = "Sample feature description for CLI hash sync."
    expected = compute_spec_hash(text=desc)
    spec_file.write_text(
        f"### F-FW-SAMPLE-001: Sample\n- **Status:** DEFINED\n- **Tested:** false\n- **Hash:** `00000`\n\n{desc}\n",
        encoding="utf-8",
        newline="\n",
    )

    exit_code = run_cli(args=["sync-spec-hashes", "--workspace-root", str(tmp_path)])
    assert exit_code == 0
    assert f"- **Hash:** `{expected}`" in spec_file.read_text(encoding="utf-8")

    # Missing explicit path returns non-zero
    missing_code = run_cli(args=["sync-spec-hashes", "nonexistent.md", "--workspace-root", str(tmp_path)])
    assert missing_code == 1
