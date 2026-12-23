"""End-to-end tests for pacdesigner workspace lifecycle and preview staging."""

from pathlib import Path

import pytest
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-006")
@pytest.mark.feature("F-DSN-PROJECT-IO-004", hash="3f629")
@pytest.mark.feature("F-DSN-PROJECT-IO-005", hash="eeec1")
@pytest.mark.feature("F-DSN-PROJECT-IO-006", hash="288a6")
@pytest.mark.spec("F-DSN-PROJECT-IO-006-C-002")
def test_e2e_workspace_session_and_staging(
    designer_driver: DesignerAppDriver,
    designer_sandbox: Path,
) -> None:
    """Verify workspace initialization, live dirty preview staging, real UI save cleanup, and window close."""
    driver = designer_driver
    context = driver.context

    # Step 1: Verify project root and initial workspace creation
    driver.step(description="Step 1: Verify workspace initialization in project root")
    coord = driver.window.workspace_coordinator
    assert coord.workspace_manager is not None
    assert coord.staging_manager is not None
    assert (designer_sandbox / ".pac" / "workspace.json").exists()

    # Step 2: Make real UI edit on canvas and toggle guide layer in hierarchy
    driver.step(description="Step 2: Make real UI edit via canvas vertex drag and toggle walkbox guide")
    assert context.file_path is not None
    disk_before = context.file_path.read_text(encoding="utf-8")
    driver.toggle_hierarchy_visibility(item_id="walkbox:main", column="guide", checked=False)
    driver.select_walkbox()
    driver.select_vertices(indices=[0])
    driver.drag_selection(primary_index=0, delta_dx=12.0, delta_dy=0.0)
    assert driver.is_dirty()
    assert context.file_path.read_text(encoding="utf-8") == disk_before

    # Step 3: Trigger live Run Preview toolbar action and verify staged YAML path is passed
    driver.step(description="Step 3: Launch preview via live Run action and verify staged YAML handoff")
    _program, args = driver.launch_preview_mocked()
    staged_file = designer_sandbox / ".pac" / "staging" / f"{context.scene.id}.staged.yaml"
    assert staged_file.exists()
    assert str(staged_file) in args

    # Step 4: Trigger live File -> Save Scene action and verify automatic staging cleanup
    driver.step(description="Step 4: Trigger live File -> Save Scene and verify automatic staging cleanup")
    driver.save_scene()
    assert not driver.is_dirty()
    assert not staged_file.exists()

    # Step 5: Close window cleanly via closeEvent and verify per-scene settings persisted
    driver.step(description="Step 5: Close MainWindow cleanly and verify .pac/scenes/<id>.json persisted")
    driver.close_window()
    assert (designer_sandbox / ".pac" / "scenes" / f"{context.scene.id}.json").exists()
