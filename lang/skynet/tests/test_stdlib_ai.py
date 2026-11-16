"""Tests for the server-only Skynet ai stdlib module.

These tests use a fake llm binary. They do not load the real model.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest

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


@pytest.fixture
def fake_llm(tmp_path, monkeypatch):
    bin_path = tmp_path / "fake-llm"
    bin_path.write_text(
        "#!/bin/bash\n"
        "set -euo pipefail\n"
        "n=256\n"
        "while [ $# -gt 0 ]; do\n"
        '  case "$1" in\n'
        "    -n) n=\"$2\"; shift 2 ;;\n"
        "    *) shift ;;\n"
        "  esac\n"
        "done\n"
        "prompt=$(cat)\n"
        'printf "ECHO:%s:N=%s\\n" "$prompt" "$n"\n',
        encoding="utf-8",
    )
    bin_path.chmod(0o755)
    monkeypatch.setenv("SKYNET_LLM_BIN", str(bin_path))
    monkeypatch.setenv("SKYNET_LLM_TIMEOUT", "10")
    return bin_path


def test_ai_gen_shells_out_to_llm(fake_llm, tmp_path):
    source = (
        'import "ai";\n'
        'let got = ai.gen("hello world");\n'
        "print(is_ok(got));\n"
        "print(unwrap(got));\n"
    )
    out = printed(source, source_path=tmp_path / "main.sky")
    assert out == "true\nECHO:hello world:N=256\n"


def test_ai_gen_token_limit(fake_llm, tmp_path):
    source = (
        'import "ai";\n'
        'print(unwrap(ai.gen("x", 32)));\n'
    )
    out = printed(source, source_path=tmp_path / "main.sky")
    assert out == "ECHO:x:N=32\n"


def test_ai_gen_empty_prompt_is_err(fake_llm, tmp_path):
    source = (
        'import "ai";\n'
        'let got = ai.gen("");\n'
        "print(is_err(got));\n"
        "print(unwrap_err(got));\n"
    )
    out = printed(source, source_path=tmp_path / "main.sky")
    assert out == "true\nempty prompt\n"


def test_ai_missing_binary_is_err(tmp_path, monkeypatch):
    missing = tmp_path / "no-such-llm"
    monkeypatch.setenv("SKYNET_LLM_BIN", str(missing))
    source = (
        'import "ai";\n'
        'let got = ai.gen("hello");\n'
        "print(is_err(got));\n"
    )
    out = printed(source, source_path=tmp_path / "main.sky")
    assert out.startswith("true\n")


def test_ai_type_faults(fake_llm, tmp_path):
    err = failure('import "ai"; ai.gen(1);\n', source_path=tmp_path / "main.sky")
    assert "expected str" in err.message


def test_ai_bin_path(fake_llm, tmp_path):
    source = (
        'import "ai";\n'
        "print(unwrap(ai.bin()));\n"
    )
    out = printed(source, source_path=tmp_path / "main.sky")
    assert out.strip() == str(fake_llm)
