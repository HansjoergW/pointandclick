"""Docstring audit cache utilities, hashing, and delta-scanning engine.

Provides helper functions for:
- Normalizing docstring content and computing SHA-256 digests.
- Extracting public function/method docstrings across src/ packages using AST parsing.
- Loading and saving the persistent audit cache (`docstring_audit_cache.json`).
- Partitioning pending docstrings into chunked batches for evaluator consumption.
"""

from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path

DEFAULT_CACHE_PATH = Path("docs/engineering/compliance/docstring_audit_cache.json")
EXEMPT_DECORATORS = frozenset({"property", "setter", "getter", "model_validator", "field_validator"})
IGNORED_FRAMEWORK_METHODS = frozenset(
    {
        "on_show_view",
        "on_hide_view",
        "on_draw",
        "on_update",
        "on_key_press",
        "on_key_release",
        "on_mouse_press",
        "on_mouse_release",
        "on_mouse_motion",
        "on_mouse_scroll",
        "on_text",
        "on_resize",
        "on_show",
        "on_hide",
        # Qt lifecycle overrides
        "mousePressEvent",
        "mouseMoveEvent",
        "mouseReleaseEvent",
        "paint",
        "boundingRect",
        "itemChange",
    }
)


def _has_exempt_decorator(*, node: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    """Checks whether a function/method has an exempt decorator (e.g. @property)."""
    for dec in node.decorator_list:
        if isinstance(dec, ast.Name) and dec.id in EXEMPT_DECORATORS:
            return True
        if isinstance(dec, ast.Attribute) and dec.attr in EXEMPT_DECORATORS:
            return True
        if isinstance(dec, ast.Call):
            if isinstance(dec.func, ast.Name) and dec.func.id in EXEMPT_DECORATORS:
                return True
            if isinstance(dec.func, ast.Attribute) and dec.func.attr in EXEMPT_DECORATORS:
                return True
    return False


def normalize_docstring(*, docstring: str) -> str:
    """Normalizes docstring text for deterministic hashing.

    Args:
        docstring: Raw docstring string.

    Returns:
        Cleaned, dedented, whitespace-normalized string with uniform LF line endings.
    """
    cleaned = docstring.replace("\r\n", "\n").replace("\r", "\n")
    lines = [line.rstrip() for line in cleaned.strip().split("\n")]
    return "\n".join(lines)


def hash_docstring(*, docstring: str) -> str:
    """Computes a deterministic SHA-256 hash for a normalized docstring.

    Args:
        docstring: The docstring to hash.

    Returns:
        Hex-encoded SHA-256 digest string.
    """
    normalized = normalize_docstring(docstring=docstring)
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def load_audit_cache(*, cache_path: Path = DEFAULT_CACHE_PATH) -> dict[str, str]:
    """Loads symbol-to-hash mappings from the JSON audit cache.

    Args:
        cache_path: Path to the JSON audit cache.

    Returns:
        Mapping of canonical symbol names to their approved SHA-256 hashes.
    """
    if not cache_path.exists():
        return {}
    try:
        content = json.loads(cache_path.read_text(encoding="utf-8"))
        symbols = content.get("symbols", {})
        if isinstance(symbols, dict):
            return {str(k): str(v) for k, v in symbols.items()}
    except Exception:
        return {}
    return {}


def save_audit_cache(
    *,
    symbols: dict[str, str],
    cache_path: Path = DEFAULT_CACHE_PATH,
    timestamp: str | None = None,
) -> None:
    """Saves symbol-to-hash mappings to the JSON audit cache.

    Args:
        symbols: Mapping of canonical symbol names to approved SHA-256 hashes.
        cache_path: Destination path for the JSON audit cache.
        timestamp: Optional ISO-format timestamp for metadata.
    """
    import datetime

    cache_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "version": 1,
        "last_updated": timestamp or datetime.datetime.now(datetime.UTC).isoformat(),
        "total_symbols": len(symbols),
        "symbols": dict(sorted(symbols.items())),
    }
    cache_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8", newline="\n")


