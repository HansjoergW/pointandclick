"""Unit tests for P-ARC-LAY-012 IndexSynchronizationRule."""

from pathlib import Path
from unittest.mock import patch

from rules.compliance.architecture.index_sync import IndexSynchronizationRule

from tools.ase_compliance.core.context import ProjectContext


def test_index_sync_rule_metadata() -> None:
    rule = IndexSynchronizationRule()
    assert rule.metadata.id == "P-ARC-LAY-012"
    assert rule.metadata.category == "architecture"
    assert len(rule.metadata.checks) == 3


def test_index_sync_rule_passes_when_synced(tmp_path: Path) -> None:
    rule = IndexSynchronizationRule()
    context = ProjectContext.from_workspace(workspace_root=tmp_path)

    with (
        patch("pathlib.Path.exists", return_value=True),
        patch("tools.indexing.module_map.verify_module_map_sync", return_value=[]),
        patch("tools.indexing.code_index.verify_code_index_sync", return_value=[]),
        patch("tools.indexing.test_index.verify_test_index_sync", return_value=[]),
    ):
        violations = rule.check_project(context=context)
        assert not violations


def test_index_sync_rule_detects_missing_files(tmp_path: Path) -> None:
    rule = IndexSynchronizationRule()
    context = ProjectContext.from_workspace(workspace_root=tmp_path)

    with patch("pathlib.Path.exists", return_value=False):
        violations = rule.check_project(context=context)
        assert len(violations) == 3
        messages = [v.message for v in violations]
        assert any("module map" in m.lower() for m in messages)
        assert any("codebase index" in m.lower() for m in messages)
        assert any("test codebase index" in m.lower() for m in messages)


def test_index_sync_rule_detects_drift_errors(tmp_path: Path) -> None:
    rule = IndexSynchronizationRule()
    context = ProjectContext.from_workspace(workspace_root=tmp_path)

    with (
        patch("pathlib.Path.exists", return_value=True),
        patch("tools.indexing.module_map.verify_module_map_sync", return_value=["Drift in map"]),
        patch("tools.indexing.code_index.verify_code_index_sync", return_value=["Drift in code"]),
        patch("tools.indexing.test_index.verify_test_index_sync", return_value=["Drift in test"]),
    ):
        violations = rule.check_project(context=context)
        assert len(violations) == 3
        messages = [v.message for v in violations]
        assert any("Drift in map" in m for m in messages)
        assert any("Drift in code" in m for m in messages)
        assert any("Drift in test" in m for m in messages)
