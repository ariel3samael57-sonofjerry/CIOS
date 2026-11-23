#!/usr/bin/env python3
"""Behavioral harness for the X2 ERC-20 parity corpus (parity/erc20/).

Deploys each of the three golden ERC-20 contracts (ailang, skynet,
reptilian) on a fresh in-process py-evm chain and runs the SAME
scenario script (B1-B10 from behavior.md) against each, comparing
observable results across languages: return values, balances,
allowances, emitted events, revert reasons (custom-error name and
arguments). Each scenario is also checked against the expected values
in behavior.md.

    ~/cios/opt/local-evm/venv/bin/python parity/erc20/behavior_test.py

One command, exit 0 only when every B-scenario passes for every
language AND the observations agree across all three languages.
Exit 1 on any failure or cross-language mismatch.

Requires the local-EVM venv (py-evm via eth-tester) at
~/cios/opt/local-evm/venv and solc 0.8.39 (SOLC env var, or
~/.local/bin/solc, or PATH). See ~/cios/opt/local-evm/README.md.

The interface driven (functions, custom errors, events, constructor)
comes from spec.json: error selectors are derived from the spec error
signatures and revert arguments are ABI-decoded with the spec param
types, so a spec change that renames an error fails here rather than
silently passing.

Extra probes X1/X2 run after B10 and are REPORTED, not gated: they
probe check-order edge cases behavior.md leaves unspecified
(transferFrom to the zero address combined with an allowance failure).
A divergence there is a real finding about the emitters, not a B1-B10
failure, so it does not change the exit code -- but it is printed
prominently and must not be ignored.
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

ERC20_DIR = Path(__file__).resolve().parent
GOLDEN_DIR = ERC20_DIR / "golden"
SPEC_PATH = ERC20_DIR / "spec.json"
LANGS = ("ailang", "skynet", "reptilian")
ZERO = "0x0000000000000000000000000000000000000000"
SUPPLY = 1000
TOKEN_NAME = "Parity Token"
TOKEN_SYMBOL = "PRT"

try:
    from eth_abi import decode as abi_decode
    from eth_tester import EthereumTester, PyEVMBackend
    from web3 import Web3
except ImportError as exc:  # pragma: no cover - import-time guard
    print("error: cannot import web3/eth-tester (%s)" % exc, file=sys.stderr)
    print("Run this harness with the local-EVM venv:", file=sys.stderr)
    print("  ~/cios/opt/local-evm/venv/bin/python "
          "parity/erc20/behavior_test.py", file=sys.stderr)
    print("See ~/cios/opt/local-evm/README.md for the install.", file=sys.stderr)
    sys.exit(2)


# ---------------------------------------------------------------------------
# spec / compile helpers
# ---------------------------------------------------------------------------

def load_spec():
    with open(SPEC_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def build_error_table(spec):
    """selector hex -> (name, [param types], [param names])."""
    table = {}
    for err in spec["errors"]:
        types = [p["type"] for p in err["params"]]
        names = [p["name"] for p in err["params"]]
        sig = "%s(%s)" % (err["name"], ",".join(types))
        table[Web3.keccak(text=sig)[:4].hex()] = (err["name"], types, names)
    return table


def find_solc():
    for cand in (os.environ.get("SOLC"), "~/.local/bin/solc", "solc"):
        if not cand:
            continue
        path = os.path.expanduser(cand)
        if shutil.which(path) or Path(path).is_file():
            return path
    return None


def compile_golden(solc, lang):
    """Compile golden/<lang>.sol with solc; return (abi, bytecode)."""
    src = GOLDEN_DIR / ("%s.sol" % lang)
    with tempfile.TemporaryDirectory(prefix="behavior-%s-" % lang) as tmp:
        dst = Path(tmp) / ("%s.sol" % lang)
        dst.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
        proc = subprocess.run(
            [solc, "--base-path", tmp, "--combined-json", "abi,bin", str(dst)],
            capture_output=True, text=True, timeout=300)
    if proc.returncode != 0:
        raise RuntimeError("solc failed for %s:\n%s" % (lang, proc.stderr.strip()))
    payload = json.loads(proc.stdout)
    contracts = payload.get("contracts") or {}
    if len(contracts) != 1:
        raise RuntimeError("expected 1 contract in solc output for %s, got %d"
                           % (lang, len(contracts)))
    entry = next(iter(contracts.values()))
    if not entry.get("bin"):
        raise RuntimeError("empty bytecode in solc output for %s" % lang)
    return entry["abi"], entry["bin"]


def check_abi_matches_spec(abi, spec):
    """The compiled ABI must expose the spec functions, errors, events."""
    have_fn = {e["name"] for e in abi if e.get("type") == "function"}
    have_err = {e["name"] for e in abi if e.get("type") == "error"}
    have_ev = {e["name"] for e in abi if e.get("type") == "event"}
    want_fn = {f["name"] for f in spec["functions"]}
    want_err = {e["name"] for e in spec["errors"]}
    want_ev = {e["name"] for e in spec["events"]}
    return sorted((want_fn - have_fn) | (want_err - have_err)
                  | (want_ev - have_ev))


# ---------------------------------------------------------------------------
# revert decoding / chain context
# ---------------------------------------------------------------------------

_REVERT_RE = re.compile(r"(b'.*')", re.S)


def decode_revert(exc, error_table, roles):
    """Decode a custom-error revert from a web3/eth-tester exception.

    eth-tester surfaces the raw revert data as a bytes repr inside the
    exception message ("execution reverted: b'\\xdbB...'"); the first
    four bytes are the error selector, matched against the spec error
    signatures, and the rest is ABI-decoded with the spec param types.
    Addresses in the decoded args are mapped to role labels (A/B/C/D).
    """
    msg = str(exc)
    if "execution reverted" not in msg:
        return {"error": "NON-REVERT-EXCEPTION", "detail": msg[:300]}
    m = _REVERT_RE.search(msg)
    if not m:
        return {"error": "NO-REVERT-DATA", "detail": msg[:300]}
    try:
        data = ast.literal_eval(m.group(1))
    except (ValueError, SyntaxError):
        return {"error": "UNPARSEABLE-REVERT-DATA", "detail": msg[:300]}
    if len(data) < 4:
        return {"error": "EMPTY-REVERT", "data": data.hex()}
    info = error_table.get(data[:4].hex())
    if info is None:
        return {"error": "UNKNOWN-0x" + data[:4].hex(), "data": data.hex()}
    name, types, names = info
    if not types:
        return {"error": name, "args": {}}
    try:
        values = abi_decode(types, data[4:])
    except Exception as exc2:  # noqa: BLE001 - report, do not crash
        return {"error": name, "decode_error": str(exc2)}
    args = {}
    for pname, ptype, value in zip(names, types, values):
        if ptype == "address":
            args[pname] = roles.get(value.lower(), value)
        else:
            args[pname] = value
    return {"error": name, "args": args}


class Checks:
    """Expected-value checks for one scenario."""

    def __init__(self):
        self.items = []  # (label, ok, detail)

    def check(self, label, cond, detail=""):
        self.items.append((label, bool(cond), detail))
        return bool(cond)

    @property
    def ok(self):
        return all(item[1] for item in self.items)


class Ctx:
    """One deployed contract on one fresh chain, plus observation helpers."""

    def __init__(self, w3, accts, spec, error_table):
        self.w3 = w3
        self.contract = None  # set by B1 (deploy)
        self.accts = accts  # role -> address
        self.spec = spec
        self.error_table = error_table
        self.roles = {addr.lower(): role for role, addr in accts.items()}
        self.roles[ZERO.lower()] = "ZERO"

    def role(self, addr):
        return self.roles.get(addr.lower(), addr)

    def snapshot(self):
        """Full observable state: balances, allowance, supply, invariant."""
        c = self.contract.functions
        snap = {"totalSupply": c.totalSupply().call()}
        for role in ("A", "B", "C", "D"):
            snap["bal_" + role] = c.balanceOf(self.accts[role]).call()
        snap["bal_ZERO"] = c.balanceOf(ZERO).call()
        snap["allow_A_C"] = c.allowance(
            self.accts["A"], self.accts["C"]).call()
        snap["sum_balances"] = sum(
            snap["bal_" + r] for r in ("A", "B", "C", "D", "ZERO"))
        snap["invariant_sum_eq_supply"] = (
            snap["sum_balances"] == snap["totalSupply"])
        return snap

    def decode_events(self, receipt):
        """Receipt logs decoded via the spec events, in log order.

        Logs are dispatched on topic0 (the event signature hash) so a
        log is only ever decoded against its own event ABI; a log whose
        topic matches no spec event is reported as UNKNOWN-LOG (the
        spec invariant 3 says no other events may be emitted).
        """
        topics = {}
        for ev_spec in self.spec["events"]:
            sig = "%s(%s)" % (ev_spec["name"],
                              ",".join(p["type"] for p in ev_spec["params"]))
            topics[Web3.keccak(text=sig)] = ev_spec["name"]
        events = []
        for log in receipt["logs"]:
            topic0 = log["topics"][0] if log["topics"] else None
            name = topics.get(topic0)
            if name is None:
                events.append({"event": "UNKNOWN-LOG",
                               "args": {"topics": [t.hex() for t in log["topics"]],
                                        "data": log["data"].hex()},
                               "logIndex": log["logIndex"]})
                continue
            ev = getattr(self.contract.events, name)().process_log(log)
            args = {}
            for key, val in dict(ev["args"]).items():
                args[key] = self.role(val) if isinstance(val, str) else val
            events.append({"event": name, "args": args,
                           "logIndex": log["logIndex"]})
        events.sort(key=lambda e: e["logIndex"])
        for e in events:
            del e["logIndex"]
        return events

    def attempt(self, fn_name, args, sender_role):
        """Call then transact; observe return value / revert / events.

        The .call() simulates without changing state, so a revert is
        observed without a transaction; a success is then applied with
        .transact() and its receipt logs decoded. Returns
        {"outcome": "ok", "return": ..., "events": [...]} or
        {"outcome": "revert", "revert": {"error": ..., "args": {...}}}.
        """
        fn = getattr(self.contract.functions, fn_name)(*args)
        sender = self.accts[sender_role]
        try:
            ret = fn.call({"from": sender})
        except Exception as exc:  # noqa: BLE001 - reverts surface here
            return {"outcome": "revert",
                    "revert": decode_revert(exc, self.error_table, self.roles)}
        tx_hash = fn.transact({"from": sender})
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        return {"outcome": "ok", "return": ret,
                "status": receipt["status"],
                "events": self.decode_events(receipt)}


# ---------------------------------------------------------------------------
# scenarios B1-B10 (behavior.md). Each returns (observations, Checks).
# Scenarios run sequentially on one deployment per language, sharing state.
# ---------------------------------------------------------------------------

def scen_b1(ctx, w3, abi, bytecode):
    """B1: deploy with supply 1,000."""
    checks = Checks()
    token = w3.eth.contract(abi=abi, bytecode=bytecode)
    tx = token.constructor(TOKEN_NAME, TOKEN_SYMBOL, SUPPLY).transact(
        {"from": ctx.accts["A"]})
    receipt = w3.eth.wait_for_transaction_receipt(tx)
    ctx.contract = w3.eth.contract(address=receipt["contractAddress"], abi=abi)
    obs = {
        "status": receipt["status"],
        "events": ctx.decode_events(receipt),
        "name": ctx.contract.functions.name().call(),
        "symbol": ctx.contract.functions.symbol().call(),
        "decimals": ctx.contract.functions.decimals().call(),
        "state": ctx.snapshot(),
    }
    checks.check("receipt status 1", receipt["status"] == 1,
                 "status=%s" % receipt["status"])
    checks.check("name", obs["name"] == TOKEN_NAME, obs["name"])
    checks.check("symbol", obs["symbol"] == TOKEN_SYMBOL, obs["symbol"])
    checks.check("decimals 18", obs["decimals"] == 18,
                 "decimals=%s" % obs["decimals"])
    checks.check("totalSupply 1000", obs["state"]["totalSupply"] == SUPPLY)
    checks.check("deployer balance 1000", obs["state"]["bal_A"] == SUPPLY)
    checks.check("deploy event Transfer(ZERO, A, 1000)",
                 obs["events"] == [{"event": "Transfer",
                                    "args": {"from": "ZERO", "to": "A",
                                             "value": SUPPLY}}],
                 json.dumps(obs["events"]))
    checks.check("invariant sum==supply",
                 obs["state"]["invariant_sum_eq_supply"])
    return obs, checks


def scen_b2(ctx):
    """B2: transfer 250 to B."""
    checks = Checks()
    res = ctx.attempt("transfer", [ctx.accts["B"], 250], "A")
    obs = {"call": res, "state": ctx.snapshot()}
    checks.check("transfer returns true", res.get("return") is True,
                 json.dumps(res, default=str))
    checks.check("A 750", obs["state"]["bal_A"] == 750)
    checks.check("B 250", obs["state"]["bal_B"] == 250)
    checks.check("event Transfer(A, B, 250)",
                 res.get("events") == [{"event": "Transfer",
                                        "args": {"from": "A", "to": "B",
                                                 "value": 250}}],
                 json.dumps(res.get("events")))
    checks.check("invariant sum==supply",
                 obs["state"]["invariant_sum_eq_supply"])
    return obs, checks


def _revert_scenario(ctx, fn_name, args, sender_role, want_error, want_args):
    """Shared shape for B3/B4/B7/B9: expect a revert, state unchanged."""
    checks = Checks()
    before = ctx.snapshot()
    res = ctx.attempt(fn_name, args, sender_role)
    after = ctx.snapshot()
    obs = {"call": res, "state_before": before, "state_after": after}
    checks.check("reverts %s" % want_error,
                 res.get("outcome") == "revert"
                 and res.get("revert", {}).get("error") == want_error,
                 json.dumps(res, default=str))
    checks.check("revert args %s" % (want_args,),
                 res.get("revert", {}).get("args") == want_args,
                 json.dumps(res.get("revert"), default=str))
    checks.check("state unchanged on revert", before == after)
    return obs, checks


def scen_b3(ctx):
    """B3: transfer 751 (over balance) reverts InsufficientBalance."""
    return _revert_scenario(
        ctx, "transfer", [ctx.accts["B"], 751], "A",
        "InsufficientBalance",
        {"account": "A", "balance": 750, "needed": 751})


def scen_b4(ctx):
    """B4: transfer to the zero address reverts ZeroAddress."""
    return _revert_scenario(
        ctx, "transfer", [ZERO, 1], "A", "ZeroAddress", {})


def scen_b5(ctx):
    """B5: transfer 0 to B succeeds; balances unchanged; event emitted."""
    checks = Checks()
    before = ctx.snapshot()
    res = ctx.attempt("transfer", [ctx.accts["B"], 0], "A")
    after = ctx.snapshot()
    obs = {"call": res, "state_before": before, "state_after": after}
    checks.check("transfer returns true", res.get("return") is True,
                 json.dumps(res, default=str))
    checks.check("balances unchanged", before == after)
    checks.check("event Transfer(A, B, 0)",
                 res.get("events") == [{"event": "Transfer",
                                        "args": {"from": "A", "to": "B",
                                                 "value": 0}}],
                 json.dumps(res.get("events")))
    return obs, checks


def scen_b6(ctx):
    """B6: approve C for 100, then C transferFrom A->D 60."""
    checks = Checks()
    ap = ctx.attempt("approve", [ctx.accts["C"], 100], "A")
    allow_mid = ctx.contract.functions.allowance(
        ctx.accts["A"], ctx.accts["C"]).call()
    tf = ctx.attempt("transferFrom",
                     [ctx.accts["A"], ctx.accts["D"], 60], "C")
    obs = {"approve": ap, "allowance_after_approve": allow_mid,
           "transferFrom": tf, "state": ctx.snapshot()}
    checks.check("approve returns true", ap.get("return") is True,
                 json.dumps(ap, default=str))
    checks.check("event Approval(A, C, 100)",
                 ap.get("events") == [{"event": "Approval",
                                       "args": {"owner": "A", "spender": "C",
                                                "value": 100}}],
                 json.dumps(ap.get("events")))
    checks.check("allowance 100 after approve", allow_mid == 100)
    checks.check("transferFrom returns true", tf.get("return") is True,
                 json.dumps(tf, default=str))
    checks.check("event Transfer(A, D, 60)",
                 tf.get("events") == [{"event": "Transfer",
                                       "args": {"from": "A", "to": "D",
                                                "value": 60}}],
                 json.dumps(tf.get("events")))
    checks.check("A 690", obs["state"]["bal_A"] == 690)
    checks.check("D 60", obs["state"]["bal_D"] == 60)
    checks.check("allowance 40", obs["state"]["allow_A_C"] == 40)
    checks.check("invariant sum==supply",
                 obs["state"]["invariant_sum_eq_supply"])
    return obs, checks


def scen_b7(ctx):
    """B7: C transferFrom A->D 41 (over remaining allowance) reverts."""
    return _revert_scenario(
        ctx, "transferFrom",
        [ctx.accts["A"], ctx.accts["D"], 41], "C",
        "InsufficientAllowance",
        {"spender": "C", "allowance": 40, "needed": 41})


def scen_b8(ctx):
    """B8: approve C for 0 revokes the allowance."""
    checks = Checks()
    res = ctx.attempt("approve", [ctx.accts["C"], 0], "A")
    obs = {"call": res, "state": ctx.snapshot()}
    checks.check("approve returns true", res.get("return") is True,
                 json.dumps(res, default=str))
    checks.check("event Approval(A, C, 0)",
                 res.get("events") == [{"event": "Approval",
                                        "args": {"owner": "A", "spender": "C",
                                                 "value": 0}}],
                 json.dumps(res.get("events")))
    checks.check("allowance 0", obs["state"]["allow_A_C"] == 0)
    return obs, checks


def scen_b9(ctx):
    """B9: transferFrom with allowance but insufficient balance reverts.

    Setup: A approves C for 1000 while A holds only 690, so the
    allowance check passes and the balance check must fail.
    """
    checks = Checks()
    setup = ctx.attempt("approve", [ctx.accts["C"], 1000], "A")
    before = ctx.snapshot()
    res = ctx.attempt("transferFrom",
                      [ctx.accts["A"], ctx.accts["D"], 691], "C")
    after = ctx.snapshot()
    obs = {"setup_approve": setup, "call": res,
           "state_before": before, "state_after": after}
    checks.check("setup approve returns true", setup.get("return") is True,
                 json.dumps(setup, default=str))
    checks.check("setup allowance 1000", before["allow_A_C"] == 1000)
    checks.check("reverts InsufficientBalance",
                 res.get("outcome") == "revert"
                 and res.get("revert", {}).get("error") == "InsufficientBalance",
                 json.dumps(res, default=str))
    checks.check("revert args (A, 690, 691)",
                 res.get("revert", {}).get("args") ==
                 {"account": "A", "balance": 690, "needed": 691},
                 json.dumps(res.get("revert"), default=str))
    checks.check("state unchanged on revert", before == after)
    checks.check("allowance still 1000", after["allow_A_C"] == 1000)
    return obs, checks


def scen_b10(ctx):
    """B10: full sweep -- sum of all balances equals totalSupply."""
    checks = Checks()
    obs = {"state": ctx.snapshot()}
    state = obs["state"]
    checks.check("totalSupply still 1000", state["totalSupply"] == SUPPLY)
    checks.check("A 690", state["bal_A"] == 690)
    checks.check("B 250", state["bal_B"] == 250)
    checks.check("C 0", state["bal_C"] == 0)
    checks.check("D 60", state["bal_D"] == 60)
    checks.check("ZERO 0", state["bal_ZERO"] == 0)
    checks.check("sum == totalSupply", state["invariant_sum_eq_supply"],
                 "sum=%s supply=%s" % (state["sum_balances"],
                                       state["totalSupply"]))
    return obs, checks


# ---------------------------------------------------------------------------
# extra probes X1/X2 (reported, not gated -- see module docstring)
# ---------------------------------------------------------------------------

def probe_x1(ctx):
    """X1: transferFrom to the zero address WITH sufficient allowance.

    Both check orders agree here: the allowance check passes, then the
    zero-address check must fire. Expect ZeroAddress() everywhere.
    """
    setup = ctx.attempt("approve", [ctx.accts["C"], 100], "A")
    before = ctx.snapshot()
    res = ctx.attempt("transferFrom",
                      [ctx.accts["A"], ZERO, 10], "C")
    after = ctx.snapshot()
    return {"setup_approve": setup, "call": res,
            "state_before": before, "state_after": after}


def probe_x2(ctx):
    """X2: transferFrom to the zero address with INSUFFICIENT allowance.

    behavior.md lists the transferFrom checks as ZeroAddress, then
    allowance, then balance, but only pins "allowance-then-balance".
    An emitter that spends allowance first (ailang) reverts
    InsufficientAllowance here; one that checks the destination first
    (skynet, reptilian) reverts ZeroAddress. Both leave state unchanged.
    """
    setup = ctx.attempt("approve", [ctx.accts["C"], 5], "A")
    before = ctx.snapshot()
    res = ctx.attempt("transferFrom",
                      [ctx.accts["A"], ZERO, 10], "C")
    after = ctx.snapshot()
    return {"setup_approve": setup, "call": res,
            "state_before": before, "state_after": after}


SCENARIOS = [
    ("B2", "transfer 250 to B", scen_b2),
    ("B3", "transfer 751 over balance", scen_b3),
    ("B4", "transfer to zero address", scen_b4),
    ("B5", "transfer 0 to B", scen_b5),
    ("B6", "approve C 100, transferFrom 60", scen_b6),
    ("B7", "transferFrom 41 over allowance", scen_b7),
    ("B8", "approve C for 0", scen_b8),
    ("B9", "transferFrom, allowance ok, balance short", scen_b9),
    ("B10", "full sweep: sum == totalSupply", scen_b10),
]

PROBES = [
    ("X1", "transferFrom to zero, allowance ok", probe_x1),
    ("X2", "transferFrom to zero, allowance short", probe_x2),
]


# ---------------------------------------------------------------------------
# runner
# ---------------------------------------------------------------------------

def run_language(lang, spec, error_table, abi, bytecode, run_probes=True):
    """Fresh chain, deploy, run B1-B10 (+ probes). Returns (results, probes).

    results: {scenario id: (observations, Checks)}; probes: {id: obs}.
    """
    w3 = Web3(Web3.EthereumTesterProvider(EthereumTester(PyEVMBackend())))
    accts = {"A": w3.eth.accounts[0], "B": w3.eth.accounts[1],
             "C": w3.eth.accounts[2], "D": w3.eth.accounts[3]}
    ctx = Ctx(w3, accts, spec, error_table)
    results = {"B1": scen_b1(ctx, w3, abi, bytecode)}
    for sid, _label, fn in SCENARIOS:
        results[sid] = fn(ctx)
    probes = {}
    if run_probes:
        for pid, _label, fn in PROBES:
            probes[pid] = fn(ctx)
    return results, probes


def _canon(obs):
    return json.dumps(obs, sort_keys=True, default=str)


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="behavior_test.py",
        description="Behavioral harness for the X2 ERC-20 parity corpus: "
                    "deploy each golden contract on py-evm and run B1-B10.")
    parser.add_argument("--lang", choices=LANGS, default=None,
                        help="run only one language (default: all three)")
    parser.add_argument("--skip-probes", action="store_true",
                        help="skip the extra X1/X2 probes")
    args = parser.parse_args(argv)

    langs = (args.lang,) if args.lang else LANGS
    failures = 0
    spec = load_spec()
    error_table = build_error_table(spec)
    print("behavior: ERC-20 %s (spec.json) on py-evm" % spec["name"])

    solc = find_solc()
    if solc is None:
        print("error: solc not found (SOLC env, ~/.local/bin/solc, or PATH).",
              file=sys.stderr)
        return 2

    compiled = {}
    for lang in langs:
        try:
            abi, bytecode = compile_golden(solc, lang)
        except Exception as exc:  # noqa: BLE001 - runner reports, continues
            failures += 1
            print("FAIL compile %s: %s" % (lang, exc))
            continue
        missing = check_abi_matches_spec(abi, spec)
        if missing:
            failures += 1
            print("FAIL ABI %s missing spec entries: %s"
                  % (lang, ", ".join(missing)))
            continue
        compiled[lang] = (abi, bytecode)
        print("OK   compile %s (solc, ABI matches spec.json)" % lang)

    if len(compiled) != len(langs):
        print("behavior: FAILED (%d failure(s); compilation incomplete)"
              % failures)
        return 1

    all_results = {}
    all_probes = {}
    for lang in langs:
        try:
            results, probes = run_language(
                lang, spec, error_table, *compiled[lang],
                run_probes=not args.skip_probes)
        except Exception as exc:  # noqa: BLE001 - runner reports, continues
            failures += 1
            print("FAIL run %s: %s" % (lang, exc))
            continue
        all_results[lang] = results
        all_probes[lang] = probes

    if len(all_results) != len(langs):
        print("behavior: FAILED (%d failure(s); run incomplete)" % failures)
        return 1

    # Per-language, per-scenario expected-value checks.
    print()
    print("expected-value checks (behavior.md):")
    labels = {"B1": "deploy with supply 1000"}
    labels.update({s[0]: s[1] for s in SCENARIOS})
    for lang in langs:
        for sid in ["B1"] + [s[0] for s in SCENARIOS]:
            _obs, checks = all_results[lang][sid]
            status = "PASS" if checks.ok else "FAIL"
            if not checks.ok:
                failures += 1
            print("  [%s] %s %-38s %s"
                  % (lang, sid, labels[sid], status))
            for label, ok, detail in checks.items:
                if not ok:
                    print("        - %s%s" % (
                        label, (" :: " + detail) if detail else ""))

    # Cross-language comparison of the full observation traces.
    print()
    print("cross-language comparison (identical observations required):")
    for sid in ["B1"] + [s[0] for s in SCENARIOS]:
        canon = {lang: _canon(all_results[lang][sid][0]) for lang in langs}
        ref = canon[langs[0]]
        if all(v == ref for v in canon.values()):
            print("  %s identical across %s"
                  % (sid, ", ".join(langs)))
        else:
            failures += 1
            print("  %s MISMATCH across languages:" % sid)
            for lang in langs:
                print("    [%s] %s" % (lang, canon[lang]))

    # Extra probes: reported, never gated (see module docstring).
    if not args.skip_probes:
        print()
        print("extra probes (reported, not gated):")
        for pid, label, _fn in PROBES:
            calls = {}
            for lang in langs:
                call = all_probes[lang][pid]["call"]
                if call.get("outcome") == "revert":
                    calls[lang] = "revert %s %s" % (
                        call["revert"].get("error"),
                        json.dumps(call["revert"].get("args"),
                                   sort_keys=True, default=str))
                else:
                    calls[lang] = "ok return=%s" % (call.get("return"),)
            agree = len(set(calls.values())) == 1
            print("  %s %-38s %s" % (
                pid, label, "agree" if agree else "DIVERGE"))
            for lang in langs:
                print("    [%s] %s" % (lang, calls[lang]))
            if not agree:
                print("    NOTE: real behavioral difference between the "
                      "emitters; see behavior.md (check order).")

    print()
    if failures:
        print("behavior: FAILED (%d failure(s))" % failures)
        return 1
    print("behavior: PASS (B1-B10 pass for %s; observations identical "
          "across languages)" % ", ".join(langs))
    return 0


if __name__ == "__main__":
    sys.exit(main())
