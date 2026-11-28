"""Unit tests for the specification drift audit tool (tools.ase_compliance.governance.spec.drift)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from pytest import CaptureFixture, MonkeyPatch

from tools.ase_compliance.governance.spec.drift import (
    MarkerRef,
    SpecItem,
    audit_spec_drift,
    main,
    scan_specification_items,
    sync_specification_hashes,
)


def test_scan_specification_items(tmp_path: Path) -> None:
    """Validate scanning and parsing of specification markdown files."""
    spec_dir = tmp_path / "dsn"
    spec_dir.mkdir(parents=True)
    spec_file = spec_dir / "DSN-TEST.md"
    spec_file.write_text(
        """---
id: SPEC-DSN-TEST
context_id: DSN-TEST
title: "Test Spec"
status: ACTIVE
---
### F-DSN-TEST-001: Sample Feature
- **Status:** DEFINED
- **Tested:** false
- **Hash:** `02cb6`

Allows users to toggle foreground visibility or reduce its opacity during editing.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-TEST-001-C-001` | Default state on new scene load is foreground disabled. | `DEFINED` | `false` | `bbadb` |
""",
        encoding="utf-8",
    )

    items = scan_specification_items(specs_dir=tmp_path)
    assert "F-DSN-TEST-001" in items
    assert "F-DSN-TEST-001-C-001" in items
    assert items["F-DSN-TEST-001"].spec_hash == "02cb6"
    assert items["F-DSN-TEST-001-C-001"].spec_hash == "bbadb"


def test_audit_spec_drift_detection() -> None:
    """Validate that drift is detected when test marker hash mismatches or is missing."""
    spec_items = {
        "F-DSN-CANVAS-001": SpecItem(
            item_id="F-DSN-CANVAS-001",
            kind="feature",
            spec_path="docs/product/specs/dsn/DSN-CANVAS.md",
            spec_hash="a1b2c",
        ),
        "F-DSN-CANVAS-001-C-001": SpecItem(
            item_id="F-DSN-CANVAS-001-C-001",
            kind="constraint",
            spec_path="docs/product/specs/dsn/DSN-CANVAS.md",
            spec_hash="d4e5f",
        ),
    }

    test_markers = [
        # Matching hash
        MarkerRef(
            item_id="F-DSN-CANVAS-001",
            kind="feature",
            test_path="tests/test_canvas.py",
            line_number=10,
            test_hash="a1b2c",
        ),
        # Mismatched hash
        MarkerRef(
            item_id="F-DSN-CANVAS-001-C-001",
            kind="constraint",
            test_path="tests/test_canvas.py",
            line_number=20,
            test_hash="99999",
        ),
        # Missing hash
        MarkerRef(
            item_id="F-DSN-CANVAS-001",
            kind="feature",
            test_path="tests/test_canvas_extra.py",
            line_number=5,
            test_hash=None,
        ),
    ]

    drift = audit_spec_drift(spec_items=spec_items, test_markers=test_markers)
    assert len(drift) == 2

    mismatch_records = [d for d in drift if d.drift_type == "HASH_MISMATCH"]
    assert len(mismatch_records) == 1
    assert mismatch_records[0].item_id == "F-DSN-CANVAS-001-C-001"
    assert mismatch_records[0].test_hash == "99999"

    missing_records = [d for d in drift if d.drift_type == "MISSING_TEST_HASH"]
    assert len(missing_records) == 1
    assert missing_records[0].item_id == "F-DSN-CANVAS-001"
    assert missing_records[0].test_hash is None


def test_audit_spec_drift_no_drift() -> None:
    """Validate that when all hashes match, empty drift list is returned."""
    spec_items = {
        "F-001": SpecItem(item_id="F-001", kind="feature", spec_path="spec.md", spec_hash="11111"),
    }
    test_markers = [
        MarkerRef(item_id="F-001", kind="feature", test_path="test.py", line_number=1, test_hash="11111"),
    ]
    drift = audit_spec_drift(spec_items=spec_items, test_markers=test_markers)
    assert drift == []


def test_sync_specification_hashes_updates_in_place_with_lf_and_is_idempotent(tmp_path: Path) -> None:
    """Validate --sync-hashes rewrites stale/placeholder hashes with LF line endings and is idempotent."""
    spec_dir = tmp_path / "dsn"
    spec_dir.mkdir(parents=True)
    spec_file = spec_dir / "DSN-SYNC.md"
    spec_file.write_text(
        """---
id: SPEC-DSN-SYNC
context_id: DSN-SYNC
title: "Sync Test Spec"
status: ACTIVE
---
### F-DSN-SYNC-001: Sample Feature
- **Status:** DEFINED
- **Tested:** false
- **Hash:** `TBD`

Allows users to toggle foreground visibility or reduce its opacity during editing.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-SYNC-001-C-001` | Default state on new scene load is foreground disabled. | `DEFINED` | `false` | `00000` |
""",
        encoding="utf-8",
        newline="\n",
    )

    first_updates = sync_specification_hashes(target_path=spec_dir, repo_root=tmp_path)
    assert len(first_updates) == 2
    assert first_updates[0].item_id == "F-DSN-SYNC-001"
    assert first_updates[0].old_hash == "TBD"
    assert first_updates[0].new_hash == "02cb6"
    assert first_updates[1].item_id == "F-DSN-SYNC-001-C-001"
    assert first_updates[1].old_hash == "00000"
    assert first_updates[1].new_hash == "bbadb"

    raw_bytes = spec_file.read_bytes()
    assert b"\r\n" not in raw_bytes
    text = raw_bytes.decode("utf-8")
    assert "- **Hash:** `02cb6`" in text
    expected_row = (
        "| `F-DSN-SYNC-001-C-001` | Default state on new scene load is foreground disabled. "
        "| `DEFINED` | `false` | `bbadb` |"
    )
    assert expected_row in text

    # Second run must be a no-op (idempotent)
    second_updates = sync_specification_hashes(target_path=spec_dir, repo_root=tmp_path)
    assert second_updates == []


def test_cli_sync_hashes_single_file_json(
    tmp_path: Path, monkeypatch: MonkeyPatch, capsys: CaptureFixture[str]
) -> None:
    """Validate CLI --sync-hashes [file] --json updates a single spec file and reports JSON output."""
    spec_file = tmp_path / "DSN-CLI.md"
    spec_file.write_text(
        """### F-DSN-CLI-001: Sample Feature
- **Status:** DEFINED
- **Tested:** false
- **Hash:** `stale`

Allows users to toggle foreground visibility or reduce its opacity during editing.
""",
        encoding="utf-8",
        newline="\n",
    )

    monkeypatch.setattr(sys, "argv", ["drift.py", "--sync-hashes", str(spec_file), "--json"])
    exit_code = main()
    assert exit_code == 0

    payload = json.loads(capsys.readouterr().out)
    assert payload["updated_count"] == 1
    assert payload["updated_items"][0]["item_id"] == "F-DSN-CLI-001"
    assert payload["updated_items"][0]["new_hash"] == "02cb6"
    assert b"\r\n" not in spec_file.read_bytes()
