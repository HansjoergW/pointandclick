"""Script to automatically migrate all markdown files under docs/ to have compliant YAML frontmatter (TASK-084)."""

import re
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DOCS_ROOT = PROJECT_ROOT / "docs"


def parse_existing_frontmatter(content: str) -> tuple[dict[str, Any] | None, str]:
    """Parse existing YAML frontmatter if present and return (frontmatter_dict, remaining_body)."""
    match = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n(.*)$", content, re.DOTALL)
    if not match:
        return (None, content)

    raw_lines = match.group(1).splitlines()
    body = match.group(2)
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
                inner = val[1:-1].strip()
                items = [x.strip().strip("\"'") for x in inner.split(",") if x.strip()] if inner else []
                data[key] = items
                current_list_key = None
            elif not val:
                data[key] = []
                current_list_key = key
            else:
                data[key] = val.strip("\"'")
                current_list_key = None

    return (data, body)


def extract_task_metadata(file_path: Path, content: str) -> dict[str, Any]:
    """Extract metadata from task markdown structure (# TASK-XXX: Title ... ## metadata ...)."""
    title_match = re.search(r"^#\s+(TASK-\d+):\s*(.+)$", content, re.MULTILINE)
    task_num = "000"
    title = file_path.stem
    if title_match:
        task_num_str = title_match.group(1)
        task_num = task_num_str.replace("TASK-", "")
        title = title_match.group(2).strip()

    task_id = f"TASK-{task_num.zfill(3)}"

    # Determine status
    status = "completed" if "archive" in file_path.as_posix() else "in_progress"
    status_match = re.search(r"-\s+\*\*Status:\*\*\s*([A-Za-z_]+)", content)
    if status_match:
        raw_status = status_match.group(1).lower()
        if raw_status in [
            "completed",
            "active",
            "in_progress",
            "ready_to_implement",
            "under_review",
            "planned",
            "approved",
        ]:
            status = raw_status

    # Determine task_type
    task_type = "REFACTORING"
    type_match = re.search(r"-\s+\*\*Task Type:\*\*\s*([A-Za-z_]+)", content)
    if type_match:
        task_type = type_match.group(1).strip()

    # Determine conversation_id
    conv_id = ""
    conv_match = re.search(r"-\s+\*\*Conversation ID:\*\*\s*`?([a-zA-Z0-9_-]+)`?", content)
    if conv_match:
        conv_id = conv_match.group(1).strip()

    # Extract goal/description
    description = f"Task {task_id}: {title}."
    goal_match = re.search(r"### 1\.\s+Goal\s*\n(.*?)(?=\n###|\n##|\Z)", content, re.DOTALL)
    if goal_match:
        raw_goal = goal_match.group(1).strip()
        clean_goal = re.sub(r"\s+", " ", raw_goal)
        if clean_goal and not clean_goal.startswith("[") and not clean_goal.startswith("<!--"):
            description = clean_goal[:200].strip()
            if not description.endswith("."):
                description += "."

    # Derive tags from slug & title
    slug_words = [
        w.lower()
        for w in re.findall(r"[A-Za-z0-9]+", file_path.stem)
        if w.lower() not in ["task", "the", "and", "or", "in", "to", "for", "with", "of", "a", "an"] and not w.isdigit()
    ]
    tags = list(dict.fromkeys(["task", task_type.lower()] + slug_words))[:6]

    frontmatter: dict[str, Any] = {
        "id": task_id,
        "title": title,
        "type": "task",
        "status": status,
        "task_type": task_type,
        "description": description,
        "tags": tags,
    }
    if conv_id:
        frontmatter["conversation_id"] = conv_id

    return frontmatter


def serialize_frontmatter(fm: dict[str, Any]) -> str:
    """Serialize dictionary into YAML frontmatter string."""
    lines = ["---"]
    for k, v in fm.items():
        if isinstance(v, list):
            items_str = ", ".join(f'"{x}"' if ":" in x or "#" in x else str(x) for x in v)
            lines.append(f"{k}: [{items_str}]")
        elif isinstance(v, dict):
            lines.append(f"{k}:")
            for sub_k, sub_v in v.items():
                lines.append(f"  {sub_k}: {sub_v}")
        else:
            v_str = str(v)
            if any(ch in v_str for ch in [":", "#", "@", "`", "[", "]"]):
                lines.append(f'{k}: "{v_str}"')
            else:
                lines.append(f"{k}: {v_str}")
    lines.append("---")
    return "\n".join(lines)


