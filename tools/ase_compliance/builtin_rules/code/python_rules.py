"""Built-in compliance rules for general Python code quality and anti-patterns."""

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


class LoggingEnforcementRule(ASTFileRule):
    """Enforces using standard logging instead of bare print statements (CDE-PYT-006)."""

    metadata = RuleMetadata(
        id="CDE-PYT-006",
        title="Logging Enforcement and Prohibit Bare Print",
        description="Production engine and framework code must use logging instead of raw print calls.",
        category="code",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-PYT-006-C-01",
                description="Zero bare print() statements in production src/ directories.",
                check_type="Static",
                reference="LoggingEnforcementRule",
            )
        ],
        rationale="Raw print statements bypass structured logging, formatting, log filtering, and test capture.",
        bad_example="print('Starting engine...')",
        good_example="logger.info('Starting engine...')",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to Python source files under src/ (excluding CLI entrypoints if configured)."""
        path_str = file_path.as_posix()
        if ".venv" in path_str or "site-packages" in path_str:
            return False
        if "/cli/" in path_str or path_str.startswith("cli/"):
            return False
        return file_path.suffix == ".py" and ("/src/" in path_str or path_str.startswith("src/"))

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Check AST for forbidden print() call invocations."""
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "print":
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset + 1,
                        message="Bare 'print()' statement detected in production code.",
                        severity=self.metadata.default_severity,
                        suggestion="Use 'logger.info()', 'logger.debug()', or 'logger.error()' instead.",
                    )
                )
        return violations


class ProhibitHasattrRule(ASTFileRule):
    """Prohibits dynamic hasattr/getattr fallbacks in production code (CDE-PYT-008)."""

    metadata = RuleMetadata(
        id="CDE-PYT-008",
        title="Prohibit Dynamic hasattr/getattr Fallbacks",
        description="Production code must rely on explicit typing and canonical attribute access.",
        category="code",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-PYT-008-C-01",
                description="Zero hasattr() or getattr() calls on domain entities/objects in src/.",
                check_type="Static",
                reference="ProhibitHasattrRule",
            )
        ],
        rationale="Dynamic attribute checks mask typing bugs, violate object contracts, and prevent static analysis.",
        bad_example="if hasattr(entity, 'name'): print(entity.name)",
        good_example="if entity.name is not None: logger.info(entity.name)",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to Python source files under src/."""
        path_str = file_path.as_posix()
        if ".venv" in path_str or "site-packages" in path_str:
            return False
        return file_path.suffix == ".py" and ("/src/" in path_str or path_str.startswith("src/"))

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Check AST for forbidden hasattr/getattr calls."""
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id in {"hasattr", "getattr"}
                and not self._is_whitelisted(node=node)
            ):
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset + 1,
                        message=f"Dynamic '{node.func.id}()' call forbidden in production code.",
                        severity=self.metadata.default_severity,
                        suggestion="Use explicit typing protocols and check 'if obj.field is not None:'.",
                    )
                )
        return violations

    def _is_whitelisted(self, *, node: ast.Call) -> bool:
        """Whitelist standard metaclass/reflection patterns if inspecting types or internal dunders."""
        if len(node.args) >= 2 and isinstance(node.args[1], ast.Constant) and isinstance(node.args[1].value, str):
            attr_name = node.args[1].value
            if attr_name.startswith("__") and attr_name.endswith("__"):
                return True
        return False


class ProhibitRuntimeMutationRule(ASTFileRule):
    """Prohibits dynamic runtime event/domain mutation (CDE-PYT-010)."""

    metadata = RuleMetadata(
        id="CDE-PYT-010",
        title="Prohibit Dynamic Runtime Event/Domain Mutation",
        description="Production code must never mutate frozen domain models or events via object.__setattr__.",
        category="code",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-PYT-010-C-01",
                description="Zero object.__setattr__ calls bypassing immutability in src/.",
                check_type="Static",
                reference="ProhibitRuntimeMutationRule",
            )
        ],
        rationale="Bypassing immutability at runtime breaks purity, determinism, and reactive event consistency.",
        bad_example="object.__setattr__(event, 'timestamp', now())",
        good_example="dataclasses.replace(event, timestamp=now())",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to Python source files under src/."""
        path_str = file_path.as_posix()
        if ".venv" in path_str or "site-packages" in path_str:
            return False
        return file_path.suffix == ".py" and ("/src/" in path_str or path_str.startswith("src/"))

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Check AST for forbidden object.__setattr__ invocations."""
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "__setattr__":
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset + 1,
                        message="Forbidden '__setattr__' call detected.",
                        severity=self.metadata.default_severity,
                        suggestion=(
                            "Use declarative configuration or dataclasses.replace() instead of monkey-patching."
                        ),
                    )
                )
        return violations