def _compute_module_path(*, py_file: Path, repo_root: Path) -> str:
    """Computes the dotted Python module path relative to repo root."""
    rel_file = py_file.relative_to(repo_root)
    parts = list(rel_file.with_suffix("").parts)
    if parts and parts[0] == "src":
        parts = parts[1:]
    if parts and parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def _extract_from_class_node(*, class_node: ast.ClassDef, module_path: str) -> dict[str, str]:
    """Extracts public method docstrings from an AST ClassDef node."""
    if class_node.name.startswith("_"):
        return {}
    results: dict[str, str] = {}
    for item in class_node.body:
        if not isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        if item.name.startswith("_") or item.name in IGNORED_FRAMEWORK_METHODS:
            continue
        if _has_exempt_decorator(node=item):
            continue
        doc = ast.get_docstring(item)
        if doc:
            results[f"{module_path}.{class_node.name}.{item.name}"] = doc.strip()
    return results


def _extract_from_file(*, py_file: Path, repo_root: Path) -> dict[str, str]:
    """Extracts public function and method docstrings from a single Python file."""
    module_path = _compute_module_path(py_file=py_file, repo_root=repo_root)
    if not module_path:
        return {}

    try:
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
    except SyntaxError:
        return {}

    results: dict[str, str] = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            is_valid = (
                not node.name.startswith("_")
                and node.name not in IGNORED_FRAMEWORK_METHODS
                and not _has_exempt_decorator(node=node)
            )
            if is_valid:
                doc = ast.get_docstring(node)
                if doc:
                    results[f"{module_path}.{node.name}"] = doc.strip()
        elif isinstance(node, ast.ClassDef):
            results.update(_extract_from_class_node(class_node=node, module_path=module_path))
    return results


def extract_public_docstrings(
    *,
    src_roots: list[Path],
    repo_root: Path,
) -> dict[str, str]:
    """Discovers and extracts docstrings of all public functions and methods under src roots.

    Args:
        src_roots: Directories to inspect (e.g. `[src/pacframework, src/pacdesigner]`).
        repo_root: Project repository root for computing canonical import paths.

    Returns:
        Mapping of canonical symbol paths to their raw docstrings.
    """
    extracted: dict[str, str] = {}
    for root in src_roots:
        if not root.exists():
            continue
        for py_file in root.rglob("*.py"):
            extracted.update(_extract_from_file(py_file=py_file, repo_root=repo_root))
    return extracted


def compute_audit_delta(
    *,
    extracted: dict[str, str],
    cache: dict[str, str],
) -> dict[str, str]:
    """Identifies new or modified docstrings that require evaluation.

    Args:
        extracted: Currently discovered canonical symbols and their docstrings.
        cache: Currently approved canonical symbols and their SHA-256 hashes.

    Returns:
        Subset of extracted mapping containing only unverified or modified docstrings.
    """
    pending: dict[str, str] = {}
    for symbol, doc in extracted.items():
        if symbol not in cache or hash_docstring(docstring=doc) != cache[symbol]:
            pending[symbol] = doc
    return pending


def chunk_docstrings(
    *,
    docstrings: dict[str, str],
    batch_size: int = 20,
) -> list[dict[str, str]]:
    """Chunks a docstring mapping into batches of fixed maximum size.

    Args:
        docstrings: Complete mapping to partition.
        batch_size: Maximum entries per chunk.

    Returns:
        List of sub-dictionaries, each containing up to `batch_size` items.
    """
    if batch_size <= 0:
        raise ValueError(f"batch_size must be positive, got {batch_size}")
    items = list(docstrings.items())
    chunks: list[dict[str, str]] = []
    for i in range(0, len(items), batch_size):
        chunks.append(dict(items[i : i + batch_size]))
    return chunks
