"""Unit tests for CDE-PYT-022 ExplicitLfLineEndingRule."""

from __future__ import annotations

from pathlib import Path

from tools.ase_compliance.builtin_rules.code.line_endings import ExplicitLfLineEndingRule
from tools.ase_compliance.core.context import ProjectContext


def _run_rule_on_snippet(*, tmp_path: Path, rel_path: str, code: str) -> list[str]:
    """Write a snippet under tmp_path/rel_path and return CDE-PYT-022 violation messages."""
    target = tmp_path / rel_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(code, encoding="utf-8", newline="\n")
    rule = ExplicitLfLineEndingRule()
    violations = rule.check_project(context=ProjectContext(workspace_root=tmp_path, all_files=[]))
    return [v.message for v in violations]


def test_write_text_requires_explicit_lf_newline(tmp_path: Path) -> None:
    """Path.write_text without newline='\\n' or with CRLF is flagged."""
    bad_msgs = _run_rule_on_snippet(
        tmp_path=tmp_path,
        rel_path="tools/gen.py",
        code=(
            "from pathlib import Path\n"
            'Path("a.md").write_text("hi", encoding="utf-8")\n'
            'Path("b.md").write_text("hi", encoding="utf-8", newline="\\r\\n")\n'
        ),
    )
    assert len(bad_msgs) == 2
    assert all("CDE-PYT-022-C-01" in m for m in bad_msgs)


def test_write_text_with_lf_newline_passes(tmp_path: Path) -> None:
    """Path.write_text with newline='\\n' passes cleanly."""
    msgs = _run_rule_on_snippet(
        tmp_path=tmp_path,
        rel_path="scripts/gen.py",
        code='from pathlib import Path\nPath("a.md").write_text("hi", encoding="utf-8", newline="\\n")\n',
    )
    assert msgs == []


def test_text_mode_open_write_and_exemptions(tmp_path: Path) -> None:
    """Text-mode open('w'/'a') requires newline='\\n' or ''; binary, read, and non-mode args are exempt."""
    msgs = _run_rule_on_snippet(
        tmp_path=tmp_path,
        rel_path=".agents/skills/demo/scripts/run.py",
        code=(
            "from pathlib import Path\n"
            'open("bad1.txt", "w", encoding="utf-8")\n'
            'Path("bad2.txt").open(mode="a", encoding="utf-8")\n'
            'Path("bad3.txt").open("w", encoding="utf-8")\n'
            'Path("ok_pos.txt").open("w", encoding="utf-8", newline="\\n")\n'
            'open("ok_lf.txt", "w", encoding="utf-8", newline="\\n")\n'
            'open("ok_csv.csv", "w", encoding="utf-8", newline="")\n'
            'open("ok_bin.bin", "wb")\n'
            'open("ok_read.txt", "r", encoding="utf-8")\n'
            'open("ok_default.txt", encoding="utf-8")\n'
            'Image.open("wall.png")\n'
        ),
    )
    assert len(msgs) == 3
    assert all("CDE-PYT-022-C-02" in m for m in msgs)
