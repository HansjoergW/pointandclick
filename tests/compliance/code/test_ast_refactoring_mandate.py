"""Compliance test for CDE-PYT-017: Semantic AST Refactoring Mandate."""

from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[3]


@pytest.mark.compliance("CDE-PYT-017-C-01")
def test_cde_pyt_017_ast_refactoring_tooling_and_skills_exist() -> None:
    """Verify that the AST refactoring script, skill, guidelines, and rope dependency exist."""
    # 1. Check helper script
    script_path = PROJECT_ROOT / ".agents" / "skills" / "refactor-symbol" / "scripts" / "refactor_symbol.py"
    assert script_path.exists(), ".agents/skills/refactor-symbol/scripts/refactor_symbol.py must exist"

    # 2. Check skill
    skill_path = PROJECT_ROOT / ".agents" / "skills" / "refactor-symbol" / "SKILL.md"
    assert skill_path.exists(), ".agents/skills/refactor-symbol/SKILL.md must exist"

    # 3. Check guideline
    guideline_path = PROJECT_ROOT / "docs" / "engineering" / "guidelines" / "code" / "python_coding_guideline.md"
    assert guideline_path.exists(), "python_coding_guideline.md must exist"
    content = guideline_path.read_text(encoding="utf-8")
    assert "CDE-PYT-017" in content, "CDE-PYT-017 rule must be present in python_coding_guideline.md"
    assert "refactor_symbol.py" in content, "refactor_symbol.py must be referenced in CDE-PYT-017"

    # 4. Check task template has mandatory guardrails
    template_path = PROJECT_ROOT / "docs" / "engineering" / "tasks" / "task_template.md"
    assert template_path.exists(), "task_template.md must exist"
    template_content = template_path.read_text(encoding="utf-8")
    assert "Mandatory Task Guardrails (Non-Negotiable)" in template_content, (
        "task_template.md must include Mandatory Task Guardrails"
    )
    assert "Semantic Symbol Refactoring" in template_content, (
        "task_template.md must include Semantic Symbol Refactoring guardrail"
    )
