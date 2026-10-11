"""Compliance tests for functional and unit test directory and file structure."""

from pathlib import Path

import pytest

from tests.support.paths import REPO_ROOT as PROJECT_ROOT

FUNCTIONAL_TESTS_DIR = PROJECT_ROOT / "tests" / "functional"
UNIT_TESTS_DIR = FUNCTIONAL_TESTS_DIR / "unit"
SRC_DIR = PROJECT_ROOT / "src"


@pytest.mark.compliance("CDE-TST-002-C-01")
def test_no_loose_tests_in_functional_root() -> None:
    """Verifies that no test_*.py files exist directly in the tests/functional/ root directory."""
    loose_tests = [p.name for p in FUNCTIONAL_TESTS_DIR.glob("test_*.py")]
    assert not loose_tests, (
        f"Loose test files found directly in '{FUNCTIONAL_TESTS_DIR.relative_to(PROJECT_ROOT)}': {loose_tests}. "
        "Move them into 'unit/', 'integration/', or 'e2e/'."
    )


@pytest.mark.compliance("CDE-TST-002-C-02")
def test_functional_subdirectories_whitelist() -> None:
    """Verifies that only whitelisted subdirectories exist directly under tests/functional/."""
    allowed_dirs = {"unit", "integration", "e2e", "support", "__pycache__"}
    if not FUNCTIONAL_TESTS_DIR.exists():
        return

    subdirs = {p.name for p in FUNCTIONAL_TESTS_DIR.iterdir() if p.is_dir()}
    disallowed = sorted(subdirs - allowed_dirs)
    assert not disallowed, (
        f"Forbidden directories directly under '{FUNCTIONAL_TESTS_DIR.relative_to(PROJECT_ROOT)}': {disallowed}. "
        f"Only {sorted(allowed_dirs - {'__pycache__'})} are permitted."
    )


@pytest.mark.compliance("CDE-TST-001-C-01")
def test_unit_tests_mirror_source_structure() -> None:
    """Verifies that each unit test under tests/functional/unit/ mirrors a valid module or package in src/."""
    assert UNIT_TESTS_DIR.exists(), f"Unit tests directory does not exist: {UNIT_TESTS_DIR}"

    violations: list[str] = []

    for test_file in UNIT_TESTS_DIR.rglob("*.py"):
        if test_file.name == "__init__.py":
            continue

        if not test_file.name.startswith("test_"):
            violations.append(f"Unit test file '{test_file.relative_to(UNIT_TESTS_DIR)}' does not start with 'test_'.")
            continue

        rel_to_unit = test_file.relative_to(UNIT_TESTS_DIR)
        stem_without_test = test_file.stem[5:]  # strip 'test_'

        # Check candidate source paths:
        # 1. Exact match: test_<modulename>.py -> <modulename>.py or <modulename>/__init__.py
        # 2. Subcase match: test_<modulename>_<subcase>.py -> find existing <candidate_prefix>.py in src/
        candidate_src_dir = SRC_DIR / rel_to_unit.parent

        matched = False
        if (candidate_src_dir / f"{stem_without_test}.py").exists() or (
            candidate_src_dir / stem_without_test / "__init__.py"
        ).exists():
            matched = True
        else:
            # Check for subcase: test_<modulename>_<subcase>.py
            parts = stem_without_test.split("_")
            for i in range(len(parts) - 1, 0, -1):
                base_name = "_".join(parts[:i])
                if (candidate_src_dir / f"{base_name}.py").exists():
                    matched = True
                    break
                if (candidate_src_dir / base_name / "__init__.py").exists():
                    matched = True
                    break

        if not matched:
            violations.append(
                f"Unit test '{rel_to_unit}' has no matching source module (or package) "
                f"under '{candidate_src_dir.relative_to(PROJECT_ROOT)}'"
            )

    assert not violations, "Unit tests do not strictly mirror source directory structure:\n" + "\n".join(violations)


