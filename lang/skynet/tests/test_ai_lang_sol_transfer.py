"""AI lang Solidity generator: simple-transfer test (queue job #4411).

Drives contrib/ai-lang/sol-emit-aigen end to end on a simple token-transfer
DSL without a real model: a stand-in llm CLI replays a fixed reply, so the
test is local and deterministic (no network, no keys, no deploy). It checks
the prompt, fence extraction, the review gate (unsafe or misnamed output is
refused and nothing is written) and, when solc is installed, that the
generated contract compiles with transfer(address,uint256) in its ABI.
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
AIGEN = REPO / "contrib" / "ai-lang" / "sol-emit-aigen"
FIXTURES = REPO / "contrib" / "ai-lang" / "tests" / "fixtures"
DSL = FIXTURES / "simple_transfer.dsl"
REPLY = FIXTURES / "simple_transfer_reply.txt"
SIGNATURE = "function transfer(address to, uint256 amount)"


def _run(*args):
    return subprocess.run(  # noqa: S603, RUF100 - fixed argv, test-owned paths
        [sys.executable, str(AIGEN), *map(str, args)],
        capture_output=True, text=True, timeout=120, check=False)


def _fake_llm(tmp_path, reply_text):
    """An executable llm stand-in: logs the prompt, prints reply_text."""
    reply = tmp_path / "reply.txt"
    reply.write_text(reply_text)
    log = tmp_path / "prompt.log"
    script = tmp_path / "llm"
    script.write_text(
        f"#!{sys.executable}\n"
        "import pathlib, sys\n"
        f"pathlib.Path({str(log)!r}).write_text(sys.stdin.read())\n"
        f"sys.stdout.write(pathlib.Path({str(reply)!r}).read_text())\n")
    script.chmod(0o700)
    return script, log


def _generate(tmp_path, reply_text):
    llm, log = _fake_llm(tmp_path, reply_text)
    out = tmp_path / "SimpleTransfer.sol"
    r = _run(DSL, out, "--llm-bin", llm, "--timeout", "60")
    return r, out, log


def test_prompt_names_contract_and_transfer():
    r = _run("--prompt-only", DSL)
    assert r.returncode == 0, r.stderr
    assert "Write a complete Solidity contract named SimpleTransfer." in r.stdout
    assert SIGNATURE in r.stdout
    assert "never tx.origin" in r.stdout
    assert "no TODO placeholders" in r.stdout


def test_transfer_contract_generated_and_reviewed(tmp_path):
    r, out, log = _generate(tmp_path, REPLY.read_text())
    assert r.returncode == 0, r.stderr
    assert "review passed" in r.stderr
    source = out.read_text()
    # Only the fenced code is kept; the surrounding prose is dropped.
    assert source.startswith("// SPDX-License-Identifier: MIT\n")
    assert "Here is the contract" not in source
    assert "contract SimpleTransfer {" in source
    assert SIGNATURE in source
    assert "balances[msg.sender] >= amount" in source
    # The model saw the DSL itself, transfer function included.
    assert SIGNATURE in log.read_text()


def test_tx_origin_transfer_is_refused(tmp_path):
    unsafe = REPLY.read_text().replace(
        "require(balances[msg.sender] >= amount",
        "require(tx.origin == msg.sender && balances[msg.sender] >= amount")
    assert "tx.origin" in unsafe
    r, out, _ = _generate(tmp_path, unsafe)
    assert r.returncode == 2
    assert "SOL1101" in r.stderr
    assert not out.exists()


def test_misnamed_or_stubbed_contract_is_refused(tmp_path):
    misnamed = REPLY.read_text().replace("contract SimpleTransfer", "contract Token")
    r, out, _ = _generate(tmp_path, misnamed)
    assert r.returncode == 2
    assert "contract name is Token, expected SimpleTransfer" in r.stderr
    assert not out.exists()

    stub = REPLY.read_text().replace("emit Transfer(msg.sender, to, amount);",
                                     "// TODO emit event")
    r, out, _ = _generate(tmp_path, stub)
    assert r.returncode == 2
    assert "placeholder marker" in r.stderr
    assert not out.exists()


@pytest.mark.skipif(shutil.which("solc") is None, reason="solc not installed")
def test_generated_transfer_compiles(tmp_path):
    r, out, _ = _generate(tmp_path, REPLY.read_text())
    assert r.returncode == 0, r.stderr
    c = subprocess.run(  # noqa: S603, RUF100 - fixed argv
        [shutil.which("solc"), "--combined-json", "abi", str(out)],
        capture_output=True, text=True, timeout=120, check=False)
    assert c.returncode == 0, c.stderr
    contracts = json.loads(c.stdout)["contracts"]
    (abi,) = [v["abi"] for k, v in contracts.items() if k.endswith(":SimpleTransfer")]
    if isinstance(abi, str):  # older solc emits the ABI as a JSON string
        abi = json.loads(abi)
    fns = {f["name"]: f for f in abi if f.get("type") == "function"}
    assert [i["type"] for i in fns["transfer"]["inputs"]] == ["address", "uint256"]
    assert [o["type"] for o in fns["transfer"]["outputs"]] == ["bool"]
    assert {"balances", "totalSupply"} <= fns.keys()
