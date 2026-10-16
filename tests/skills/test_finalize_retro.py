"""Unit tests for finalize_retro script."""

from __future__ import annotations

import sys

from tests.support.paths import REPO_ROOT

RETRO_SCRIPTS_DIR = REPO_ROOT / ".agents" / "skills" / "finalize-retro" / "scripts"
if str(RETRO_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(RETRO_SCRIPTS_DIR))

from finalize_retro import (  # ruff: ignore[module-import-not-at-top-of-file]
    extract_retro_conversation_id,
    update_retro_metadata,
)


def test_extract_retro_conversation_id_from_metadata() -> None:
    content = """
## metadata
- **Preparation Conversation ID:** `conv-prep-1111`
- **Implementation Conversation ID:** `conv-impl-2222`
- **Retrospective Conversation ID:** `conv-retro-3333`
"""
    cid = extract_retro_conversation_id(content)
    assert cid == "conv-retro-3333"


def test_update_retro_metadata_populates_fields() -> None:
    content = """
## metadata
- **Preparation Conversation ID:** `conv-prep-1111`
- **Implementation Conversation ID:** `conv-impl-2222`
- **Retrospective Conversation ID:** None
- **Execution Logs Archive:**
  - Preparation Logs: [TASK-999-preparation-logs.zip](./TASK-999-preparation-logs.zip)
  - Implementation Logs: [TASK-999-logs.zip](./TASK-999-logs.zip)
  - Retrospective Logs: None
"""
    updated = update_retro_metadata(
        task_content=content,
        task_id="TASK-999",
        conversation_id="conv-retro-7777",
    )
    assert "- **Retrospective Conversation ID:** `conv-retro-7777`" in updated
    assert "- Retrospective Logs: [TASK-999-retro-logs.zip](./TASK-999-retro-logs.zip)" in updated