@pytest.mark.compliance("CDE-TST-001-C-02")
def test_source_modules_have_mirrored_unit_tests() -> None:
    """Verifies that every non-init Python source module in src/pacframework/ has a mirrored unit test file."""
    framework_src = SRC_DIR / "pacframework"
    assert framework_src.exists(), f"Framework source directory not found: {framework_src}"

    missing_tests: list[str] = []

    for src_file in framework_src.rglob("*.py"):
        if src_file.name == "__init__.py":
            continue

        rel_path = src_file.relative_to(SRC_DIR)
        target_unit_dir = UNIT_TESTS_DIR / rel_path.parent
        expected_test_pattern = f"test_{src_file.stem}*.py"

        # Check if any matching test file exists (exact match or subcase like test_<module>_<subcase>.py)
        matching_tests = list(target_unit_dir.glob(expected_test_pattern))
        if not matching_tests:
            rel_target = target_unit_dir.relative_to(PROJECT_ROOT)
            missing_tests.append(
                f"Source module '{rel_path}' has no matching unit test under '{rel_target}' "
                f"(expected at least '{rel_target}/test_{src_file.stem}.py')"
            )

    assert not missing_tests, (
        f"Missing {len(missing_tests)} mirrored unit test file(s) for pacframework source modules:\n"
        + "\n".join(sorted(missing_tests))
    )


@pytest.mark.compliance("CDE-TST-003-C-01")
def test_integration_tests_naming_and_scope() -> None:
    """Verifies that integration tests reside under 'game/' or 'pacframework/' and follow test naming rules."""
    integration_dir = FUNCTIONAL_TESTS_DIR / "integration"
    if not integration_dir.exists():
        return

    violations: list[str] = []

    # 1. No loose test files directly in integration/ root
    loose_tests = [p.name for p in integration_dir.glob("*.py") if p.name != "__init__.py"]
    if loose_tests:
        violations.append(
            f"Loose integration tests found directly in '{integration_dir.relative_to(PROJECT_ROOT)}': {loose_tests}. "
            "Integration tests must be organized under top-level 'game/' or 'pacframework/' subdirectories."
        )

    # 2. All files in subdirectories must start with 'game/' or 'pacframework/' and test files start with 'test_'
    allowed_roots = {"game", "pacframework"}
    for test_file in integration_dir.rglob("*.py"):
        if test_file.name == "__init__.py":
            continue

        rel_path = test_file.relative_to(integration_dir)
        top_folder = rel_path.parts[0] if rel_path.parts else ""

        if top_folder not in allowed_roots:
            violations.append(
                f"Integration test '{rel_path}' is not located inside a valid top-level root package {allowed_roots}."
            )

        if not test_file.name.startswith("test_"):
            violations.append(f"Integration test file '{rel_path}' does not start with 'test_'.")

    assert not violations, "Integration test organization violations:\n" + "\n".join(violations)


def _get_module_imports_and_references(file_path: Path) -> tuple[dict[str, str], set[str]]:
    """Statically parse a Python file and return imported modules/symbols and referenced identifiers.

    Returns:
        tuple containing:
            - dict mapping imported local name -> original module/symbol path
            - set of all identifier names referenced in the file's AST bodies
    """
    import ast

    imported_names: dict[str, str] = {}
    referenced_identifiers: set[str] = set()

    with Path(file_path).open(encoding="utf-8") as f:
        try:
            tree = ast.parse(f.read(), filename=str(file_path))
        except SyntaxError:
            return {}, set()

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                local_name = alias.asname or alias.name
                imported_names[local_name] = alias.name
        elif isinstance(node, ast.ImportFrom) and node.module:
            for alias in node.names:
                local_name = alias.asname or alias.name
                imported_names[local_name] = f"{node.module}.{alias.name}"
        elif isinstance(node, ast.Name):
            referenced_identifiers.add(node.id)
        elif isinstance(node, ast.Attribute) and isinstance(node.attr, str):
            referenced_identifiers.add(node.attr)

    return imported_names, referenced_identifiers


