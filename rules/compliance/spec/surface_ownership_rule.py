"""Project-specific Framework Public Surface Spec Ownership rule (P-DOC-SPC-007)."""

from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Any

import yaml

from tools.ase_compliance.core.context import ProjectContext
from tools.ase_compliance.core.rule import (
    CheckItem,
    ProjectRule,
    RuleMetadata,
    Severity,
    Violation,
)

OWNERSHIP_MANIFEST_REL = Path("docs/product/specs/fw/surface_ownership.yaml")
FW_SPECS_DIR_REL = Path("docs/product/specs/fw")
TRACKED_PACKAGE_ROOTS = (Path("src/pacframework"), Path("src/paccli"))
INTERNAL_SENTINEL = "internal"


def _discover_packages(*, workspace_root: Path) -> set[str]:
    """Discover all Python package directories (containing __init__.py) under tracked roots."""
    discovered: set[str] = set()
    for rel_root in TRACKED_PACKAGE_ROOTS:
        abs_root = workspace_root / rel_root
        if not abs_root.is_dir():
            continue
        for init_file in abs_root.rglob("__init__.py"):
            if "__pycache__" in init_file.parts:
                continue
            pkg_rel = init_file.parent.relative_to(workspace_root).as_posix()
            discovered.add(pkg_rel)
    return discovered


def _discover_fw_spec_ids(*, workspace_root: Path) -> set[str]:
    """Discover all valid FW-* specification Context IDs from docs/product/specs/fw/FW-*.md."""
    specs_dir = workspace_root / FW_SPECS_DIR_REL
    if not specs_dir.is_dir():
        return set()
    return {spec_file.stem for spec_file in specs_dir.glob("FW-*.md")}


def _discover_cli_entrypoints(*, workspace_root: Path) -> set[str]:
    """Extract all [project.scripts] CLI entrypoint names from pyproject.toml."""
    pyproject_path = workspace_root / "pyproject.toml"
    if not pyproject_path.is_file():
        return set()
    data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    scripts = data.get("project", {}).get("scripts", {})
    if not isinstance(scripts, dict):
        return set()
    return {str(name) for name in scripts}


def _validate_spec_targets(
    *,
    entry_kind: str,
    entry_key: str,
    raw_value: Any,
    valid_spec_ids: set[str],
    manifest_path: Path,
    rule_id: str,
) -> list[Violation]:
    """Validate that a manifest value is either 'internal' or a non-empty list of valid FW-* spec IDs."""
    if raw_value == INTERNAL_SENTINEL:
        return []
    if not isinstance(raw_value, list) or not raw_value:
        return [
            Violation(
                rule_id=rule_id,
                file_path=manifest_path,
                line=1,
                column=0,
                message=(
                    f"{entry_kind} '{entry_key}' in surface_ownership.yaml must map to a non-empty list of "
                    f"FW-* spec IDs or '{INTERNAL_SENTINEL}'."
                ),
                severity=Severity.ERROR,
            )
        ]
    violations: list[Violation] = []
    for spec_id in raw_value:
        if not isinstance(spec_id, str) or spec_id not in valid_spec_ids:
            violations.append(
                Violation(
                    rule_id=rule_id,
                    file_path=manifest_path,
                    line=1,
                    column=0,
                    message=(
                        f"{entry_kind} '{entry_key}' references unknown FW spec ID '{spec_id}' "
                        f"(expected a file under docs/product/specs/fw/{spec_id}.md)."
                    ),
                    severity=Severity.ERROR,
                )
            )
    return violations


