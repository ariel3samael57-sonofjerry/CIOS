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


def test_ai_gen_token_limit_capped_at_4096(fake_llm, tmp_path):
    source = (
        'import "ai";\n'
        'print(unwrap(ai.gen("x", 99999)));\n'
    )
    out = printed(source, source_path=tmp_path / "main.sky")
    assert out == "ECHO:x:N=4096\n"


def test_ai_gen_prompt_cap_local(fake_llm, tmp_path):
    # A local binary keeps the 16k prompt cap.
    prompt = "x" * (16 * 1024 + 1)
    source = (
        'import "ai";\n'
        f'let got = ai.gen("{prompt}");\n'
        "print(is_err(got));\n"
        "print(unwrap_err(got));\n"
    )
    out = printed(source, source_path=tmp_path / "main.sky")
    assert out == "true\nprompt exceeds 16384 characters\n"


@pytest.fixture
def fake_cios_model(tmp_path, monkeypatch):
    def _make(backend: str):
        bin_path = tmp_path / "cios-model"
        bin_path.write_text(
            "#!/bin/bash\n"
            "set -euo pipefail\n"
            'if [ "${1:-}" = "--backend" ]; then\n'
            f'  printf "%s\\n" "{backend}"\n'
            "  exit 0\n"
            "fi\n"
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

    return _make


def test_ai_gen_prompt_cap_remote(fake_cios_model, tmp_path):
    # A cios-model binary on a remote backend gets the 60k cap.
    fake_cios_model("gemini")
    prompt = "x" * (20 * 1024)
    source = (
        'import "ai";\n'
        f'let got = ai.gen("{prompt}");\n'
        "print(is_ok(got));\n"
        "print(unwrap(got));\n"
    )
    out = printed(source, source_path=tmp_path / "main.sky")
    assert out.startswith("true\nECHO:" + prompt)
    assert out.strip().endswith(":N=256")


def test_ai_gen_prompt_cap_remote_local_backend(fake_cios_model, tmp_path):
    # The same binary on a local backend stays at 16k.
    fake_cios_model("local")
    prompt = "x" * (16 * 1024 + 1)
    source = (
        'import "ai";\n'
        f'let got = ai.gen("{prompt}");\n'
        "print(is_err(got));\n"
        "print(unwrap_err(got));\n"
    )
    out = printed(source, source_path=tmp_path / "main.sky")
    assert out == "true\nprompt exceeds 16384 characters\n"


def test_ai_child_env_allows_cios_model_vars(monkeypatch):
    from skynet.stdlib_ai import _llm_env

    monkeypatch.setenv("CIOS_MODEL_USAGE", "/tmp/usage.json")
    monkeypatch.setenv("CIOS_BACKEND_CHAIN", "gemini,groq")
    monkeypatch.setenv("CIOS_QUEUE_CONFIG", "/tmp/q.ini")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "nope")
    env = _llm_env()
    assert env["CIOS_MODEL_USAGE"] == "/tmp/usage.json"
    assert env["CIOS_BACKEND_CHAIN"] == "gemini,groq"
    assert env["CIOS_QUEUE_CONFIG"] == "/tmp/q.ini"
    assert "AWS_SECRET_ACCESS_KEY" not in env
