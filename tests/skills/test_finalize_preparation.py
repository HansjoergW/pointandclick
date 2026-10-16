"""Unit tests for finalize_preparation script."""

from __future__ import annotations

import sys

from tests.support.paths import REPO_ROOT

PREP_SCRIPTS_DIR = REPO_ROOT / ".agents" / "skills" / "finalize-preparation-task" / "scripts"
if str(PREP_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(PREP_SCRIPTS_DIR))

from finalize_preparation import (  # ruff: ignore[module-import-not-at-top-of-file]
    extract_prep_conversation_id,
    update_preparation_metadata,
)


def test_extract_prep_conversation_id_from_three_phase_metadata() -> None:
    content = """
## metadata
- **Preparation Conversation ID:** `conv-prep-1234`
- **Implementation Conversation ID:** None
- **Retrospective Conversation ID:** None
"""
    cid = extract_prep_conversation_id(content)
    assert cid == "conv-prep-1234"


def test_extract_prep_conversation_id_fallback_to_single_id() -> None:
    content = """
## metadata
- **Conversation ID:** `legacy-conv-9876`
"""
    cid = extract_prep_conversation_id(content)
    assert cid == "legacy-conv-9876"


def test_update_preparation_metadata_populates_fields() -> None:
    content = """
## metadata
- **Preparation Conversation ID:** None
- **Implementation Conversation ID:** None
- **Retrospective Conversation ID:** None
- **Execution Logs Archive:**
  - Preparation Logs: None
  - Implementation Logs: None
  - Retrospective Logs: None
"""
    updated = update_preparation_metadata(
        task_content=content,
        task_id="TASK-999",
        conversation_id="conv-prep-5555",
    )
    assert "- **Preparation Conversation ID:** `conv-prep-5555`" in updated
    assert "- Preparation Logs: [TASK-999-preparation-logs.zip](./TASK-999-preparation-logs.zip)" in updated
