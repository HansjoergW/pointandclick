"""Compliance test enforcing English language policy across all documentation (DOC-GEN-003)."""

import re
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
DOCS_ROOT = PROJECT_ROOT / "docs"

# Unambiguous German stopwords and function words that do not exist in English
GERMAN_STOPWORDS = {
    "und",
    "oder",
    "nicht",
    "für",
    "eine",
    "einer",
    "einen",
    "einem",
    "eines",
    "wird",
    "werden",
    "kann",
    "muss",
    "sollte",
    "sollen",
    "über",
    "dieser",
    "dieses",
    "diesem",
    "diesen",
    "diese",
    "auch",
    "wurde",
    "wurden",
    "beim",
    "zwischen",
    "durch",
    "sowie",
    "jedoch",
    "welche",
    "welcher",
    "welches",
    "bereits",
    "damit",
    "können",
    "müssen",
    "hierbei",
    "dabei",
    "unterstützt",
    "vollständig",
}

# Regex matching whole words
STOPWORD_REGEX = re.compile(r"\b(" + "|".join(re.escape(w) for w in sorted(GERMAN_STOPWORDS)) + r")\b", re.IGNORECASE)


def strip_code_blocks(content: str) -> list[tuple[int, str]]:
    """Strip fenced code blocks and inline code from markdown content while preserving line numbers.

    Returns a list of (line_number_1_based, stripped_line_content).
    """
    lines = content.splitlines()
    cleaned_lines: list[tuple[int, str]] = []
    in_code_block = False

    for idx, line in enumerate(lines, 1):
        stripped_line = line.strip()
        if stripped_line.startswith("```"):
            in_code_block = not in_code_block
            continue
        if in_code_block:
            continue

        # Strip inline code spans: `code`
        line_no_inline_code = re.sub(r"`[^`]+`", "", line)
        # Strip html comments: <!-- comment -->
        line_no_comments = re.sub(r"<!--.*?-->", "", line_no_inline_code)
        cleaned_lines.append((idx, line_no_comments))

    return cleaned_lines


@pytest.mark.compliance("DOC-GEN-003-C-01")
def test_all_documentation_is_in_english() -> None:
    """Verifies that all markdown documentation files under docs/ are written in English (DOC-GEN-003-C-01)."""
    md_files = [f for f in DOCS_ROOT.rglob("*.md") if f.is_file()]
    assert md_files, f"No markdown files found under {DOCS_ROOT}"

    violations: list[str] = []

    for md_file in sorted(md_files):
        rel_path = md_file.relative_to(PROJECT_ROOT).as_posix()
        if rel_path.startswith("docs/IdeasGathering/"):
            continue
        try:
            content = md_file.read_text(encoding="utf-8")
        except Exception as e:
            violations.append(f"{rel_path}: Failed to read file ({e})")
            continue

        lines_to_check = strip_code_blocks(content)
        file_violations: list[str] = []

        for line_num, line_text in lines_to_check:
            matches = STOPWORD_REGEX.findall(line_text)
            if matches:
                matched_words = ", ".join(sorted(set(matches)))
                preview = line_text.strip()[:80]
                file_violations.append(f"  L{line_num}: [{matched_words}] -> {preview}")

        if file_violations:
            violations.append(f"{rel_path} ({len(file_violations)} matches):\n" + "\n".join(file_violations[:10]))

    assert not violations, (
        f"English language policy violations found in {len(violations)} file(s) under docs/:\n\n"
        + "\n\n".join(violations[:25])
    )


@pytest.mark.compliance("DOC-GEN-003-C-02")
def test_all_skills_are_in_english() -> None:
    """Verifies that all markdown skill definitions under .agents/skills/ are written in English (DOC-GEN-003-C-02)."""
    skills_root = PROJECT_ROOT / ".agents" / "skills"
    md_files = [f for f in skills_root.rglob("*.md") if f.is_file()]
    assert md_files, f"No markdown skill files found under {skills_root}"

    violations: list[str] = []

    for md_file in sorted(md_files):
        rel_path = md_file.relative_to(PROJECT_ROOT).as_posix()
        try:
            content = md_file.read_text(encoding="utf-8")
        except Exception as e:
            violations.append(f"{rel_path}: Failed to read file ({e})")
            continue

        lines_to_check = strip_code_blocks(content)
        file_violations: list[str] = []

        for line_num, line_text in lines_to_check:
            # Strip quoted phrases (often used for user trigger utterances e.g. "wo stehen wir")
            line_no_quotes = re.sub(r'"[^"]+"', "", line_text)
            line_no_single_quotes = re.sub(r"'[^']+'", "", line_no_quotes)

            matches = STOPWORD_REGEX.findall(line_no_single_quotes)
            if matches:
                matched_words = ", ".join(sorted(set(matches)))
                preview = line_text.strip()[:80]
                file_violations.append(f"  L{line_num}: [{matched_words}] -> {preview}")

        if file_violations:
            violations.append(f"{rel_path} ({len(file_violations)} matches):\n" + "\n".join(file_violations[:10]))

    assert not violations, (
        f"English language policy violations found in {len(violations)} skill file(s) under .agents/skills/:\n\n"
        + "\n\n".join(violations[:25])
    )
