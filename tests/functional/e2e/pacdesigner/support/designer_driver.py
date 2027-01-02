"""High-level Action-State DSL driver facade for pacdesigner End-to-End tests."""

from tests.functional.e2e.pacdesigner.support.base_driver import BaseDriver
from tests.functional.e2e.pacdesigner.support.canvas_driver import CanvasDriverMixin
from tests.functional.e2e.pacdesigner.support.hierarchy_driver import HierarchyDriverMixin
from tests.functional.e2e.pacdesigner.support.inspector_driver import InspectorDriverMixin
from tests.functional.e2e.pacdesigner.support.inspector_hotspot_driver import InspectorHotspotDriverMixin
from tests.functional.e2e.pacdesigner.support.lpc_driver import LpcDriverMixin
from tests.functional.e2e.pacdesigner.support.preview_driver import PreviewDriverMixin
from tests.functional.e2e.pacdesigner.support.shell_driver import ShellDriverMixin


class DesignerAppDriver(
    ShellDriverMixin,
    HierarchyDriverMixin,
    InspectorDriverMixin,
    InspectorHotspotDriverMixin,
    CanvasDriverMixin,
    PreviewDriverMixin,
    LpcDriverMixin,
    BaseDriver,
):
    """Page Object and Action-State DSL Driver facade for pacdesigner E2E testing."""
