"""CLI script to audit codebase docstrings against semantic quality rules and update cache.

Usage:
    poetry run python scripts/audit_docstrings.py [--check] [--update] [--dry-run]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tests.tools.docstring_judge.test_semantic_judge import _evaluate_docstrings_semantically
from tools.docstring_judge.cache import (
    DEFAULT_CACHE_PATH,
    chunk_docstrings,
    compute_audit_delta,
    extract_public_docstrings,
    hash_docstring,
    load_audit_cache,
    save_audit_cache,
)

SRC_ROOTS = [
    REPO_ROOT / "src" / "pacframework",
    REPO_ROOT / "src" / "pacdesigner",
]


def evaluate_in_batches(
    *,
    docstrings: dict[str, str],
    batch_size: int = 20,
) -> tuple[bool, list[str]]:
    """Evaluates docstrings in chunked batches via the multi-tier semantic judge.

    Args:
        docstrings: Dictionary of symbol to docstring.
        batch_size: Batch size per judge invocation.

    Returns:
        Tuple of (all_passed, list_of_violations).
    """
    if not docstrings:
        return True, []

    all_violations: list[str] = []
    chunks = chunk_docstrings(docstrings=docstrings, batch_size=batch_size)

    for idx, chunk in enumerate(chunks, start=1):
        print(f"  Evaluating batch {idx}/{len(chunks)} ({len(chunk)} symbols)...")
        verdict = _evaluate_docstrings_semantically(docstrings=chunk)
        if not verdict.get("compliant", False):
            violations = verdict.get("violations", [])
            all_violations.extend(violations)

    return len(all_violations) == 0, all_violations


def run_audit(
    *,
    check_only: bool = False,
    update_cache: bool = False,
    cache_path: Path = DEFAULT_CACHE_PATH,
) -> int:
    """Executes docstring discovery, cache comparison, evaluation, and optional cache sync.

    Args:
        check_only: When True, only checks if all symbols are cached with matching hashes.
        update_cache: When True, updates cache with approved symbols on successful evaluation.
        cache_path: Path to JSON audit cache.

    Returns:
        Exit code: 0 on success, 1 on failure.
    """
    print(f"Scanning public interfaces across {len(SRC_ROOTS)} source roots...")
    extracted = extract_public_docstrings(src_roots=SRC_ROOTS, repo_root=REPO_ROOT)
    print(f"Discovered {len(extracted)} public symbols.")

    cache = load_audit_cache(cache_path=cache_path)
    print(f"Loaded {len(cache)} cached symbol records.")

    delta = compute_audit_delta(extracted=extracted, cache=cache)

    if check_only:
        if delta:
            print(f"\n[FAIL] Found {len(delta)} unverified or modified docstring(s) in codebase:")
            for sym in sorted(delta.keys())[:10]:
                state = "NEW" if sym not in cache else "MODIFIED"
                print(f"  - [{state}] {sym}")
            if len(delta) > 10:
                print(f"  ... and {len(delta) - 10} more.")
            print("\nPlease run: 'poetry run python scripts/audit_docstrings.py --update' to evaluate and sync cache.")
            return 1
        print("\n[PASS] All public docstrings are verified in audit cache.")
        return 0

    if not delta:
        print("\n[OK] No new or modified docstrings to audit. Cache is fully up-to-date.")
        return 0

    print(f"\nAuditing {len(delta)} new/modified docstring(s) across codebase...")
    success, violations = evaluate_in_batches(docstrings=delta, batch_size=20)

    if not success:
        print(f"\n[FAIL] Semantic docstring audit found {len(violations)} violation(s):")
        for v in violations:
            print(f"  - {v}")
        return 1

    print(f"\n[PASS] All {len(delta)} docstrings passed semantic quality audit.")

    if update_cache:
        # Build new complete cache: keep unchanged, update delta
        new_cache = dict(cache)
        for sym, doc in extracted.items():
            new_cache[sym] = hash_docstring(docstring=doc)
        # Prune deleted symbols no longer in extracted
        active_cache = {sym: h for sym, h in new_cache.items() if sym in extracted}
        save_audit_cache(symbols=active_cache, cache_path=cache_path)
        print(f"Successfully updated audit cache: {cache_path} ({len(active_cache)} symbols recorded).")
    else:
        print("Dry run complete. Use '--update' to write verified symbols to audit cache.")

    return 0


def main() -> None:
    """CLI entrypoint."""
    parser = argparse.ArgumentParser(description="Audit codebase docstrings and sync cache.")
    parser.add_argument("--check", action="store_true", help="Only check if all symbols are up-to-date in cache.")
    parser.add_argument("--update", action="store_true", help="Update cache with verified docstrings.")
    args = parser.parse_args()

    exit_code = run_audit(check_only=args.check, update_cache=args.update)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
