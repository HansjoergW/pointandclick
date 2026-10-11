"""Diagnostic output parsers for static analysis and test tools in the QA harness."""

import re


def parse_ruff_output(*, raw: str) -> str:
    """Parse ruff check or format output to extract actionable violation lines.

    Args:
        raw: Raw stdout/stderr string from ruff command.

    Returns:
        Filtered, concise violation listing.
    """
    if not raw.strip():
        return ""

    lines = raw.splitlines()
    violations: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        # Concise / standard ruff check format: file:line:col: RULE Message or RULE: Message
        if re.search(r"^.+:\d+:\d+:\s+([a-zA-Z0-9_-]+:?\s+.+)", stripped):
            violations.append(stripped)
        # Default verbose ruff format: rule-name: Message \n --> file:line:col
        elif re.search(r"^[a-zA-Z0-9_-]+:\s+.+", stripped) and i + 1 < len(lines):
            next_line = lines[i + 1].strip()
            if next_line.startswith("-->"):
                location = next_line.removeprefix("-->").strip()
                violations.append(f"{location}: {stripped}")
                i += 1
        # Ruff format check pattern: Would reformat: file.py or file would be reformatted
        elif stripped.startswith("Would reformat:"):
            violations.append(stripped)
        elif "would be reformatted" in stripped and not stripped.startswith("Found"):
            violations.append(stripped)
        i += 1

    return "\n".join(violations)


def parse_pyright_output(*, raw: str) -> str:
    """Parse pyright output to extract only error diagnostic lines and total summary.

    Args:
        raw: Raw stdout/stderr string from pyright command.

    Returns:
        Filtered error diagnostics.
    """
    if not raw.strip():
        return ""

    lines = raw.splitlines()
    errors: list[str] = []
    summary_line = ""

    for line in lines:
        stripped = line.strip()
        # Match error diagnostic lines: path:line:col - error: ...
        if " - error: " in stripped:
            errors.append(stripped)
        elif re.search(r"^\d+\s+errors?,\s+\d+\s+warnings?", stripped):
            summary_line = stripped

    if not errors and not summary_line:
        return ""

    result = list(errors)
    if summary_line and summary_line != "0 errors, 0 warnings, 0 informations":
        result.append(summary_line)
    return "\n".join(result)


def parse_pytest_functional_output(*, raw: str) -> str:
    """Parse functional pytest output to extract failures, assertions, and summary info.

    Eliminates progress dots, Pyglet deprecation warnings, and runtime spam.

    Args:
        raw: Raw stdout/stderr string from pytest command.

    Returns:
        Filtered failure details.
    """
    if not raw.strip():
        return ""

    lines = raw.splitlines()
    in_failures = False
    in_summary = False
    in_warnings = False

    failure_lines: list[str] = []
    summary_lines: list[str] = []

    for line in lines:
        stripped = line.strip()

        # Section boundaries: match headers like ================== FAILURES ==================
        if re.search(r"^=+\s+FAILURES\s+=+$", stripped) or re.search(r"^=+\s+ERRORS\s+=+$", stripped):
            in_failures = True
            in_warnings = False
            in_summary = False
            continue
        elif re.search(r"^=+\s+warnings summary\s+=+$", stripped):
            in_failures = False
            in_warnings = True
            in_summary = False
            continue
        elif re.search(r"^=+\s+short test summary info\s+=+$", stripped):
            in_failures = False
            in_warnings = False
            in_summary = True
            continue
        elif re.search(r"^=+\s+.+\s+=+$", stripped):
            # Other major section headers (e.g. session starts, passed/failed totals)
            in_failures = False
            in_warnings = False
            in_summary = False
            continue

        if in_failures and not in_warnings:
            failure_lines.append(line)
        elif in_summary:
            if stripped.startswith("FAILED ") or stripped.startswith("ERROR "):
                summary_lines.append(stripped)

    # Combine failure details and summary
    parts: list[str] = []
    clean_failures = "\n".join(failure_lines).strip()
    clean_summary = "\n".join(summary_lines).strip()

    if clean_failures:
        parts.append(clean_failures)
    if clean_summary:
        parts.append(clean_summary)

    return "\n\n".join(parts)


