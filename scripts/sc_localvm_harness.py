#!/usr/bin/env python3
"""Local-VM deployment harness for Solidity contracts (job #2586).

Compiles a .sol file with solc, deploys it on a fresh in-process py-evm
chain (eth-tester, no node, no RPC, no network) and runs an optional JSON
scenario of calls / transactions with expected results. Nothing here can
reach a public chain: the only provider is EthereumTesterProvider, the
only accounts are eth-tester's built-in throwaway test accounts, and no
key, RPC URL or wallet is read from anywhere.

    PY=~/cios/opt/local-evm/venv/bin/python
    $PY scripts/sc_localvm_harness.py parity/erc20/golden/skynet.sol \\
        --scenario tests/sc-localvm/erc20_golden.json

Exit codes: 0 all steps passed, 1 a step or deploy failed, 2 usage/compile
error, 77 the local-EVM venv or solc is missing (skip).

Scenario format (JSON):
  {"contract": "Name" (optional when the file has one contract),
   "constructor": [args...],
   "steps": [
     {"call": "fn", "args": [...], "expect": value},
     {"tx": "fn", "from": "$1", "args": [...], "expect_revert": "ErrName"},
     {"tx": "fn", "args": [...], "expect_event": "Transfer"},
     {"balance_check": "fn", ...}  -- unknown keys are an error]}
Placeholders: "$deployer" / "$0".."$9" (test accounts), "$zero",
"$contract" (the deployed address). Ints may be given as strings.
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

EIP170_LIMIT = 24576
ZERO = "0x" + "00" * 20
STEP_KEYS = {"call", "tx", "from", "args", "expect", "expect_revert",
             "expect_event", "note"}

try:
    from eth_abi import decode as abi_decode
    from eth_tester import EthereumTester, PyEVMBackend
    from eth_utils import keccak
    from web3 import Web3
    HAVE_EVM = True
except ImportError:  # pragma: no cover - depends on host venv
    HAVE_EVM = False


class HarnessError(Exception):
    pass


def find_solc():
    for cand in (os.environ.get("SOLC"), "~/.local/bin/solc", "solc"):
        if not cand:
            continue
        p = shutil.which(os.path.expanduser(cand))
        if p:
            return p
    return None


def compile_sol(solc, path: Path, contract: str | None):
    """Return (name, abi, bytecode) for one contract in path."""
    with tempfile.TemporaryDirectory(prefix="sclvm_") as tmp:
        dst = Path(tmp) / path.name
        shutil.copyfile(path, dst)
        proc = subprocess.run(
            [solc, "--base-path", tmp, "--combined-json", "abi,bin", str(dst)],
            capture_output=True, text=True, timeout=120, check=False)
    if proc.returncode != 0:
        raise HarnessError(f"solc failed for {path}:\n{proc.stderr.strip()}")
    out = json.loads(proc.stdout)["contracts"]
    items = {k.split(":")[-1]: v for k, v in out.items() if v.get("bin")}
    if contract is None:
        if len(items) != 1:
            raise HarnessError(
                f"{path}: {len(items)} deployable contracts {sorted(items)}; "
                "pick one with --contract or scenario 'contract'")
        contract = next(iter(items))
    if contract not in items:
        raise HarnessError(f"{path}: no deployable contract {contract!r}")
    abi = items[contract]["abi"]
    if isinstance(abi, str):
        abi = json.loads(abi)
    return contract, abi, "0x" + items[contract]["bin"]


def error_table(abi):
    """selector hex -> (name, [types]) for custom errors + Error/Panic."""
    table = {"08c379a0": ("Error", ["string"]), "4e487b71": ("Panic", ["uint256"])}
    for item in abi:
        if item.get("type") != "error":
            continue
        types = [i["type"] for i in item.get("inputs", [])]
        sig = f"{item['name']}({','.join(types)})"
        table[keccak(text=sig)[:4].hex()] = (item["name"], types)
    return table


_BYTES_RE = re.compile(r"(b'(?:[^'\\]|\\.)*'|b\"(?:[^\"\\]|\\.)*\")")
_HEX_RE = re.compile(r"0x[0-9a-fA-F]{8,}")


def revert_data(exc) -> bytes | None:
    data = getattr(exc, "data", None)
    if isinstance(data, (bytes, bytearray)):
        return bytes(data)
    if isinstance(data, str) and data.startswith("0x"):
        return bytes.fromhex(data[2:])
    msg = str(exc)
    m = _BYTES_RE.search(msg)
    if m:
        try:
            return ast.literal_eval(m.group(1))
        except (ValueError, SyntaxError):
            pass
    m = _HEX_RE.search(msg)
    return bytes.fromhex(m.group(0)[2:]) if m else None


def decode_revert(exc, table):
    data = revert_data(exc)
    if not data or len(data) < 4:
        return ("REVERT", [])
    name, types = table.get(data[:4].hex(), (f"UNKNOWN-0x{data[:4].hex()}", []))
    try:
        args = list(abi_decode(types, data[4:])) if types else []
    except Exception:  # noqa: BLE001 - report the name even if args fail
        args = []
    return (name, args)


def resolve(v, env):
    if isinstance(v, list):
        return [resolve(x, env) for x in v]
    if isinstance(v, str):
        if v in env:
            return env[v]
        if re.fullmatch(r"-?\d+", v):
            return int(v)
    return v


def norm(v):
    if isinstance(v, bytes):
        return "0x" + v.hex()
    if isinstance(v, (list, tuple)):
        return [norm(x) for x in v]
    if isinstance(v, str) and v.startswith("0x") and len(v) == 42:
        return v.lower()
    return v


def new_chain():
    w3 = Web3(Web3.EthereumTesterProvider(EthereumTester(PyEVMBackend())))
    if w3.eth.chain_id in (1, 10, 56, 137, 8453, 42161):
        raise HarnessError("refusing: provider reports a public mainnet chain id")
    return w3


def deploy(w3, abi, bytecode, ctor_args):
    acct = w3.eth.accounts[0]
    factory = w3.eth.contract(abi=abi, bytecode=bytecode)
    txh = factory.constructor(*ctor_args).transact({"from": acct})
    rcpt = w3.eth.get_transaction_receipt(txh)
    if rcpt["status"] != 1 or not rcpt["contractAddress"]:
        raise HarnessError("deployment transaction failed")
    addr = rcpt["contractAddress"]
    size = len(w3.eth.get_code(addr))
    return w3.eth.contract(address=addr, abi=abi), rcpt["gasUsed"], size


def run_step(w3, c, table, step, env):
    bad = set(step) - STEP_KEYS
    if bad:
        raise HarnessError(f"unknown step keys {sorted(bad)}")
    name = step.get("call") or step.get("tx")
    if not name:
        raise HarnessError("step needs 'call' or 'tx'")
    fn = getattr(c.functions, name)(*resolve(step.get("args", []), env))
    sender = resolve(step.get("from", "$deployer"), env)
    want_rev = step.get("expect_revert")
    try:
        if "call" in step:
            got = fn.call({"from": sender})
            rcpt = None
        else:
            got = fn.call({"from": sender})       # return value, no state change
            rcpt = w3.eth.get_transaction_receipt(fn.transact({"from": sender}))
    except Exception as exc:  # noqa: BLE001 - reverts surface as exceptions
        rname, rargs = decode_revert(exc, table)
        if want_rev is None:
            return False, f"{name}: unexpected revert {rname}{norm(rargs)}"
        if rname != want_rev:
            return False, f"{name}: reverted {rname}, expected {want_rev}"
        return True, f"{name}: reverted {rname} as expected"
    if want_rev is not None:
        return False, f"{name}: expected revert {want_rev}, got {norm(got)!r}"
    if "expect" in step and norm(got) != norm(resolve(step["expect"], env)):
        return False, f"{name}: got {norm(got)!r}, expected {step['expect']!r}"
    if "expect_event" in step:
        ev = getattr(c.events, step["expect_event"])
        if rcpt is None or not ev().process_receipt(rcpt):
            return False, f"{name}: no {step['expect_event']} event"
    return True, f"{name}: ok"


def run(sol: Path, scenario: dict | None, contract: str | None, ctor_args):
    solc = find_solc()
    if not HAVE_EVM or not solc:
        raise SystemExit(77)
    scenario = scenario or {}
    name, abi, bytecode = compile_sol(solc, sol, contract or scenario.get("contract"))
    w3 = new_chain()
    env = {"$deployer": w3.eth.accounts[0], "$zero": ZERO}
    env.update({f"${i}": a for i, a in enumerate(w3.eth.accounts[:10])})
    args = resolve(ctor_args if ctor_args is not None else scenario.get("constructor", []), env)
    c, gas, size = deploy(w3, abi, bytecode, args)
    env["$contract"] = c.address
    report = {"file": str(sol), "contract": name, "address": c.address,
              "deploy_gas": gas, "runtime_size": size,
              "eip170_ok": size <= EIP170_LIMIT, "steps": []}
    ok = report["eip170_ok"]
    table = error_table(abi)
    for step in scenario.get("steps", []):
        passed, msg = run_step(w3, c, table, step, env)
        report["steps"].append({"ok": passed, "msg": msg})
        ok = ok and passed
    report["ok"] = ok
    return report


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("sol", type=Path, nargs="+")
    ap.add_argument("--scenario", type=Path)
    ap.add_argument("--contract")
    ap.add_argument("--args", help="constructor args as a JSON list")
    ap.add_argument("--json", action="store_true", help="print JSON reports")
    a = ap.parse_args(argv)
    scenario = json.loads(a.scenario.read_text()) if a.scenario else None
    ctor = json.loads(a.args) if a.args else None
    all_ok = True
    reports = []
    for sol in a.sol:
        try:
            rep = run(sol, scenario, a.contract, ctor)
        except HarnessError as exc:
            print(f"FAIL {sol}: {exc}", file=sys.stderr)
            return 2
        reports.append(rep)
        all_ok = all_ok and rep["ok"]
        if not a.json:
            print(f"{'PASS' if rep['ok'] else 'FAIL'} {sol} {rep['contract']} "
                  f"gas={rep['deploy_gas']} size={rep['runtime_size']} "
                  f"steps={sum(s['ok'] for s in rep['steps'])}/{len(rep['steps'])}")
            for s in rep["steps"]:
                if not s["ok"]:
                    print("   ", s["msg"])
    if a.json:
        print(json.dumps(reports, indent=2, default=str))
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
