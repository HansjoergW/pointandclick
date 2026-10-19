"""Unit tests for finalize_spec_session script."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from tests.support.paths import REPO_ROOT

SPEC_SCRIPTS_DIR = REPO_ROOT / ".agents" / "skills" / "finalize-spec-session" / "scripts"
if str(SPEC_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SPEC_SCRIPTS_DIR))

from finalize_spec_session import (  # type: ignore[import-not-found] # ruff: ignore[module-import-not-at-top-of-file]
    extract_conversation_id,
    locate_spec_session_file,
    update_spec_session_metadata,
)


def test_extract_conversation_id_from_frontmatter() -> None:
    content = """---
id: SPEC-SESSION-001
conversation_id: "conv-session-1234"
status: active
---
# SPEC-SESSION-001
"""
    cid = extract_conversation_id(content=content)
    assert cid == "conv-session-1234"


def test_extract_conversation_id_from_body() -> None:
    content = """---
id: SPEC-SESSION-001
status: active
---
# SPEC-SESSION-001
- **Conversation ID:** `conv-session-5678`
"""
    cid = extract_conversation_id(content=content)
    assert cid == "conv-session-5678"


def test_update_spec_session_metadata_completed() -> None:
    content = """---
id: SPEC-SESSION-001
status: active
execution_logs_archive: None
---
# SPEC-SESSION-001
- **Status:** ACTIVE
"""
    updated = update_spec_session_metadata(
        content=content,
        session_id="SPEC-SESSION-001",
    )
    assert "status: completed" in updated
    assert "- **Status:** COMPLETED" in updated
    assert "execution_logs_archive: [SPEC-SESSION-001-logs.zip](./SPEC-SESSION-001-logs.zip)" in updated


def test_locate_spec_session_file_in_planned(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    planned_dir = tmp_path / "docs" / "engineering" / "specs" / "planned"
    planned_dir.mkdir(parents=True)
    sample_file = planned_dir / "SPEC-SESSION-001-initial-spec.md"
    sample_file.write_text("# Test", encoding="utf-8")

    monkeypatch.chdir(tmp_path)
    file_path, folder_type = locate_spec_session_file(session_id_str="001")
    assert file_path.name == "SPEC-SESSION-001-initial-spec.md"
    assert folder_type == "planned"