class FrameworkSurfaceOwnershipRule(ProjectRule):
    """Ensures framework packages and CLI entrypoints map to valid FW-* specs or 'internal' (P-DOC-SPC-007)."""

    metadata = RuleMetadata(
        id="P-DOC-SPC-007",
        title="Framework Public Surface Spec Ownership Anti-Drift",
        description=(
            "Every package under src/pacframework/ and src/paccli/ and every [project.scripts] CLI entrypoint "
            "must be mapped to a valid FW-* specification or explicitly marked 'internal' in "
            "docs/product/specs/fw/surface_ownership.yaml."
        ),
        category="spec",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-DOC-SPC-007-C-01",
                description=(
                    "Every package under src/pacframework/ and src/paccli/ is declared in surface_ownership.yaml."
                ),
                check_type="Static",
                reference="FrameworkSurfaceOwnershipRule",
            ),
            CheckItem(
                id="P-DOC-SPC-007-C-02",
                description=(
                    "Every surface_ownership.yaml entry maps an existing package to valid FW-* spec IDs or 'internal'."
                ),
                check_type="Static",
                reference="FrameworkSurfaceOwnershipRule",
            ),
            CheckItem(
                id="P-DOC-SPC-007-C-03",
                description="Every [project.scripts] entrypoint in pyproject.toml is mapped in surface_ownership.yaml.",
                check_type="Static",
                reference="FrameworkSurfaceOwnershipRule",
            ),
        ],
        rationale=(
            "Prevents new user-facing framework packages, pytest plugins, or CLI commands from silently drifting "
            "outside docs/product/specs/fw/ without specification ownership."
        ),
        bad_example="src/pacframework/new_pkg/__init__.py  # unmapped in docs/product/specs/fw/surface_ownership.yaml",
        good_example="src/pacframework/new_pkg: [FW-ENGINE-BOOTSTRAP]  # or 'internal' in surface_ownership.yaml",
    )

    def check_project(self, *, context: ProjectContext) -> list[Violation]:
        """Validate framework packages and CLI entrypoints against docs/product/specs/fw/surface_ownership.yaml."""
        workspace_root = context.workspace_root
        discovered_packages = _discover_packages(workspace_root=workspace_root)
        discovered_entrypoints = _discover_cli_entrypoints(workspace_root=workspace_root)
        if not discovered_packages and not discovered_entrypoints:
            return []

        manifest_path = workspace_root / OWNERSHIP_MANIFEST_REL
        if not manifest_path.is_file():
            return [
                Violation(
                    rule_id=self.metadata.id,
                    file_path=manifest_path,
                    line=1,
                    column=0,
                    message=(
                        "Missing framework surface ownership manifest: docs/product/specs/fw/surface_ownership.yaml."
                    ),
                    severity=Severity.ERROR,
                )
            ]

        raw_data = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
        if not isinstance(raw_data, dict):
            return [
                Violation(
                    rule_id=self.metadata.id,
                    file_path=manifest_path,
                    line=1,
                    column=0,
                    message="surface_ownership.yaml must be a YAML mapping with 'packages' and 'entrypoints' keys.",
                    severity=Severity.ERROR,
                )
            ]

        valid_spec_ids = _discover_fw_spec_ids(workspace_root=workspace_root)
        violations: list[Violation] = []
        violations.extend(
            self._check_packages(
                discovered_packages=discovered_packages,
                manifest_packages=raw_data.get("packages"),
                valid_spec_ids=valid_spec_ids,
                manifest_path=manifest_path,
            )
        )
        violations.extend(
            self._check_entrypoints(
                discovered_entrypoints=discovered_entrypoints,
                manifest_entrypoints=raw_data.get("entrypoints"),
                valid_spec_ids=valid_spec_ids,
                manifest_path=manifest_path,
            )
        )
        return violations

    def _check_packages(
        self,
        *,
        discovered_packages: set[str],
        manifest_packages: Any,
        valid_spec_ids: set[str],
        manifest_path: Path,
    ) -> list[Violation]:
        """Verify bidirectional package coverage and valid FW-* spec targets."""
        if not isinstance(manifest_packages, dict):
            return [
                Violation(
                    rule_id=self.metadata.id,
                    file_path=manifest_path,
                    line=1,
                    column=0,
                    message="surface_ownership.yaml must define a 'packages' mapping.",
                    severity=Severity.ERROR,
                )
            ]

        violations: list[Violation] = []
        for pkg in sorted(discovered_packages - set(manifest_packages.keys())):
            violations.append(
                Violation(
                    rule_id=self.metadata.id,
                    file_path=manifest_path,
                    line=1,
                    column=0,
                    message=(
                        f"Unmapped framework package '{pkg}': register it in "
                        f"docs/product/specs/fw/surface_ownership.yaml with owning FW-* spec ID(s) or 'internal'."
                    ),
                    severity=Severity.ERROR,
                )
            )

        for pkg in sorted(set(manifest_packages.keys()) - discovered_packages):
            violations.append(
                Violation(
                    rule_id=self.metadata.id,
                    file_path=manifest_path,
                    line=1,
                    column=0,
                    message=f"Stale package entry '{pkg}' in surface_ownership.yaml does not exist on disk.",
                    severity=Severity.ERROR,
                )
            )

        for pkg, targets in sorted(manifest_packages.items()):
            violations.extend(
                _validate_spec_targets(
                    entry_kind="Package",
                    entry_key=str(pkg),
                    raw_value=targets,
                    valid_spec_ids=valid_spec_ids,
                    manifest_path=manifest_path,
                    rule_id=self.metadata.id,
                )
            )
        return violations

    def _check_entrypoints(
        self,
        *,
        discovered_entrypoints: set[str],
        manifest_entrypoints: Any,
        valid_spec_ids: set[str],
        manifest_path: Path,
    ) -> list[Violation]:
        """Verify every pyproject.toml [project.scripts] entrypoint is mapped."""
        if not isinstance(manifest_entrypoints, dict):
            return [
                Violation(
                    rule_id=self.metadata.id,
                    file_path=manifest_path,
                    line=1,
                    column=0,
                    message="surface_ownership.yaml must define an 'entrypoints' mapping.",
                    severity=Severity.ERROR,
                )
            ]

        violations: list[Violation] = []
        for ep in sorted(discovered_entrypoints - set(manifest_entrypoints.keys())):
            violations.append(
                Violation(
                    rule_id=self.metadata.id,
                    file_path=manifest_path,
                    line=1,
                    column=0,
                    message=(
                        f"Unmapped CLI entrypoint '{ep}' from pyproject.toml [project.scripts]: "
                        f"register it in docs/product/specs/fw/surface_ownership.yaml."
                    ),
                    severity=Severity.ERROR,
                )
            )

        for ep in sorted(set(manifest_entrypoints.keys()) - discovered_entrypoints):
            violations.append(
                Violation(
                    rule_id=self.metadata.id,
                    file_path=manifest_path,
                    line=1,
                    column=0,
                    message=f"Stale CLI entrypoint '{ep}' in surface_ownership.yaml not found in pyproject.toml.",
                    severity=Severity.ERROR,
                )
            )

        for ep, targets in sorted(manifest_entrypoints.items()):
            violations.extend(
                _validate_spec_targets(
                    entry_kind="Entrypoint",
                    entry_key=str(ep),
                    raw_value=targets,
                    valid_spec_ids=valid_spec_ids,
                    manifest_path=manifest_path,
                    rule_id=self.metadata.id,
                )
            )
        return violations