def migrate_file(file_path: Path) -> None:
    """Migrate a single markdown file to standard frontmatter."""
    content = file_path.read_text(encoding="utf-8")
    existing_fm, body = parse_existing_frontmatter(content)
    if existing_fm is None:
        existing_fm = {}
        body = content

    rel_path = file_path.relative_to(PROJECT_ROOT).as_posix()
    stem = file_path.stem

    # Categorize by directory
    if "docs/engineering/tasks" in rel_path:
        new_fm = extract_task_metadata(file_path, content)
        for k, v in existing_fm.items():
            if k not in new_fm:
                new_fm[k] = v
    elif "docs/engineering/guidelines" in rel_path:
        sub_slug = stem.replace("_guideline", "").replace("_", "-").upper()
        doc_id = f"GDL-{sub_slug}"
        title = existing_fm.get("description", stem.replace("_", " ").title())
        desc = existing_fm.get("description", f"Engineering guidelines for {stem.replace('_', ' ')}.")
        tags = ["guidelines", "engineering"] + [
            w.lower() for w in stem.split("_") if w not in ["guideline", "guidelines"]
        ]
        new_fm = {
            "id": doc_id,
            "title": title,
            "type": "guideline",
            "status": "approved",
            "description": desc,
            "tags": list(dict.fromkeys(tags)),
            "enforcement": ["tool", "test", "agent"],
        }
        if "prefix" in existing_fm:
            new_fm["prefix"] = existing_fm["prefix"]
    elif "docs/domain" in rel_path:
        slug = stem.replace("_", "-").upper()
        doc_id = f"DOM-{slug}"
        title = stem.replace("_", " ").title()
        desc = f"Domain specification for {title}."
        if stem == "glossary":
            title = "Domain Glossary (Ubiquitous Language)"
            desc = "Single source of truth for all domain concepts and ubiquitous terms."
            tags = ["domain", "glossary", "ubiquitous-language", "terminology"]
        elif stem == "domain_rules":
            title = "Core Domain Rules & Policies"
            desc = "Core business policies, rules, and mathematical formulas of the game domain."
            tags = ["domain", "rules", "policies", "walkbox", "interaction"]
        else:
            tags = ["domain", stem]
        new_fm = {
            "id": doc_id,
            "title": title,
            "type": "domain",
            "status": "approved",
            "description": desc,
            "tags": tags,
        }
    elif "docs/product/architecture" in rel_path:
        sub_slug = stem.replace("_", "-").upper()
        doc_id = f"ARC-{sub_slug}"
        title = stem.replace("_", " ").title()
        desc = f"Architecture specification for {title}."
        tags = ["architecture", "subsystem"] + [w.lower() for w in stem.split("_")]
        new_fm = {
            "id": doc_id,
            "title": title,
            "type": "architecture",
            "status": "approved",
            "description": desc,
            "tags": list(dict.fromkeys(tags))[:6],
        }
    elif "docs/product/requirements" in rel_path:
        sub_slug = stem.replace("_", "-").upper()
        doc_id = f"REQ-{sub_slug}"
        title = stem.replace("_", " ").title()
        desc = f"Requirements specification for {title}."
        tags = ["requirements", "product"] + [w.lower() for w in stem.split("_")]
        new_fm = {
            "id": doc_id,
            "title": title,
            "type": "requirement",
            "status": "approved",
            "description": desc,
            "tags": list(dict.fromkeys(tags))[:6],
        }
    elif "docs/product/design" in rel_path or "docs/product/feature" in rel_path:
        sub_slug = stem.replace("_", "-").upper()
        doc_id = f"PRD-{sub_slug}"
        title = stem.replace("_", " ").title()
        desc = f"Product design and feature specification for {title}."
        tags = ["product", "feature", "design"] + [w.lower() for w in stem.split("_")]
        new_fm = {
            "id": doc_id,
            "title": title,
            "type": "prd",
            "status": "approved",
            "description": desc,
            "tags": list(dict.fromkeys(tags))[:6],
        }
    elif stem == "userguide":
        new_fm = {
            "id": "DOC-USERGUIDE",
            "title": "PACFramework Engine User Guide",
            "type": "userguide",
            "status": "approved",
            "description": "Comprehensive developer and creator user guide for building adventure games with PACFramework.",
            "tags": ["userguide", "engine", "framework", "tutorial", "architecture"],
        }
    else:
        sub_slug = stem.replace("_", "-").upper()
        doc_id = f"DOC-{sub_slug}"
        title = stem.replace("_", " ").title()
        desc = f"Documentation document for {title}."
        new_fm = {
            "id": doc_id,
            "title": title,
            "type": "general",
            "status": "approved",
            "description": desc,
            "tags": ["documentation", stem],
        }

    fm_str = serialize_frontmatter(new_fm)
    new_content = f"{fm_str}\n\n{body.lstrip()}"
    file_path.write_text(new_content, encoding="utf-8", newline="\n")
    print(f"Migrated: {rel_path} -> id: {new_fm['id']}")


def main() -> None:
    """Migrate all markdown files in docs/."""
    all_md = list(DOCS_ROOT.rglob("*.md"))
    print(f"Found {len(all_md)} markdown files under {DOCS_ROOT}")
    for md_file in all_md:
        migrate_file(md_file)
    print("Migration finished.")


if __name__ == "__main__":
    main()
