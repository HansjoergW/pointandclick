"""Rule: ARC-LAY-012 Repository Architecture & Test Index Synchronization."""

from tools.ase_compliance.core.context import ProjectContext
from tools.ase_compliance.core.rule import (
    CheckItem,
    ProjectRule,
    RuleMetadata,
    Severity,
    Violation,
)


class IndexSynchronizationRule(ProjectRule):
    """Enforces that module_map.md, code_index.json, and test_index.json are completely synchronized with disk."""

    metadata = RuleMetadata(
        id="ARC-LAY-012",
        title="Codebase and Test Index Synchronization",
        description="Architectural module map, code index, and test index must match the disk state exactly.",
        category="architecture",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="ARC-LAY-012-C-01",
                description="code_index.json exists and is synchronized with src/pacframework/.",
                check_type="Static",
                reference="IndexSynchronizationRule",
            ),
            CheckItem(
                id="ARC-LAY-012-C-02",
                description="module_map.md exists and is synchronized with src/.",
                check_type="Static",
                reference="IndexSynchronizationRule",
            ),
            CheckItem(
                id="CDE-TST-012-C-01",
                description="test_index.json exists and is synchronized with tests/.",
                check_type="Static",
                reference="IndexSynchronizationRule",
            ),
        ],
        rationale="Guarantees that AI agents and tools navigate an exact, zero-drift architectural model of the repository.",
        bad_example="# Outdated test_index.json with missing new tests or stale hashes",
        good_example="poetry run python scripts/update_code_index.py && poetry run python scripts/update_test_index.py",
    )

    def check_project(self, *, context: ProjectContext) -> list[Violation]:
        """Verify synchronization of module_map.md, code_index.json, and test_index.json."""
        violations: list[Violation] = []
        root_dir = context.workspace_root

        # 1. Module map sync
        try:
            from scripts.update_module_map import DEFAULT_MODULE_MAP_PATH, verify_module_map_sync

            map_path = root_dir / DEFAULT_MODULE_MAP_PATH
            if not map_path.exists():
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=DEFAULT_MODULE_MAP_PATH,
                        line=1,
                        column=1,
                        message="Architectural module map does not exist.",
                        severity=Severity.ERROR,
                        suggestion="Run 'poetry run python scripts/update_module_map.py' to generate it.",
                    )
                )
            else:
                errors = verify_module_map_sync(root_dir=root_dir)
                for err in errors:
                    violations.append(
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=DEFAULT_MODULE_MAP_PATH,
                            line=1,
                            column=1,
                            message=f"Module map desynchronized: {err}",
                            severity=Severity.ERROR,
                            suggestion="Run 'poetry run python scripts/update_module_map.py' to update it.",
                        )
                    )
        except Exception as e:
            violations.append(
                Violation(
                    rule_id=self.metadata.id,
                    file_path=root_dir,
                    line=1,
                    column=1,
                    message=f"Failed to verify module map: {e}",
                    severity=Severity.ERROR,
                )
            )

        # 2. Code index sync
        try:
            from scripts.update_code_index import DEFAULT_INDEX_PATH, verify_code_index_sync

            code_idx_path = root_dir / DEFAULT_INDEX_PATH
            if not code_idx_path.exists():
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=DEFAULT_INDEX_PATH,
                        line=1,
                        column=1,
                        message="Codebase index does not exist.",
                        severity=Severity.ERROR,
                        suggestion="Run 'poetry run python scripts/update_code_index.py' to generate it.",
                    )
                )
            else:
                errors = verify_code_index_sync(root_dir=root_dir)
                for err in errors:
                    violations.append(
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=DEFAULT_INDEX_PATH,
                            line=1,
                            column=1,
                            message=f"Code index desynchronized: {err}",
                            severity=Severity.ERROR,
                            suggestion="Run 'poetry run python scripts/update_code_index.py' to update it.",
                        )
                    )
        except Exception as e:
            violations.append(
                Violation(
                    rule_id=self.metadata.id,
                    file_path=root_dir,
                    line=1,
                    column=1,
                    message=f"Failed to verify code index: {e}",
                    severity=Severity.ERROR,
                )
            )

        # 3. Test index sync
        try:
            from scripts.update_test_index import DEFAULT_TEST_INDEX_PATH, verify_test_index_sync

            test_idx_path = root_dir / DEFAULT_TEST_INDEX_PATH
            if not test_idx_path.exists():
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=DEFAULT_TEST_INDEX_PATH,
                        line=1,
                        column=1,
                        message="Test codebase index does not exist.",
                        severity=Severity.ERROR,
                        suggestion="Run 'poetry run python scripts/update_test_index.py' to generate it.",
                    )
                )
            else:
                errors = verify_test_index_sync(root_dir=root_dir)
                for err in errors:
                    violations.append(
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=DEFAULT_TEST_INDEX_PATH,
                            line=1,
                            column=1,
                            message=f"Test index desynchronized: {err}",
                            severity=Severity.ERROR,
                            suggestion="Run 'poetry run python scripts/update_test_index.py' to update it.",
                        )
                    )
        except Exception as e:
            violations.append(
                Violation(
                    rule_id=self.metadata.id,
                    file_path=root_dir,
                    line=1,
                    column=1,
                    message=f"Failed to verify test index: {e}",
                    severity=Severity.ERROR,
                )
            )

        return violations
