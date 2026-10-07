"""Functional tests for .agents/skills/inspect-ast/scripts/inspect_ast.py."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from tests.support.paths import REPO_ROOT

SCRIPT_PATH = REPO_ROOT / ".agents" / "skills" / "inspect-ast" / "scripts" / "inspect_ast.py"


def test_inspect_ast_signature_function(tmp_path: Path) -> None:
    """Test extracting function signature and docstring without body."""
    sample_file = tmp_path / "sample.py"
    sample_file.write_text(
        "def calculate_area(*, width: float, height: float) -> float:\n"
        '    """Calculate rectangular area.\n'
        "\n"
        "    Args:\n"
        "        width: Width of the rect.\n"
        "        height: Height of the rect.\n"
        '    """\n'
        "    result = width * height\n"
        "    return result\n",
        encoding="utf-8",
    )

    cmd = [
        sys.executable,
        str(SCRIPT_PATH),
        "signature",
        str(sample_file),
        "calculate_area",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)

    assert "def calculate_area(*, width: float, height: float) -> float:" in res.stdout
    assert "Calculate rectangular area." in res.stdout
    assert "result = width * height" not in res.stdout


def test_inspect_ast_signature_class_and_method(tmp_path: Path) -> None:
    """Test extracting class signature/docstring and method signature."""
    sample_file = tmp_path / "sample_class.py"
    sample_file.write_text(
        "class UserProfile:\n"
        '    """User profile entity."""\n'
        "\n"
        "    def __init__(self, *, username: str) -> None:\n"
        '        """Initialize user."""\n'
        "        self.username = username\n"
        "\n"
        "    def get_display_name(self) -> str:\n"
        '        """Return formatted display name."""\n'
        '        return f"User: {self.username}"\n',
        encoding="utf-8",
    )

    # Class signature
    cmd_class = [
        sys.executable,
        str(SCRIPT_PATH),
        "signature",
        str(sample_file),
        "UserProfile",
    ]
    res_class = subprocess.run(cmd_class, capture_output=True, text=True, check=True)
    assert "class UserProfile:" in res_class.stdout
    assert "User profile entity." in res_class.stdout

    # Method signature via Class.method
    cmd_method = [
        sys.executable,
        str(SCRIPT_PATH),
        "signature",
        str(sample_file),
        "UserProfile.get_display_name",
    ]
    res_method = subprocess.run(cmd_method, capture_output=True, text=True, check=True)
    assert "def get_display_name(self) -> str:" in res_method.stdout
    assert "Return formatted display name." in res_method.stdout
    assert 'return f"User: {self.username}"' not in res_method.stdout


def test_inspect_ast_body_function(tmp_path: Path) -> None:
    """Test extracting exact function source body with line numbers."""
    sample_file = tmp_path / "sample_body.py"
    sample_file.write_text(
        "# Header comment\n"
        "def add_numbers(*, a: int, b: int) -> int:\n"
        '    """Sum two numbers."""\n'
        "    total = a + b\n"
        "    return total\n"
        "# Footer comment\n",
        encoding="utf-8",
    )

    cmd = [
        sys.executable,
        str(SCRIPT_PATH),
        "body",
        str(sample_file),
        "add_numbers",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)

    assert "```python" in res.stdout
    assert "def add_numbers(*, a: int, b: int) -> int:" in res.stdout
    assert "total = a + b" in res.stdout
    assert "return total" in res.stdout
    assert "# Header comment" not in res.stdout
    assert "# Footer comment" not in res.stdout
    assert "[L2-L5]" in res.stdout or "Lines: 2 - 5" in res.stdout or "[L2:L5]" in res.stdout


def test_inspect_ast_body_method(tmp_path: Path) -> None:
    """Test extracting method body via Class.method syntax."""
    sample_file = tmp_path / "sample_method_body.py"
    sample_file.write_text(
        "class Calculator:\n    def multiply(self, *, x: int, y: int) -> int:\n        return x * y\n",
        encoding="utf-8",
    )

    cmd = [
        sys.executable,
        str(SCRIPT_PATH),
        "body",
        str(sample_file),
        "Calculator.multiply",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)

    assert "def multiply(self, *, x: int, y: int) -> int:" in res.stdout
    assert "return x * y" in res.stdout
    assert "[L2-L3]" in res.stdout or "Lines: 2 - 3" in res.stdout or "[L2:L3]" in res.stdout