@pytest.mark.compliance("CDE-TST-004-C-01")
def test_unit_tests_import_target_module() -> None:
    """Verifies that each unit test in tests/functional/unit/ imports and directly references its target module."""
    if not UNIT_TESTS_DIR.exists():
        return

    missing_imports: list[str] = []
    unreferenced_targets: list[str] = []

    for test_file in UNIT_TESTS_DIR.rglob("test_*.py"):
        rel_to_unit = test_file.relative_to(UNIT_TESTS_DIR)
        stem_without_test = test_file.stem[5:]

        # Derive expected candidate import prefixes
        # e.g. pacframework.core.scene.scene_manager
        parent_module_prefix = ".".join(rel_to_unit.parent.parts)
        exact_target = f"{parent_module_prefix}.{stem_without_test}" if parent_module_prefix else stem_without_test

        candidate_targets = [exact_target]
        parts = stem_without_test.split("_")
        for i in range(len(parts) - 1, 0, -1):
            base_name = "_".join(parts[:i])
            sub_target = f"{parent_module_prefix}.{base_name}" if parent_module_prefix else base_name
            candidate_targets.append(sub_target)

        imported_names, referenced_ids = _get_module_imports_and_references(test_file)

        # Match imported candidate targets
        matched_imports = {
            local_name: target_path
            for local_name, target_path in imported_names.items()
            if any(target_path == cand or target_path.startswith(f"{cand}.") for cand in candidate_targets)
        }

        if not matched_imports:
            missing_imports.append(
                f"Unit test '{rel_to_unit}' does not import its expected target module "
                f"(expected one of: {candidate_targets})"
            )
            continue

        # Verify that at least one of the imported target symbols is actively referenced in the AST body.
        # This prevents decorative imports that get stripped by 'ruff check --fix' during pre-checks.
        has_active_reference = any(local_name in referenced_ids for local_name in matched_imports)

        if not has_active_reference:
            unreferenced_targets.append(
                f"Unit test '{rel_to_unit}' imports target '{list(matched_imports.values())}' "
                f"as '{list(matched_imports.keys())}', but never references or invokes it in the test body.\n"
                "  --> Direct Action: Directly instantiate/invoke the target symbol in the test, "
                "or move this test to 'tests/functional/integration/' if testing purely via high-level facades."
            )

    errors = []
    if missing_imports:
        errors.append("Unit tests must import their target module under test:\n" + "\n".join(missing_imports))
    if unreferenced_targets:
        errors.append(
            "Unit tests must actively reference and invoke their imported target symbols:\n"
            + "\n".join(unreferenced_targets)
        )

    assert not errors, "\n\n".join(errors)


@pytest.mark.compliance("CDE-TST-006-C-01")
def test_integration_tests_scenario_documentation() -> None:
    """Verifies that all integration tests define a structured docstring matching the Scenario template."""
    import ast

    integration_dir = FUNCTIONAL_TESTS_DIR / "integration"
    if not integration_dir.exists():
        return

    required_sections = ["Scenario:", "Components:", "Given:", "When:", "Then:"]
    violations: list[str] = []

    for test_file in integration_dir.rglob("test_*.py"):
        rel_path = test_file.relative_to(integration_dir)
        with Path(test_file).open(encoding="utf-8") as f:
            try:
                tree = ast.parse(f.read(), filename=str(test_file))
            except SyntaxError as e:
                violations.append(f"Syntax error parsing '{rel_path}': {e}")
                continue

        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
                docstring = ast.get_docstring(node)
                if not docstring:
                    violations.append(f"Integration test '{rel_path}::{node.name}' has no docstring.")
                    continue

                missing_sections = [sec for sec in required_sections if sec not in docstring]
                if missing_sections:
                    violations.append(
                        f"Integration test '{rel_path}::{node.name}' docstring missing section(s): {missing_sections}"
                    )

    assert not violations, "Integration test scenario documentation violations:\n" + "\n".join(violations)


