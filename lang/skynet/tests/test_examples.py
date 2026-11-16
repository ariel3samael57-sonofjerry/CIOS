"""Run the examples through the skynet CLI and keep the package dependency-free."""

from __future__ import annotations

import ast
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"

_NETWORK_MODULES = {
    "socket",
    "ssl",
    "urllib",
    "http",
    "ftplib",
    "smtplib",
    "requests",
    "httpx",
}


def _run_module(*args: str, stdin: str | None = None):
    return subprocess.run(
        [sys.executable, "-m", "skynet", *args],
        cwd=ROOT,
        input=stdin,
        capture_output=True,
        text=True,
        check=False,
    )


def _fizzbuzz(limit: int = 100) -> str:
    lines = []
    for number in range(1, limit + 1):
        if number % 15 == 0:
            lines.append("FizzBuzz")
        elif number % 3 == 0:
            lines.append("Fizz")
        elif number % 5 == 0:
            lines.append("Buzz")
        else:
            lines.append(str(number))
    return "\n".join(lines) + "\n"


def test_required_examples_exist_and_every_example_runs():
    files = sorted(EXAMPLES.glob("*.sky"))
    names = {path.name for path in files}
    assert {"hello.sky", "fizzbuzz.sky", "closures.sky", "errors.sky"} <= names
    for path in files:
        result = _run_module(str(path))
        assert result.returncode == 0, result.stderr
        assert result.stderr == ""


def test_example_output():
    assert _run_module(str(EXAMPLES / "hello.sky")).stdout == "hello, world\n"
    assert _run_module(str(EXAMPLES / "fizzbuzz.sky")).stdout == _fizzbuzz()
    assert _run_module(str(EXAMPLES / "closures.sky")).stdout == "8\n1\n2\n3\n"
    assert _run_module(str(EXAMPLES / "errors.sky")).stdout == "5\ndivision by zero\nok\n3\n"


def test_cli_help_repl_and_errors(tmp_path):
    help_result = _run_module("--help")
    assert help_result.returncode == 0
    assert "usage:" in help_result.stdout

    missing = _run_module("no-such-file.sky")
    assert missing.returncode == 2
    assert "file not found" in missing.stderr

    extra = _run_module("one.sky", "two.sky")
    assert extra.returncode == 2

    repl = _run_module(stdin="1 + 2;\n")
    assert repl.returncode == 0
    assert repl.stdout == "3\n"

    bad = tmp_path / "bad.sky"
    bad.write_text("let x = 1;\nx = 2;\n", encoding="utf-8")
    result = _run_module(str(bad))
    assert result.returncode == 1
    assert "cannot assign to immutable binding 'x'" in result.stderr
    assert ":2:1" in result.stderr

    binary = tmp_path / "binary.sky"
    binary.write_bytes(b"\xff")
    result = _run_module(str(binary))
    assert result.returncode == 1
    assert "UTF-8" in result.stderr


def test_interpreter_is_stdlib_only():
    stdlib = sys.stdlib_module_names
    for path in (ROOT / "skynet").rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            modules: list[str] = []
            if isinstance(node, ast.Import):
                modules = [alias.name.split(".")[0] for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
                modules = [node.module.split(".")[0]]
            for name in modules:
                assert name not in _NETWORK_MODULES, f"{path.name} imports {name}"
                assert name in stdlib or name == "skynet", f"{path.name} imports {name}"
