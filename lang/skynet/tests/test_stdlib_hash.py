"""Tests for the Skynet hash stdlib module (skynet.stdlib_hash)."""

from __future__ import annotations

import hashlib
from pathlib import Path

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


def test_sha256_known_vectors():
    assert printed('import "hash";\nprint(hash.sha256(""));') == (
        "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\n"
    )
    assert printed('import "hash";\nprint(hash.sha256("abc"));') == (
        "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad\n"
    )
    assert printed('import "hash";\nprint(hash.sha256("hello world"));') == (
        "b94d27b9934d3e08a52e52d7da7dabfac484efe37a5380ee9088f7ace2efcde9\n"
    )


def test_sha256_matches_hashlib_on_unicode():
    text = "héllo wörld ✓"
    expected = hashlib.sha256(text.encode("utf-8")).hexdigest()
    assert printed(f'import "hash";\nprint(hash.sha256("{text}"));') == expected + "\n"


def test_sha256_wrong_type_is_a_fault():
    err = failure('import "hash";\nprint(hash.sha256(1));')
    assert "sha256() expected str" in str(err)


def test_sha256_alias_import():
    assert printed('import "hash" as h;\nprint(h.sha256("abc"));') == (
        "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad\n"
    )


def test_sha256_file(tmp_path: Path):
    target = tmp_path / "data.bin"
    data = bytes(range(256)) * 4096  # 1 MiB, exercises the streaming path
    target.write_bytes(data)
    expected = hashlib.sha256(data).hexdigest()
    assert printed(
        f'import "hash";\nprint(unwrap(hash.sha256_file("{target}")));\n'
    ) == expected + "\n"


def test_sha256_file_errors(tmp_path: Path):
    missing = tmp_path / "nope.txt"
    assert printed(
        f'import "hash";\nprint(is_err(hash.sha256_file("{missing}")));\n'
    ) == "true\n"
    assert printed(
        f'import "hash";\nprint(unwrap_err(hash.sha256_file("{tmp_path}")));\n'
    ) == "not a file\n"


def test_sha256_file_refuses_secret_paths(tmp_path: Path):
    secret = tmp_path / ".env"
    secret.write_text("TOKEN=abc\n")
    assert printed(
        f'import "hash";\nprint(unwrap_err(hash.sha256_file("{secret}")));\n'
    ) == "refused: secret or credential path\n"
    key = tmp_path / "id_ed25519"
    key.write_text("fake key\n")
    assert printed(
        f'import "hash";\nprint(unwrap_err(hash.sha256_file("{key}")));\n'
    ) == "refused: secret or credential path\n"


def test_codegen_rejects_hash_import():
    with pytest.raises(CodegenError):
        generate('import "hash";\nprint(hash.sha256("x"));\n')
