#!/usr/bin/env bash
# QA Check — Runs all quality checks for the Point & Click Adventure project.
#
# Usage:
#   ./run_qa.sh
#   bash run_qa.sh

set -o pipefail

SEPARATOR="========================================================================"
PASS="✓"
FAIL="✗"
RESULTS=()

run_check() {
    local name="$1"
    shift
    local cmd=("$@")

    echo ""
    echo "$SEPARATOR"
    echo "  $name"
    echo "$SEPARATOR"
    echo "  Command: ${cmd[*]}"
    echo ""

    "${cmd[@]}"
    local rc=$?

    if [ $rc -eq 0 ]; then
        echo ""
        echo "  → $name: PASSED $PASS"
        RESULTS+=("$PASS  $name")
    else
        echo ""
        echo "  → $name: FAILED $FAIL"
        RESULTS+=("$FAIL  $name")
    fi

    return $rc
}

echo ""
echo "$SEPARATOR"
echo "  Point & Click Adventure — QA Check"
echo "$SEPARATOR"

FAILED=0

run_check "Ruff Format Check" poetry run ruff format --check src/ tests/ || FAILED=$((FAILED + 1))
run_check "Ruff Lint Check"   poetry run ruff check src/ tests/          || FAILED=$((FAILED + 1))
run_check "Pyright Type Check" poetry run pyright src/                   || FAILED=$((FAILED + 1))
run_check "Pytest + Coverage" poetry run pytest tests/ -v --tb=short     || FAILED=$((FAILED + 1))

# --- Summary ---
echo ""
echo ""
echo "$SEPARATOR"
echo "  SUMMARY"
echo "$SEPARATOR"

for r in "${RESULTS[@]}"; do
    echo "  $r"
done

echo "$SEPARATOR"
if [ $FAILED -eq 0 ]; then
    echo "  All checks passed! $PASS"
else
    echo "  $FAILED check(s) failed."
fi
echo "$SEPARATOR"
echo ""
