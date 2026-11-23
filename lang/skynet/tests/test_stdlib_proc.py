"""Tests for the Skynet proc stdlib module (skynet.stdlib_proc)."""

from __future__ import annotations

import shutil

import pytest

from skynet.codegen import CodegenError, generate
from skynet.errors import SkynetError
from skynet.evaluator import run_source


def run(source: str, **kwargs):
    filename = kwargs.pop("filename", "<test>")
    return run_source(source, filename=filename, **kwargs)


def printed(source: str, **kwargs) -> str:
    _value, output = run(source, **kwargs)
    return output


def failure(source: str, **kwargs) -> SkynetError:
    with pytest.raises(SkynetError) as caught:
        run(source, **kwargs)
    return caught.value


def _need(binary: str) -> str:
    path = shutil.which(binary)
    if path is None:
        pytest.skip(f"{binary} not available")
    return path


def test_run_exit_codes_and_output():
    true_bin = _need("true")
    false_bin = _need("false")
    echo_bin = _need("echo")
    assert printed(
        f'import "proc";\nlet r = unwrap(proc.run(["{true_bin}"]));\nprint(r["code"]);\n'
    ) == "0\n"
    assert printed(
        f'import "proc";\nlet r = unwrap(proc.run(["{false_bin}"]));\nprint(r["code"]);\n'
    ) == "1\n"
    assert printed(
        'import "proc";\n'
        f'let r = unwrap(proc.run(["{echo_bin}", "hi", "there"]));\n'
        'print(r["code"]);\nprint(r["stdout"]);\nprint(r["truncated"]);\n'
    ) == "0\nhi there\n\nfalse\n"


def test_run_captures_stderr(tmp_path):
    script = tmp_path / "noisy.sh"
    script.write_text('#!/bin/sh\necho out\necho err >&2\nexit 3\n')
    script.chmod(0o755)
    assert printed(
        'import "proc";\n'
        f'let r = unwrap(proc.run(["{script}"]));\n'
        'print(r["code"]);\nprint(r["stdout"]);\nprint(r["stderr"]);\n'
    ) == "3\nout\n\nerr\n\n"


def test_run_missing_binary_is_err():
    assert printed(
        'import "proc";\nprint(is_err(proc.run(["/nonexistent/definitely-not-a-binary"])));\n'
    ) == "true\n"


def test_run_arg_errors():
    assert printed('import "proc";\nprint(unwrap_err(proc.run([])));\n') == (
        "run() argv must not be empty\n"
    )
    err = failure('import "proc";\nproc.run("echo");')
    assert "run() argv must be a list" in str(err)
    err = failure('import "proc";\nproc.run(["echo", 1]);')
    assert "run() argv[1] must be str" in str(err)
    err = failure('import "proc";\nproc.run(["true"], "60");')
    assert "run() timeout must be int" in str(err)
    assert printed('import "proc";\nprint(unwrap_err(proc.run(["true"], 0)));\n') == (
        "timeout must be positive\n"
    )


def test_run_timeout():
    sleep_bin = _need("sleep")
    assert printed(
        'import "proc";\n'
        f'print(unwrap_err(proc.run(["{sleep_bin}", "30"], 1)));\n'
    ) == "timed out after 1s\n"


def test_run_has_no_shell():
    echo_bin = _need("echo")
    # Metacharacters are literal arguments, never interpreted.
    assert printed(
        'import "proc";\n'
        f'let r = unwrap(proc.run(["{echo_bin}", "a; echo pwned"]));\n'
        'print(r["stdout"]);\n'
    ) == "a; echo pwned\n\n"


def test_run_stdin_is_closed():
    cat_bin = _need("cat")
    # cat with /dev/null stdin exits at once; with an open stdin it would
    # block until the timeout.
    assert printed(
        'import "proc";\n'
        f'let r = unwrap(proc.run(["{cat_bin}"]));\n'
        'print(r["code"]);\nprint(r["stdout"]);\n'
    ) == "0\n\n"


def test_run_child_env_has_no_tokens(monkeypatch):
    printenv = _need("printenv")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "marker-secret")
    monkeypatch.setenv("MY_CUSTOM_VAR", "marker-custom")
    # printenv exits 1 when the variable is absent: both the token and the
    # arbitrary custom variable must be missing from the child.
    assert printed(
        'import "proc";\n'
        f'let r = unwrap(proc.run(["{printenv}", "AWS_SECRET_ACCESS_KEY"]));\n'
        'print(r["code"]);\n'
    ) == "1\n"
    assert printed(
        'import "proc";\n'
        f'let r = unwrap(proc.run(["{printenv}", "MY_CUSTOM_VAR"]));\n'
        'print(r["code"]);\n'
    ) == "1\n"
    # ... but the allowlisted HOME survives.
    assert printed(
        'import "proc";\n'
        f'let r = unwrap(proc.run(["{printenv}", "HOME"]));\n'
        'print(r["code"]);\n'
    ) == "0\n"


def test_run_truncates_large_output():
    head_bin = _need("head")
    assert printed(
        'import "proc";\n'
        f'let r = unwrap(proc.run(["{head_bin}", "-c", "1500000", "/dev/zero"]));\n'
        'print(r["truncated"]);\nprint(len(r["stdout"]));\n'
    ) == "true\n1048576\n"


def test_run_non_utf8_output_does_not_crash():
    head_bin = _need("head")
    assert printed(
        'import "proc";\n'
        f'let r = unwrap(proc.run(["{head_bin}", "-c", "100", "/dev/urandom"]));\n'
        'print(r["code"]);\n'
    ) == "0\n"


def test_codegen_rejects_proc_import():
    with pytest.raises(CodegenError):
        generate('import "proc";\nlet r = proc.run(["true"]);\n')