class ProhibitDynamicImportsRule(ASTFileRule):
    """Prohibits dynamic import bypasses via importlib or __import__ (CDE-PYT-015)."""

    metadata = RuleMetadata(
        id="CDE-PYT-015",
        title="Prohibit Dynamic Import Bypass",
        description="Production code must use static module imports and avoid dynamic importlib bypasses.",
        category="code",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-PYT-015-C-01",
                description="Zero importlib or __import__ calls in production src/.",
                check_type="Static",
                reference="ProhibitDynamicImportsRule",
            )
        ],
        rationale="Dynamic imports hide circular dependencies and break static analysis, type checking, and bundling.",
        bad_example="importlib.import_module('module')",
        good_example="import module",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to Python source files under src/."""
        path_str = file_path.as_posix()
        if ".venv" in path_str or "site-packages" in path_str:
            return False
        return file_path.suffix == ".py" and ("/src/" in path_str or path_str.startswith("src/"))

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Check AST for forbidden dynamic imports."""
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name == "importlib" or alias.name.startswith("importlib."):
                        violations.append(
                            Violation(
                                rule_id=self.metadata.id,
                                file_path=context.file_path,
                                line=node.lineno,
                                column=node.col_offset + 1,
                                message=f"Dynamic import module '{alias.name}' forbidden.",
                                severity=self.metadata.default_severity,
                                suggestion="Use static imports and break circular dependencies cleanly with protocols.",
                            )
                        )
            elif isinstance(node, ast.ImportFrom):
                if node.module and (node.module == "importlib" or node.module.startswith("importlib.")):
                    violations.append(
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset + 1,
                            message=f"Dynamic import from '{node.module}' forbidden.",
                            severity=self.metadata.default_severity,
                            suggestion="Use static imports instead of importlib.",
                        )
                    )
            elif isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name) and node.func.id == "__import__":
                    violations.append(
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset + 1,
                            message="Direct call to '__import__' forbidden.",
                            severity=self.metadata.default_severity,
                            suggestion="Use static imports instead of __import__().",
                        )
                    )
                elif isinstance(node.func, ast.Attribute) and node.func.attr == "import_module":
                    violations.append(
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset + 1,
                            message="Call to 'import_module' forbidden.",
                            severity=self.metadata.default_severity,
                            suggestion="Use static imports instead of dynamic module loading.",
                        )
                    )
        return violations


class PathlibEnforcementRule(ASTFileRule):
    """Enforces pathlib usage instead of builtin open() or os.path in src/ (CDE-PYT-005)."""

    metadata = RuleMetadata(
        id="CDE-PYT-005",
        title="Pathlib Enforcement",
        description="Production code must use pathlib.Path methods instead of bare builtin open() calls.",
        category="code",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-PYT-005-C-01",
                description="Zero bare open() calls in production src/.",
                check_type="Static",
                reference="PathlibEnforcementRule",
            )
        ],
        rationale="Pathlib provides an object-oriented, cross-platform, robust API for filesystem operations.",
        bad_example="with open('file.txt', 'r') as f: data = f.read()",
        good_example="data = Path('file.txt').read_text(encoding='utf-8')",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to Python source files under src/."""
        path_str = file_path.as_posix()
        if ".venv" in path_str or "site-packages" in path_str:
            return False
        return file_path.suffix == ".py" and ("/src/" in path_str or path_str.startswith("src/"))

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Check AST for forbidden bare open() calls."""
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "open":
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset + 1,
                        message="Bare 'open()' call detected. Use Path methods (e.g. Path.read_text()).",
                        severity=self.metadata.default_severity,
                        suggestion="Use Path.read_text(), Path.write_text(), or Path.open() with encoding.",
                    )
                )
        return violations


