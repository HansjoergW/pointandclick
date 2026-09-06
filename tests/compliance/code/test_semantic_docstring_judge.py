"""Compliance test using an AI-as-a-Judge / SubAgent harness to evaluate semantic docstring depth.

This test implements the ASE Framework SubAgent Judge Pattern:
1. Static Extraction of docstrings from critical core framework interfaces.
2. Multi-tier Invocation of an isolated AI Judge:
   - Tier 1: Antigravity Python SDK (`google.antigravity`) if available.
   - Tier 2: Antigravity CLI (`agy`) subprocess if present.
   - Tier 3: Direct Google GenAI API (`google.genai` / `GEMINI_API_KEY`) if configured.
   - Tier 4: Deterministic AST & lexical heuristic engine for offline CI / local runs without credentials.
3. Assertion on structured JSON output.
"""

import ast
import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[3]
SRC_DIR = PROJECT_ROOT / "src" / "pacframework"


def _extract_sample_docstrings() -> dict[str, str]:
    """Extract docstrings from critical core orchestrators for semantic evaluation."""
    target_files = [
        SRC_DIR / "core" / "scene" / "scene_manager.py",
        SRC_DIR / "core" / "inventory" / "inventory_manager.py",
        SRC_DIR / "core" / "narrative" / "ink_runner.py",
    ]
    extracted: dict[str, str] = {}
    for target in target_files:
        if not target.exists():
            continue
        tree = ast.parse(target.read_text(encoding="utf-8"), filename=str(target))
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith("_"):
                doc = ast.get_docstring(node)
                if doc:
                    extracted[f"{target.stem}.{node.name}"] = doc.strip()
    return extracted


def _evaluate_via_antigravity_sdk(*, docstrings: dict[str, str]) -> dict[str, Any] | None:
    """Attempts evaluation via the official google.antigravity Python SDK if installed."""
    try:
        import asyncio

        from google.antigravity import Agent, LocalAgentConfig  # type: ignore

        prompt = (
            "You are an AI-as-a-Judge code quality evaluator. Evaluate these docstrings for semantic quality. "
            "Ensure none are tautological (simply repeating function names) and explain true intent. "
            "Respond ONLY with raw JSON: {'compliant': bool, 'violations': list[str]}\n\n"
            + json.dumps(docstrings, indent=2)
        )

        async def _run() -> str:
            config = LocalAgentConfig(system_instructions="You are a strict code quality judge.")
            async with Agent(config) as agent:
                response = await agent.chat(prompt)
                tokens = [token async for token in response]
                return "".join(tokens)

        raw_output = asyncio.run(_run())
        parsed = json.loads(raw_output)
        if isinstance(parsed, dict) and "compliant" in parsed:
            return parsed
    except Exception:
        return None
    return None


def _evaluate_via_agy_cli(*, docstrings: dict[str, str]) -> dict[str, Any] | None:
    """Attempts evaluation via the Antigravity CLI (agy) subprocess if installed."""
    agy_binary = shutil.which("agy") or shutil.which("antigravity")
    if not agy_binary:
        return None

    prompt = (
        "You are an AI-as-a-Judge code quality evaluator. Evaluate these docstrings for semantic quality. "
        "Ensure none are tautological (simply repeating function names) and explain true intent. "
        "Respond ONLY with raw JSON: {'compliant': bool, 'violations': list[str]}\n\n"
        + json.dumps(docstrings, indent=2)
    )

    try:
        result = subprocess.run(
            [agy_binary, "run", "--non-interactive", "--prompt", prompt],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        if result.returncode == 0 and result.stdout.strip():
            parsed = json.loads(result.stdout.strip())
            if isinstance(parsed, dict) and "compliant" in parsed:
                return parsed
    except Exception:
        return None
    return None


def _evaluate_via_gemini_api(*, docstrings: dict[str, str]) -> dict[str, Any] | None:
    """Attempts evaluation via direct Google GenAI API if API key is provided."""
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return None

    try:
        from google import genai  # type: ignore
        from google.genai import types  # type: ignore

        client = genai.Client(api_key=api_key)
        prompt = f"Evaluate these python docstrings: {json.dumps(docstrings)}"
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                system_instruction=(
                    "You are a strict code quality judge. Return JSON with keys: "
                    "'compliant' (bool) and 'violations' (list of strings explaining why any docstring fails)."
                ),
            ),
        )
        if response.text:
            parsed = json.loads(response.text)
            if isinstance(parsed, dict) and "compliant" in parsed:
                return parsed
    except Exception:
        return None
    return None


def _evaluate_via_deterministic_engine(*, docstrings: dict[str, str]) -> dict[str, Any]:
    """Deterministic AST & lexical heuristic engine for offline CI / local runs without credentials."""
    violations: list[str] = []

    for symbol, doc in docstrings.items():
        summary_line = doc.splitlines()[0].strip().rstrip(".")
        func_name = symbol.split(".")[-1]
        normalized_func = func_name.replace("_", " ").lower()

        # Check for tautological/lazy docstrings e.g. "Get scene gets the scene"
        if summary_line.lower() == normalized_func:
            violations.append(f"{symbol}: Tautological summary line '{summary_line}' simply repeats function name.")

        word_count = len(doc.split())
        if word_count < 4:
            violations.append(f"{symbol}: Docstring too brief ({word_count} words), lacks semantic explanation.")

    return {
        "compliant": len(violations) == 0,
        "evaluated_count": len(docstrings),
        "violations": violations,
        "engine": "deterministic_fallback",
    }


def _evaluate_docstrings_semantically(*, docstrings: dict[str, str]) -> dict[str, Any]:
    """Evaluates docstrings against semantic quality rules using multi-tier fallback orchestration."""
    # Tier 1: Antigravity SDK
    verdict = _evaluate_via_antigravity_sdk(docstrings=docstrings)
    if verdict is not None:
        return verdict

    # Tier 2: Antigravity CLI
    verdict = _evaluate_via_agy_cli(docstrings=docstrings)
    if verdict is not None:
        return verdict

    # Tier 3: Direct Google GenAI API
    verdict = _evaluate_via_gemini_api(docstrings=docstrings)
    if verdict is not None:
        return verdict

    # Tier 4: Deterministic fallback engine
    return _evaluate_via_deterministic_engine(docstrings=docstrings)


@pytest.mark.compliance(rule="CDE-PYT-016", check="CDE-PYT-016-C-02")
@pytest.mark.agent_judge
def test_subagent_judge_docstring_semantic_quality() -> None:
    """Verifies semantic quality and non-tautological explanations in core docstrings (AI-as-a-Judge)."""
    docstrings = _extract_sample_docstrings()
    assert len(docstrings) >= 5, f"Expected at least 5 core public functions for evaluation, found {len(docstrings)}"

    verdict = _evaluate_docstrings_semantically(docstrings=docstrings)

    assert verdict["compliant"] is True, (
        f"AI-as-a-Judge semantic quality check failed ({len(verdict.get('violations', []))} violations):\n"
        + "\n".join(verdict.get("violations", []))
    )
