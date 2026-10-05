"""PySide6 runtime introspection helper script."""

import importlib
import inspect
import sys


def inspect_symbol(target: str) -> None:
    """Inspect a PySide6 class or function symbol."""
    if "." not in target:
        target = f"PySide6.QtWidgets.{target}"
    module_name, class_name = target.rsplit(".", 1)
    try:
        mod = importlib.import_module(module_name)
        obj = getattr(mod, class_name)
    except Exception as exc:
        print(f"Error resolving {target}: {exc}")
        sys.exit(1)

    print(f"=== {target} ===")
    print(f"Type: {type(obj)}")
    doc = inspect.getdoc(obj)
    if doc:
        print(f"Docstring: {doc[:300]}...")
    print("Methods/Attributes:")
    for name in dir(obj):
        if not name.startswith("_"):
            print(f"  - {name}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: inspect_pyside6.py <PySide6.Module.Symbol>")
        sys.exit(1)
    inspect_symbol(sys.argv[1])