class AstRefactoringMandateRule(ASTFileRule):
    """Enforces AST-based semantic refactoring mandate (CDE-PYT-017)."""

    metadata = RuleMetadata(
        id="CDE-PYT-017",
        title="Semantic AST Refactoring Mandate",
        description="Always use AST-based refactoring tools for symbol renaming across the workspace.",
        category="code",
        default_severity=Severity.INFO,
        checks=[
            CheckItem(
                id="CDE-PYT-017-C-01",
                description="AST refactoring tooling and skills exist in workspace.",
                check_type="Test",
                reference="AstRefactoringMandateRule",
            )
        ],
        rationale="AST refactorings prevent text-matching bugs, syntax corruption, and missed identifier renamings.",
        bad_example="# Manual text replace_file_content across entire repository for class renaming",
        good_example=(
            "poetry run python .agents/skills/refactor-symbol/scripts/refactor_symbol.py rename-class OldClass NewClass"
        ),
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Informational rule."""
        return False

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """No runtime file violations."""
        return []


class BroadExceptionLoggingRule(ASTFileRule):
    """Verifies that broad exception handlers log or re-raise the exception (CDE-PYT-003-C-02)."""

    metadata = RuleMetadata(
        id="CDE-PYT-003",
        title="Exception Handling and Logging",
        description="Broad except blocks must either log the error, re-raise, or perform meaningful handling.",
        category="code",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-PYT-003-C-02",
                description="Broad exception handlers must log or re-raise.",
                check_type="Static",
                reference="BroadExceptionLoggingRule",
            )
        ],
        rationale="Silent or unlogged broad exceptions swallow critical system faults.",
        bad_example="except Exception:\n    pass",
        good_example="except Exception:\n    logger.exception('Failed operation')\n    raise",
    )

    LOGGER_METHODS: frozenset[str] = frozenset({"error", "exception", "warning", "info", "debug"})

    def applies_to(self, *, file_path: Path) -> bool:
        norm = file_path.as_posix()
        return "src/pacframework/" in norm and not norm.endswith("__init__.py") and "/testing/" not in norm

    def _has_logger_or_reraise(self, *, node: ast.ExceptHandler) -> bool:
        for child in ast.walk(node):
            if isinstance(child, ast.Raise):
                return True
            if (
                isinstance(child, ast.Call)
                and isinstance(child.func, ast.Attribute)
                and isinstance(child.func.value, ast.Name)
                and (child.func.value.id == "logger" or child.func.attr in self.LOGGER_METHODS)
            ):
                return True
        return False

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if not isinstance(node, ast.ExceptHandler):
                continue
            is_broad = node.type is None or (
                isinstance(node.type, ast.Name) and node.type.id in {"Exception", "BaseException"}
            )
            if not is_broad:
                continue

            if not self._has_logger_or_reraise(node=node):
                has_meaningful_handling = any(
                    isinstance(stmt, (ast.Assign, ast.Return, ast.Raise)) for stmt in node.body
                )
                if not has_meaningful_handling:
                    violations.append(
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset + 1,
                            message="[CDE-PYT-003-C-02] Unhandled broad exception without logger call or re-raise.",
                            severity=self.metadata.default_severity,
                            suggestion="Add logger.exception(...) or re-raise the caught exception.",
                        )
                    )
        return violations


class BooleanPredicateNamingRule(ASTFileRule):
    """Checks that boolean model attributes and properties follow standard boolean naming conventions (CDE-PYT-016)."""

    metadata = RuleMetadata(
        id="CDE-PYT-016",
        title="Boolean Predicate Naming Policy",
        description="Public boolean fields on classes use predicate prefixes like is_, has_, can_.",
        category="code",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-PYT-016-C-01",
                description="Public boolean fields use predicate prefix or established flag name.",
                check_type="Static",
                reference="BooleanPredicateNamingRule",
            )
        ],
        rationale="Standard boolean prefixes make truth-value state self-evident in models and conditions.",
        bad_example="door_open: bool = True",
        good_example="is_open: bool = True",
    )

    VALID_PREFIXES = (
        "is_",
        "has_",
        "can_",
        "should_",
        "allow_",
        "use_",
        "enable_",
        "show_",
        "draw_",
        "stop_",
        "repeat_",
        "blocks_",
    )
    ESTABLISHED_FLAGS: frozenset[str] = frozenset(
        {
            "debug",
            "active",
            "enabled",
            "visible",
            "running",
            "paused",
            "loop",
            "muted",
            "mute",
            "fullscreen",
            "passed",
            "pixel_perfect_filter",
            "auto_advance",
            "sound_enabled",
            "music_enabled",
            "ambient_enabled",
            "walk_to_on_look",
        }
    )

    def applies_to(self, *, file_path: Path) -> bool:
        norm = file_path.as_posix()
        return "src/pacframework/" in norm and not norm.endswith("__init__.py") and "/testing/" not in norm

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if not isinstance(node, ast.AnnAssign):
                continue
            if (
                isinstance(node.target, ast.Name)
                and isinstance(node.annotation, ast.Name)
                and node.annotation.id == "bool"
            ):
                attr_name = node.target.id
                is_valid = (
                    attr_name.startswith("_")
                    or attr_name in self.ESTABLISHED_FLAGS
                    or any(attr_name.startswith(p) for p in self.VALID_PREFIXES)
                )
                if not is_valid:
                    violations.append(
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset + 1,
                            message=(
                                f"[CDE-PYT-016-C-01] Boolean field '{attr_name}' should use a "
                                "predicate prefix (e.g. is_, has_, can_)."
                            ),
                            severity=self.metadata.default_severity,
                            suggestion="Rename boolean attribute with prefix is_, has_, can_, etc.",
                        )
                    )
        return violations
