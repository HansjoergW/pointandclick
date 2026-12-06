"""Unit tests for live project snapshot collectors in tools.task_efficiency.dashboard.project_stats."""

from __future__ import annotations

import json
from pathlib import Path

from tools.task_efficiency.dashboard.project_stats import collect_project_stats


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def test_collect_project_stats_counts_codebase_and_excludes_reports_and_pycache(tmp_path: Path) -> None:
    """Verifies LOC/file snapshots across framework, designer, tests, tools, and docs exclusions."""
    _write(tmp_path / "src" / "pacframework" / "core.py", "a = 1\nb = 2\n")
    _write(tmp_path / "src" / "pacdesigner" / "app.py", "x = 1\ny = 2\nz = 3\n")
    _write(tmp_path / "tests" / "functional" / "unit" / "test_core.py", "def test_x():\n    assert True\n")
    _write(tmp_path / "tools" / "helper.py", "print(1)\n")
    _write(tmp_path / "tools" / "__pycache__" / "ignored.py", "ignored = 1\n" * 10)

    # Docs: count .md, exclude docs/engineering/reports and non-.md files
    _write(tmp_path / "docs" / "domain" / "glossary.md", "# Glossary\nLine 2\n")
    _write(tmp_path / "docs" / "engineering" / "reports" / "task_efficiency_table.md", "ignored\n" * 50)
    _write(tmp_path / "docs" / "engineering" / "reports" / "task_efficiency_dashboard.html", "<html></html>\n" * 50)
    _write(tmp_path / "docs" / "engineering" / "tasks" / "archive" / "TASK-001-logs.zip", "binary\n")

    stats = collect_project_stats(repo_root=tmp_path)
    cb = stats["codebase"]
    assert cb["framework_files"] == 1
    assert cb["framework_loc"] == 2
    assert cb["designer_files"] == 1
    assert cb["designer_loc"] == 3
    assert cb["module_count"] == 2
    assert cb["src_total_loc"] == 5
    assert cb["tests_files"] == 1
    assert cb["tests_loc"] == 2
    assert cb["tools_files"] == 1
    assert cb["tools_loc"] == 1
    assert cb["docs_files"] == 1
    assert cb["docs_loc"] == 2


def test_collect_project_stats_parses_test_index_backlog_and_lessons(tmp_path: Path) -> None:
    """Verifies test suite counts, active/planned/archived task backlog, and lessons learned counts."""
    test_index = {
        "tests": {
            "tests/functional/unit/core/test_a.py": {"compliance_rules": [], "test_cases": ["t1", "t2"]},
            "tests/functional/e2e/pacframework/test_uc.py": {"compliance_rules": [], "test_cases": ["e1"]},
            "tests/compliance/test_rules.py": {"compliance_rules": ["CDE-001"], "test_cases": ["c1", "c2", "c3"]},
            "tests/tools/task_efficiency/test_db.py": {"compliance_rules": [], "test_cases": ["o1"]},
        }
    }
    _write(tmp_path / "docs" / "product" / "architecture" / "test_index.json", json.dumps(test_index))

    _write(
        tmp_path / "docs" / "engineering" / "tasks" / "active" / "TASK-295-dashboard.md",
        "---\nid: TASK-295\ntitle: Dashboard Overhaul\ntask_type: HARNESS_OPTIMIZATION\n---\n# Body\n",
    )
    _write(
        tmp_path / "docs" / "engineering" / "tasks" / "planned" / "TASK-216-scaling.md",
        "---\nid: TASK-216\ntitle: Global Scaling\ntask_type: FEATURE_IMPLEMENTATION\n---\n# Body\n",
    )
    _write(tmp_path / "docs" / "engineering" / "tasks" / "archive" / "TASK-294-cutscene.md", "# Done\n")

    _write(
        tmp_path / "docs" / "engineering" / "lessons_learned.md",
        (
            "### LL-001: Foo\n- **Status:** [ACTIVE] | **Occurrences:** 1\n"
            "### LL-002: Bar\n- **Status:** [ESCALATE] | **Occurrences:** 4\n"
            "### LL-003: Baz\n- **Status:** [GRADUATED] | **Occurrences:** 6\n"
        ),
    )

    stats = collect_project_stats(repo_root=tmp_path)
    assert stats["tests"] == {"unit": 2, "compliance": 3, "e2e": 1, "other": 1, "total": 7}

    backlog = stats["backlog"]
    assert backlog["archived_count"] == 1
    assert len(backlog["active_tasks"]) == 1
    assert backlog["active_tasks"][0] == {
        "task_id": "TASK-295",
        "title": "Dashboard Overhaul",
        "task_type": "HARNESS_OPTIMIZATION",
        "category": "harness",
        "status": "ACTIVE",
    }
    assert len(backlog["planned_tasks"]) == 1
    assert backlog["planned_tasks"][0]["task_id"] == "TASK-216"
    assert backlog["planned_tasks"][0]["category"] == "framework"

    assert stats["lessons_learned"] == {"active_count": 2, "escalate_count": 1}


def test_collect_project_stats_handles_missing_directories(tmp_path: Path) -> None:
    """Verifies safe zeroed defaults on an empty directory without raising."""
    stats = collect_project_stats(repo_root=tmp_path)
    assert stats["codebase"]["src_total_loc"] == 0
    assert stats["tests"]["total"] == 0
    assert stats["backlog"]["active_tasks"] == []
    assert stats["backlog"]["planned_tasks"] == []
    assert stats["lessons_learned"] == {"active_count": 0, "escalate_count": 0}
