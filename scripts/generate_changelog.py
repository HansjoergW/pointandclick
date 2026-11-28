import re
import subprocess
from pathlib import Path

archive_dir = Path("docs/engineering/tasks/archive")
task_files = sorted(archive_dir.glob("TASK-*.md"))

# Map filename to commit date
file_dates = {}
res = subprocess.run(
    [
        "git",
        "log",
        "--diff-filter=A",
        "--name-only",
        "--format=COMMIT:%ad",
        "--date=short",
        "--",
        "docs/engineering/tasks/archive/*.md",
    ],
    capture_output=True,
    text=True,
    check=False,
)
current_date = None
for line in res.stdout.splitlines():
    line = line.strip()
    if line.startswith("COMMIT:"):
        current_date = line.replace("COMMIT:", "")
    elif line.endswith(".md"):
        fname = Path(line).name
        if fname not in file_dates and current_date:
            file_dates[fname] = current_date

tasks_data = []
for p in task_files:
    content = p.read_text(encoding="utf-8")
    m_type = re.search(r"\*\*Task Type:\*\*\s*([^\n\r]+)", content)
    raw_type = m_type.group(1).strip().upper() if m_type else "FEATURE"

    m_title = re.search(r"# (TASK-\d+:[^\n\r]+)", content)
    title = m_title.group(1).strip() if m_title else p.stem
    clean_title = re.sub(r"^TASK-\d+:\s*", "", title)

    m_goal = re.search(r"### 1\. Goal\s*\n(.*?)(?=\n###|\n##|\Z)", content, re.DOTALL)
    goal = m_goal.group(1).strip().replace("\n", " ") if m_goal else ""
    first_sentence = goal.split(". ")[0] + "." if "." in goal else goal
    if len(first_sentence) > 130:
        first_sentence = first_sentence[:127] + "..."

    date = file_dates.get(p.name, "2026-08-01")

    cb_count = len(re.findall(r"- \[[ xX]\]", content))
    if cb_count > 15 or len(content.splitlines()) > 150:
        size = "Gross"
    elif cb_count > 7 or len(content.splitlines()) > 80:
        size = "Mittel"
    else:
        size = "Klein"

    is_feat = (
        "✨"
        if ("FEATURE" in raw_type or "DOC" in raw_type or "TEST" in raw_type)
        and "REFACTOR" not in raw_type
        and "BUG" not in raw_type
        else ""
    )
    is_refactor = (
        "🔄"
        if "REFACTOR" in raw_type
        or "ARCH" in raw_type
        or "CLEANUP" in raw_type
        or "ASSESSMENT" in raw_type
        else ""
    )
    is_bug = (
        "🐛" if "BUG" in raw_type or "FIX" in raw_type or "HOTFIX" in raw_type else ""
    )

    if not (is_feat or is_refactor or is_bug):
        if "fix" in p.name.lower() or "bug" in p.name.lower():
            is_bug = "🐛"
        elif "refactor" in p.name.lower() or "clean" in p.name.lower():
            is_refactor = "🔄"
        else:
            is_feat = "✨"

    tid = p.stem.split("-")[0] + "-" + p.stem.split("-")[1]
    tasks_data.append(
        {
            "date": date,
            "id": tid,
            "file": p.name,
            "title": clean_title,
            "desc": first_sentence,
            "is_feat": is_feat,
            "is_refactor": is_refactor,
            "is_bug": is_bug,
            "size": size,
        }
    )

tasks_data.sort(key=lambda x: int(x["id"].split("-")[1]))

output_lines = [
    "# Projekt-Entwicklungschronik (Archivierte Tasks)",
    "",
    "Diese Übersicht dokumentiert chronologisch aufsteigend die Meilensteine, Features, Refactorings und Fehlerbehebungen des Point & Click Adventure Projekts basierend auf allen archivierten Tasks.",
    "",
    "| Datum | Task | Feature | Refactoring | Bugfix | Umfang | Kurzbeschreibung |",
    "| :--- | :--- | :---: | :---: | :---: | :---: | :--- |",
]

for t in tasks_data:
    task_id = t["id"]
    filename = t["file"]
    link = f"[{task_id}](../tasks/archive/{filename})"
    desc = f"{t['title']}" if not t["desc"] else f"{t['title']}: {t['desc']}"
    desc_escaped = desc.replace("|", "/")
    output_lines.append(
        f"| {t['date']} | {link} | {t['is_feat']} | {t['is_refactor']} | {t['is_bug']} | {t['size']} | {desc_escaped} |"
    )

out_path = Path("docs/engineering/reports/project_changelog.md")
out_path.write_text("\n".join(output_lines) + "\n", encoding="utf-8", newline="\n")
print(f"Successfully generated {out_path} with {len(tasks_data)} tasks.")
