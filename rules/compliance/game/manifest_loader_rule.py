"""Project-specific defensive companion manifest resolution rule (P-DOC-AST-004)."""

from __future__ import annotations

import ast
from pathlib import Path

from tools.ase_compliance.core.context import ASTContext
from tools.ase_compliance.core.rule import (
    ASTFileRule,
    CheckItem,
    RuleMetadata,
    Severity,
    Violation,
)


class CompanionManifestResolutionRule(ASTFileRule):
    """Enforces defensive binary-image guarding and companion manifest probing in asset loaders (P-DOC-AST-004)."""

    metadata = RuleMetadata(
        id="P-DOC-AST-004",
        title="Defensive Companion Manifest Resolution in Asset Loaders",
        description=(
            "Data and sprite manifest loaders must guard against binary image extensions and probe companion "
            ".yaml/.yml/.json manifests instead of crashing with UnicodeDecodeError."
        ),
        category="game",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-DOC-AST-004-C-01",
                description=(
                    "load_data_file guards against BINARY_IMAGE_EXTENSIONS and raises InvalidAssetManifestError."
                ),
                check_type="Static",
                reference="CompanionManifestResolutionRule",
            ),
            CheckItem(
                id="P-DOC-AST-004-C-02",
                description=(
                    "ManifestSpriteSheet.__init__ probes companion manifest extensions when given a binary image path."
                ),
                check_type="Static",
                reference="CompanionManifestResolutionRule",
            ),
        ],
        rationale=(
            "Prevents UnicodeDecodeError crashes when legacy scenes or authoring paths reference raw .png files "
            "where YAML/JSON manifests are expected."
        ),
        bad_example="with Path(path).open(encoding='utf-8') as f: return yaml.safe_load(f)  # crashes on .png",
        good_example=(
            "if suffix in BINARY_IMAGE_EXTENSIONS: raise InvalidAssetManifestError(file_path=str(target))"
        ),
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to the framework data loader and sprite manifest loader."""
        path_str = file_path.as_posix()
        return path_str.endswith("src/pacframework/core/json/loader.py") or path_str.endswith(
            "src/pacframework/rendering/animation/manifest.py"
        )

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Verify binary-extension guard in load_data_file and companion probing in ManifestSpriteSheet."""
        path_str = context.file_path.as_posix()
        if path_str.endswith("core/json/loader.py"):
            return self._check_data_loader(context=context)
        if path_str.endswith("rendering/animation/manifest.py"):
            return self._check_manifest_spritesheet(context=context)
        return []

    def _check_data_loader(self, *, context: ASTContext) -> list[Violation]:
        """Verify load_data_file checks BINARY_IMAGE_EXTENSIONS and raises InvalidAssetManifestError."""
        for node in context.tree.body:
            if isinstance(node, ast.FunctionDef) and node.name == "load_data_file":
                names = {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
                if "BINARY_IMAGE_EXTENSIONS" not in names or "InvalidAssetManifestError" not in names:
                    return [
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset,
                            severity=Severity.ERROR,
                            message=(
                                "[P-DOC-AST-004-C-01] load_data_file must guard against BINARY_IMAGE_EXTENSIONS "
                                "and raise InvalidAssetManifestError."
                            ),
                            suggestion=(
                                "Check target.suffix.lower() in BINARY_IMAGE_EXTENSIONS before opening the file "
                                "as UTF-8 text and raise InvalidAssetManifestError."
                            ),
                        )
                    ]
                return []
        return []

    def _check_manifest_spritesheet(self, *, context: ASTContext) -> list[Violation]:
        """Verify ManifestSpriteSheet.__init__ checks BINARY_IMAGE_EXTENSIONS before skipping companion probe."""
        for node in context.tree.body:
            if isinstance(node, ast.ClassDef) and node.name == "ManifestSpriteSheet":
                for item in node.body:
                    if isinstance(item, ast.FunctionDef) and item.name == "__init__":
                        names = {n.id for n in ast.walk(item) if isinstance(n, ast.Name)}
                        if "BINARY_IMAGE_EXTENSIONS" not in names:
                            return [
                                Violation(
                                    rule_id=self.metadata.id,
                                    file_path=context.file_path,
                                    line=item.lineno,
                                    column=item.col_offset,
                                    severity=Severity.ERROR,
                                    message=(
                                        "[P-DOC-AST-004-C-02] ManifestSpriteSheet.__init__ must probe companion "
                                        "manifests when given a BINARY_IMAGE_EXTENSIONS path."
                                    ),
                                    suggestion=(
                                        "Probe .yaml/.yml/.json whenever not path.is_file() or "
                                        "path.suffix.lower() in BINARY_IMAGE_EXTENSIONS."
                                    ),
                                )
                            ]
                        return []
        return []
