"""Regression tests for the retired stub Solidity emitter (S3).

skynet.web3.sol_emit emitted `// TODO: implement` as every generated
function body. It was retired in favour of skynet.web3.sol_emit_aigen,
which generates real bodies and refuses output containing placeholders.
These tests pin the retirement: the stub module must stay gone and no
stub marker may reappear anywhere in the web3 package.
"""

from __future__ import annotations

import importlib
from pathlib import Path

import pytest

WEB3_DIR = Path(__file__).resolve().parents[1] / "skynet" / "web3"


def test_stub_emitter_module_is_gone():
    with pytest.raises(ModuleNotFoundError):
        importlib.import_module("skynet.web3.sol_emit")


def test_no_todo_stub_markers_in_web3_package():
    for path in sorted(WEB3_DIR.glob("*.py")):
        text = path.read_text()
        assert "// TODO: implement" not in text, path.name
        assert "// TODO: Implement" not in text, path.name


def test_aigen_emitter_is_the_emitter_of_record():
    from skynet.web3.sol_emit_aigen import GenerationError, generate

    assert callable(generate)
    assert issubclass(GenerationError, Exception)
