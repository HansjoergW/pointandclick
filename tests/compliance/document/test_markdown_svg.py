"""Compliance tests for SVG embedding in markdown files."""

import re
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent


@pytest.mark.compliance("DOC-GEN-001-C-01")
def test_markdown_svg_rules() -> None:
    """Verifies that markdown files follow the DOC-GEN-001 SVG embedding guidelines:

    1. SVG graphics are directly embedded (not wrapped inside code blocks).
    2. No blank/empty lines exist inside the <svg>...</svg> tags.
    """
    md_files = list(PROJECT_ROOT.glob("**/*.md"))
    # Exclude virtual environment, cache, engineering guidelines, and domain docs
    md_files = [
        f
        for f in md_files
        if ".venv" not in f.parts
        and ".pytest_cache" not in f.parts
        and "docs/engineering" not in f.as_posix()
        and "docs/domain" not in f.as_posix()
        and ".agents" not in f.parts
    ]

    for md_path in md_files:
        with Path(md_path).open(encoding="utf-8") as f:
            content = f.read()

        # Rule 1: SVG inside code blocks
        # Match fenced code blocks starting with ``` and find if they contain <svg
        code_blocks = re.findall(r"```[a-zA-Z0-9]*\n(.*?)\n```", content, re.DOTALL)
        for block in code_blocks:
            if "<svg" in block:
                pytest.fail(
                    f"Markdown file {md_path.relative_to(PROJECT_ROOT)} contains an SVG graphic "
                    "wrapped inside a code block. SVGs must be embedded directly as HTML tags."
                )

        # Rule 2: Blank/empty lines inside <svg>...</svg>
        # Find all occurrences of <svg ... </svg>
        svg_matches = re.finditer(r"<svg.*?>.*?</svg>", content, re.DOTALL)
        for match in svg_matches:
            svg_content = match.group(0)
            lines = svg_content.splitlines()
            for line_no, line in enumerate(lines, 1):
                if not line.strip():
                    # Get context line details
                    snippet = "\n".join(lines[max(0, line_no - 3) : min(len(lines), line_no + 2)])
                    pytest.fail(
                        f"Markdown file {md_path.relative_to(PROJECT_ROOT)} contains a blank/empty line "
                        f"inside the <svg> tag. Context:\n{snippet}"
                    )
