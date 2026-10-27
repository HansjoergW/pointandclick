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
from typing import Any

import pytest

from tests.compliance.support.docstring_cache import (
    DEFAULT_CACHE_PATH,
    compute_audit_delta,
    extract_public_docstrings,
    load_audit_cache,
)
from tests.support.paths import REPO_ROOT as PROJECT_ROOT

SRC_DIR = PROJECT_ROOT / "src" / "pacframework"
SRC_ROOTS = [
    PROJECT_ROOT / "src" / "pacframework",
    PROJECT_ROOT / "src" / "pacdesigner",
]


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

    placeholders = {"does stuff", "helper function", "placeholder", "todo", "do nothing"}

    for symbol, doc in docstrings.items():
        summary_line = doc.splitlines()[0].strip().rstrip(".")
        summary_lower = summary_line.lower()
        func_name = symbol.split(".")[-1]
        normalized_func = func_name.replace("_", " ").lower()

        # Check for placeholder docstrings
        if summary_lower in placeholders:
            violations.append(f"{symbol}: Placeholder summary line '{summary_line}' lacks semantic meaning.")

        # Check for exact repetition e.g. "update position" == "update position"
        if summary_lower == normalized_func:
            violations.append(f"{symbol}: Tautological summary line '{summary_line}' simply repeats function name.")

        # Check for tautological echo phrases: "update position updates the position", "process item processes item"
        words = normalized_func.split()
        if len(words) >= 2 and all(w in summary_lower for w in words):
            # If summary contains mostly the same words as func_name plus simple glue words
            summary_words = set(summary_lower.replace(",", " ").replace(".", " ").split())
            glue_words = {"the", "a", "an", "this", "that", "it", "its", "to", "for", "and", "is", "of", "or"}
            non_glue = summary_words - glue_words
            stem_words = {w.rstrip("s").rstrip("es").rstrip("ed").rstrip("ing") for w in words}
            non_glue_stems = {w.rstrip("s").rstrip("es").rstrip("ed").rstrip("ing") for w in non_glue}
            if non_glue_stems and non_glue_stems.issubset(stem_words):
                violations.append(f"{symbol}: Tautological description '{summary_line}' merely repeats function words.")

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


@pytest.mark.compliance(rule="CDE-PYT-016", check="CDE-PYT-016-C-03")
def test_docstring_cache_integrity() -> None:
    """Verifies that all public functions and methods in src/ exist in the audit cache with valid hashes."""
    if not DEFAULT_CACHE_PATH.exists():
        pytest.skip(
            f"Docstring audit cache does not exist yet at {DEFAULT_CACHE_PATH}. "
            "Run 'poetry run python scripts/audit_docstrings.py --update'."
        )

    extracted = extract_public_docstrings(src_roots=SRC_ROOTS, repo_root=PROJECT_ROOT)
    cache = load_audit_cache(cache_path=DEFAULT_CACHE_PATH)
    delta = compute_audit_delta(extracted=extracted, cache=cache)

    if delta:
        samples = [f"- {sym}" for sym in sorted(delta.keys())[:10]]
        message = (
            f"Found {len(delta)} unverified or modified docstring(s) in codebase:\n"
            + "\n".join(samples)
            + "\n\nPlease run: 'poetry run python scripts/audit_docstrings.py --update' to evaluate and sync cache."
        )
        pytest.fail(message)


@pytest.mark.compliance(rule="CDE-PYT-016", check="CDE-PYT-016-C-04")
def test_semantic_judge_detects_mutations() -> None:
    """Verifies that synthetic bad docstring mutations (tautological/placeholder) fail the judge."""
    synthetic_mutations = {
        # Exact repetition
        "pacframework.core.sample.update_position": "Update position.",
        # Tautological echo description
        "pacframework.core.sample.process_item": "Process item processes the item.",
        # Placeholder summary
        "pacframework.core.sample.calculate_bounds": "Does stuff.",
        # Brief lacking substance
        "pacframework.core.sample.clear_state": "Clear state helper.",
    }

    verdict = _evaluate_via_deterministic_engine(docstrings=synthetic_mutations)
    assert verdict["compliant"] is False, "Deterministic engine failed to flag synthetic docstring mutations."
    assert len(verdict["violations"]) >= 4, (
        f"Expected at least 4 mutation violations, got {len(verdict['violations'])}:\n"
        + "\n".join(verdict["violations"])
    )