@pytest.mark.compliance("CDE-TST-007-C-01")
def test_functional_tests_resource_isolation() -> None:
    """Verifies that functional tests (unit/integration) do not directly reference production 'assets/' or 'data/'."""
    violations: list[str] = []

    for test_file in FUNCTIONAL_TESTS_DIR.rglob("test_*.py"):
        rel_path = test_file.relative_to(FUNCTIONAL_TESTS_DIR)
        with Path(test_file).open(encoding="utf-8") as f:
            content = f.read()

        # Check for hardcoded references to project root 'assets' or 'data'
        lines = content.splitlines()
        for idx, line in enumerate(lines, start=1):
            stripped = line.strip()
            if stripped.startswith("#"):
                continue

            if 'PROJECT_ROOT / "assets"' in line or 'PROJECT_ROOT / "data"' in line:
                violations.append(
                    f"{rel_path}:{idx} references production directory directly: '{stripped}'. "
                    "Use 'tests/resources/' or mock fixtures instead."
                )

    assert not violations, "Functional tests must isolate test resources in tests/resources/:\n" + "\n".join(violations)


@pytest.mark.compliance("CDE-TST-010-C-01")
def test_skill_tests_naming_and_isolation() -> None:
    """Verifies that tests under tests/skills/ follow test_*.py naming and do not reference production assets."""
    skill_tests_dir = PROJECT_ROOT / "tests" / "skills"
    if not skill_tests_dir.exists():
        return

    violations: list[str] = []
    for test_file in skill_tests_dir.rglob("*.py"):
        if test_file.name == "__init__.py":
            continue

        if not test_file.name.startswith("test_"):
            violations.append(f"Skill test file '{test_file.name}' does not start with 'test_'.")
            continue

        with Path(test_file).open(encoding="utf-8") as f:
            content = f.read()

        lines = content.splitlines()
        for idx, line in enumerate(lines, start=1):
            stripped = line.strip()
            if stripped.startswith("#"):
                continue
            if 'PROJECT_ROOT / "assets"' in line or 'PROJECT_ROOT / "data"' in line:
                violations.append(
                    f"{test_file.name}:{idx} directly references production assets/data: '{stripped}'. "
                    "Use temporary directories (tmp_path) or synthetic fixtures."
                )

    assert not violations, "Skill test structure and isolation violations:\n" + "\n".join(violations)


@pytest.mark.compliance("CDE-TST-012-C-01")
def test_no_scripts_tests_in_functional() -> None:
    """Verifies that no scripts directory exists under tests/functional/ and script tests reside in tests/scripts/."""
    functional_scripts_dir = PROJECT_ROOT / "tests" / "functional" / "scripts"
    assert not functional_scripts_dir.exists(), (
        f"Forbidden directory '{functional_scripts_dir.relative_to(PROJECT_ROOT)}' exists. "
        "Tests for general repository scripts must reside under 'tests/scripts/', "
        "and tests for agent skills must reside under 'tests/skills/'."
    )


@pytest.mark.compliance("CDE-TST-013-C-01")
def test_root_test_directory_whitelist() -> None:
    """Verifies that only whitelisted directories exist directly under tests/."""
    allowed_dirs = {"compliance", "functional", "scripts", "skills", "support", "tools", "__pycache__"}
    tests_root = PROJECT_ROOT / "tests"
    subdirs = {p.name for p in tests_root.iterdir() if p.is_dir()}
    disallowed = sorted(subdirs - allowed_dirs)
    assert not disallowed, (
        f"Forbidden directories directly under '{tests_root.relative_to(PROJECT_ROOT)}': {disallowed}. "
        f"Only {sorted(allowed_dirs - {'__pycache__'})} are permitted in tests/ root."
    )
