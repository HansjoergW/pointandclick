"""Archival utility for discussion conversation logs."""

from __future__ import annotations

import argparse
import os
import sys
import zipfile
from pathlib import Path


def archive_logs(conversation_id: str, output_path: Path) -> bool:
    user_home = Path.home()
    potential_log_dirs = [
        user_home / ".gemini" / "antigravity" / "brain" / conversation_id / ".system_generated" / "logs",
        user_home / ".gemini" / "antigravity-ide" / "brain" / conversation_id / ".system_generated" / "logs",
        user_home / ".gemini" / "brain" / conversation_id / ".system_generated" / "logs",
    ]
    log_dir = next((p for p in potential_log_dirs if p.exists() and p.is_dir()), None)
    if not log_dir:
        sys.stderr.write(f"Log directory for conversation {conversation_id} not found.\n")
        return False

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zipf:
        for root, _, files in os.walk(log_dir):
            for file in files:
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, log_dir)
                zipf.write(full_path, rel_path)

    print(f"Successfully archived logs to {output_path} ({output_path.stat().st_size} bytes)")
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Archive conversation logs to zip")
    parser.add_argument("--conversation-id", required=True, help="Conversation ID to archive")
    parser.add_argument("--output", required=True, help="Target zip file path")
    args = parser.parse_args()

    success = archive_logs(args.conversation_id, Path(args.output))
    sys.exit(0 if success else 1)