def parse_pytest_compliance_output(*, raw: str) -> str:
    """Parse compliance test output, extracting actionable rule violations while stripping pytest boilerplates.

    Filters out internal pytest assertion frames (like '> assert not all_violations', 'E AssertionError:')
    and presents structured rule violation blocks ([RULE-ID] ... Problem: ... Fix: ...).

    Args:
        raw: Raw stdout/stderr string from pytest compliance command.

    Returns:
        Filtered actionable compliance violations.
    """
    if not raw.strip():
        return ""

    lines = raw.splitlines()
    in_failures = False
    in_summary = False

    violation_lines: list[str] = []
    summary_lines: list[str] = []

    for line in lines:
        stripped = line.strip()

        # Section boundaries
        if re.search(r"^=+\s+FAILURES\s+=+$", stripped) or re.search(r"^=+\s+ERRORS\s+=+$", stripped):
            in_failures = True
            in_summary = False
            continue
        elif re.search(r"^=+\s+warnings summary\s+=+$", stripped):
            in_failures = False
            in_summary = False
            continue
        elif re.search(r"^=+\s+short test summary info\s+=+$", stripped):
            in_failures = False
            in_summary = True
            continue
        elif re.search(r"^=+\s+.+\s+=+$", stripped):
            in_failures = False
            in_summary = False
            continue

        if in_failures:
            # Strip standard pytest test name underlines and python assertion frames
            if re.match(r"^_{3,}\s+test_\w+\s+_{3,}$", stripped):
                violation_lines.append(f"FAILED CHECK: {stripped.strip('_ ')}")
                continue
            if stripped.startswith("E   AssertionError:") or stripped.startswith("AssertionError:"):
                msg = re.sub(r"^(?:E\s+)?AssertionError:\s*", "", stripped)
                if msg:
                    violation_lines.append(msg)
                continue
            if stripped.startswith("E   ") or stripped.startswith("> "):
                content = re.sub(r"^(?:E\s{1,4}|>\s{1,4})", "", line)
                if any(k in content for k in ("[", "Problem:", "Fix:", "Rule doc:", "Violations:াদে")):
                    violation_lines.append(content)
                continue
            # Keep raw violation lines if they contain structured rules or details
            if any(stripped.startswith(k) for k in ("[", "Problem:", "Fix:", "Rule doc:")) or "violations:" in stripped:
                violation_lines.append(line)
        elif in_summary:
            if stripped.startswith("FAILED ") or stripped.startswith("ERROR "):
                summary_lines.append(stripped)

    parts: list[str] = []
    clean_violations = "\n".join(violation_lines).strip()
    clean_summary = "\n".join(summary_lines).strip()

    if clean_violations:
        parts.append(clean_violations)
    if clean_summary:
        parts.append(clean_summary)

    # Fallback to functional parser if compliance heuristics extracted nothing
    if not parts:
        return parse_pytest_functional_output(raw=raw)

    return "\n\n".join(parts)


# Backwards compatibility alias
parse_pytest_output = parse_pytest_functional_output


def parse_coverage_output(*, raw: str) -> str:
    """Parse pytest-cov output to extract under-threshold coverage reports.

    Args:
        raw: Raw stdout/stderr string from pytest command with coverage.

    Returns:
        Filtered coverage failure lines.
    """
    if not raw.strip():
        return ""

    lines = raw.splitlines()
    coverage_issues: list[str] = []
    fail_summary = ""

    for line in lines:
        stripped = line.strip()
        if "FAIL Required test coverage of" in stripped:
            fail_summary = stripped
        # Match table rows: Name Stmts Miss Cover Missing
        # Check if percentage is below 90%
        match = re.search(r"^(src/\S+)\s+\d+\s+\d+\s+(\d+)%\s*(.*)$", stripped)
        if match:
            cov_pct = int(match.group(2))
            if cov_pct < 90:
                missing = f" (Missing: {match.group(3)})" if match.group(3) else ""
                coverage_issues.append(f"{match.group(1)}: {cov_pct}%{missing}")

    if not fail_summary and not coverage_issues:
        return ""

    result: list[str] = []
    if fail_summary:
        result.append(fail_summary)
    if coverage_issues:
        result.append("Files below 90% target:")
        result.extend(f"  - {issue}" for issue in coverage_issues)
    return "\n".join(result)