def test_inspect_ast_symbol_not_found(tmp_path: Path) -> None:
    """Test error message and non-zero exit code when symbol does not exist."""
    sample_file = tmp_path / "empty.py"
    sample_file.write_text("x = 42\n", encoding="utf-8")

    cmd = [
        sys.executable,
        str(SCRIPT_PATH),
        "signature",
        str(sample_file),
        "non_existent_func",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)

    assert res.returncode != 0
    assert "not found" in res.stderr.lower() or "not found" in res.stdout.lower()


def test_inspect_ast_subclasses(tmp_path: Path) -> None:
    """Test finding all subclasses of a given base class."""
    pkg = tmp_path / "mypkg"
    pkg.mkdir()

    base_file = pkg / "base.py"
    base_file.write_text("class BaseEntity:\n    pass\n", encoding="utf-8")

    child_file_a = pkg / "hero.py"
    child_file_a.write_text(
        "from mypkg.base import BaseEntity\n\nclass HeroEntity(BaseEntity):\n    pass\n",
        encoding="utf-8",
    )

    child_file_b = pkg / "npc.py"
    child_file_b.write_text(
        "import mypkg.base as b\n\nclass NpcEntity(b.BaseEntity):\n    pass\n",
        encoding="utf-8",
    )

    unrelated_file = pkg / "other.py"
    unrelated_file.write_text("class UnrelatedClass:\n    pass\n", encoding="utf-8")

    cmd = [
        sys.executable,
        str(SCRIPT_PATH),
        "subclasses",
        "BaseEntity",
        "--path",
        str(pkg),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)

    assert "HeroEntity" in res.stdout
    assert "NpcEntity" in res.stdout
    assert "UnrelatedClass" not in res.stdout
    assert "hero.py" in res.stdout
    assert "npc.py" in res.stdout


def test_inspect_ast_callers(tmp_path: Path) -> None:
    """Test discovering call sites of a symbol across files."""
    pkg = tmp_path / "service"
    pkg.mkdir()

    svc_file = pkg / "calculator.py"
    svc_file.write_text(
        "def compute_tax(*, amount: float) -> float:\n    return amount * 0.2\n",
        encoding="utf-8",
    )

    client_a = pkg / "client_a.py"
    client_a.write_text(
        "from service.calculator import compute_tax\n\ndef run():\n    tax = compute_tax(amount=100.0)\n",
        encoding="utf-8",
    )

    client_b = pkg / "client_b.py"
    client_b.write_text(
        "import service.calculator\n\ndef process():\n    res = service.calculator.compute_tax(amount=50.0)\n",
        encoding="utf-8",
    )

    cmd = [
        sys.executable,
        str(SCRIPT_PATH),
        "callers",
        "compute_tax",
        "--path",
        str(pkg),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)

    assert "client_a.py" in res.stdout
    assert "client_b.py" in res.stdout
    assert "compute_tax" in res.stdout


def test_inspect_ast_symbol_overview(tmp_path: Path) -> None:
    """Test extracting symbol overview with method listing for classes."""
    sample_file = tmp_path / "sample_service.py"
    sample_file.write_text(
        "class InventoryManager:\n"
        '    """Manages player items and slot layout."""\n'
        "\n"
        "    def add_item(self, *, item_id: str) -> bool:\n"
        '        """Add item to inventory."""\n'
        "        return True\n"
        "\n"
        "    def remove_item(self, *, item_id: str) -> bool:\n"
        '        """Remove item from inventory."""\n'
        "        return False\n",
        encoding="utf-8",
    )

    cmd = [
        sys.executable,
        str(SCRIPT_PATH),
        "symbol",
        str(sample_file),
        "InventoryManager",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)

    assert "### Symbol: `InventoryManager`" in res.stdout
    assert "Manages player items and slot layout." in res.stdout
    assert "Methods & Functions:" in res.stdout
    assert "add_item" in res.stdout
    assert "remove_item" in res.stdout


def test_inspect_ast_find_and_tests_commands() -> None:
    """Test find and tests commands using real project indexes."""
    # Test 'find' command
    cmd_find = [
        sys.executable,
        str(SCRIPT_PATH),
        "find",
        "GameEnvironmentBuilder",
    ]
    res_find = subprocess.run(cmd_find, capture_output=True, text=True, check=True)
    assert "Codebase Index Matches for `GameEnvironmentBuilder`" in res_find.stdout
    assert "environment_builder.py" in res_find.stdout

    # Test 'tests' command
    cmd_tests = [
        sys.executable,
        str(SCRIPT_PATH),
        "tests",
        "environment_builder",
    ]
    res_tests = subprocess.run(cmd_tests, capture_output=True, text=True, check=True)
    assert "Test Mapping for `environment_builder`" in res_tests.stdout
    assert "test_environment_builder.py" in res_tests.stdout
