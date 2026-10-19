"""Compliance test for Markdown frontmatter standardization (DOC-GEN-002)."""

import re
from typing import Any

import pytest

from tests.support.paths import REPO_ROOT as PROJECT_ROOT

DOCS_ROOT = PROJECT_ROOT / "docs"

VALID_TYPES = {
    "domain",
    "guideline",
    "architecture",
    "prd",
    "requirement",
    "specification",
    "task",
    "userguide",
    "usecase",
    "general",
}

VALID_STATUSES = {
    "draft",
    "planned",
    "under_review",
    "ready_to_implement",
    "in_progress",
    "validating",
    "active",
    "approved",
    "completed",
    "deprecated",
}

VALID_TASK_TYPES = {
    "FEATURE_IMPLEMENTATION",
    "REFACTORING",
    "BUG_FIX",
    "HARNESS_OPTIMIZATION",
}


def parse_frontmatter_simple(content: str) -> dict[str, Any] | None:
    """Parse YAML frontmatter without external dependencies."""
    match = re.match(r"^---\r?\n(.*?)\r?\n---(?:\r?\n|$)", content, re.DOTALL)
    if not match:
        return None
    raw_lines = match.group(1).splitlines()
    data: dict[str, Any] = {}
    current_list_key: str | None = None

    for line in raw_lines:
        line_str = line.strip()
        if not line_str or line_str.startswith("#"):
            continue

        if line_str.startswith("- ") and current_list_key:
            item = line_str[2:].strip().strip("\"'")
            if isinstance(data.get(current_list_key), list):
                data[current_list_key].append(item)
            continue

        if ":" in line_str:
            key, val = line_str.split(":", 1)
            key = key.strip()
            val = val.strip()

            if val.startswith("[") and val.endswith("]"):
                # Inline list: [a, b, c]
                inner = val[1:-1].strip()
                items = [x.strip().strip("\"'") for x in inner.split(",") if x.strip()] if inner else []
                data[key] = items
                current_list_key = None
            elif not val:
                # Potential multi-line list start
                data[key] = []
                current_list_key = key
            else:
                data[key] = val.strip("\"'")
                current_list_key = None

    return data


def _validate_doc_frontmatter(
    *,
    rel_path: str,
    frontmatter: dict[str, Any],
) -> list[str]:
    """Validate mandatory base fields and values for a parsed frontmatter dict."""
    errors: list[str] = []
    for field in ["id", "title", "type", "status", "description", "tags"]:
        if field not in frontmatter:
            errors.append(f"{rel_path}: Missing mandatory frontmatter field '{field}'")

    doc_id = frontmatter.get("id")
    if not doc_id or not isinstance(doc_id, str) or not doc_id.strip():
        errors.append(f"{rel_path}: Field 'id' must be a non-empty string")

    doc_title = frontmatter.get("title")
    if not doc_title or not isinstance(doc_title, str) or not doc_title.strip():
        errors.append(f"{rel_path}: Field 'title' must be a non-empty string")

    doc_type = str(frontmatter.get("type", "")).lower()
    if doc_type not in VALID_TYPES:
        errors.append(f"{rel_path}: Field 'type' '{doc_type}' is invalid. Allowed: {sorted(VALID_TYPES)}")

    doc_status = str(frontmatter.get("status", "")).lower()
    if doc_status not in VALID_STATUSES:
        errors.append(f"{rel_path}: Field 'status' '{doc_status}' is invalid. Allowed: {sorted(VALID_STATUSES)}")

    doc_desc = frontmatter.get("description")
    if not doc_desc or not isinstance(doc_desc, str) or not doc_desc.strip():
        errors.append(f"{rel_path}: Field 'description' must be a non-empty string")

    doc_tags = frontmatter.get("tags")
    if not isinstance(doc_tags, list) or len(doc_tags) == 0:
        errors.append(f"{rel_path}: Field 'tags' must be a non-empty list of keywords")

    if doc_type == "task":
        if "task_type" not in frontmatter:
            errors.append(f"{rel_path}: Missing mandatory task field 'task_type' (DOC-TSK-002)")
        else:
            task_type = str(frontmatter.get("task_type", "")).strip()
            if task_type not in VALID_TASK_TYPES:
                errors.append(
                    f"{rel_path}: Field 'task_type' '{task_type}' is invalid. Allowed: {sorted(VALID_TASK_TYPES)}"
                )

    return errors


@pytest.mark.spec_compliance
@pytest.mark.compliance("DOC-GEN-002-C-01")
def test_all_docs_have_valid_frontmatter() -> None:
    """Verifies that all .md files under docs/ start with valid YAML frontmatter matching the base schema."""
    md_files = [f for f in DOCS_ROOT.rglob("*.md") if f.is_file()]

    assert md_files, f"No markdown files found under {DOCS_ROOT}"

    errors: list[str] = []

    for md_file in md_files:
        rel_path = md_file.relative_to(PROJECT_ROOT).as_posix()
        if rel_path.startswith("docs/IdeasGathering/"):
            continue
        try:
            content = md_file.read_text(encoding="utf-8")
        except Exception as e:
            errors.append(f"{rel_path}: Failed to read file ({e})")
            continue

        frontmatter = parse_frontmatter_simple(content)
        if frontmatter is None:
            errors.append(f"{rel_path}: Missing or malformed YAML frontmatter block at start of file")
            continue

        errors.extend(_validate_doc_frontmatter(rel_path=rel_path, frontmatter=frontmatter))

    assert not errors, f"Frontmatter compliance failures ({len(errors)}):\n" + "\n".join(errors[:30])


@pytest.mark.compliance("DOC-TSK-002-C-01")
def test_tasks_have_standardized_task_type() -> None:
    """Verifies that all task documents define a valid task_type adhering to DOC-TSK-002."""
    tasks_dir = DOCS_ROOT / "engineering" / "tasks"
    task_files = [f for f in tasks_dir.rglob("*.md") if f.is_file() and not f.name.endswith(".zip")]

    assert task_files, f"No task markdown files found under {tasks_dir}"

    errors: list[str] = []

    for task_file in task_files:
        rel_path = task_file.relative_to(PROJECT_ROOT).as_posix()
        try:
            content = task_file.read_text(encoding="utf-8")
        except Exception as e:
            errors.append(f"{rel_path}: Failed to read file ({e})")
            continue

        frontmatter = parse_frontmatter_simple(content)
        if frontmatter is None:
            errors.append(f"{rel_path}: Missing or malformed YAML frontmatter block")
            continue

        doc_type = frontmatter.get("type")
        if doc_type != "task":
            continue

        if "task_type" not in frontmatter:
            errors.append(f"{rel_path}: Missing mandatory task field 'task_type' (DOC-TSK-002)")
        else:
            task_type = str(frontmatter.get("task_type", "")).strip()
            if task_type not in VALID_TASK_TYPES:
                errors.append(
                    f"{rel_path}: Field 'task_type' '{task_type}' is invalid. Allowed: {sorted(VALID_TASK_TYPES)}"
                )

    assert not errors, f"Task type compliance failures ({len(errors)}):\n" + "\n".join(errors[:30])
