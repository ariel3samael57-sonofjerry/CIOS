#!/usr/bin/env python3
"""Cross-language parity runner (X2).

Regenerates each language's ERC-20 output from the shared spec, diffs
it against the golden files, compiles all three with solc, and checks
that all three expose exactly the golden ABI.

    python3.11 parity/run_parity.py            # verify (default)
    python3.11 parity/run_parity.py --update-golden   # rewrite goldens

Requires python3.11 (the Skynet package needs 3.10+), solc 0.8.39, and
cargo (for the Reptilian emitter). One command, no arguments, exit 0
on pass and 1 on any drift or failure.

How each language is regenerated (deterministically, through its real
emitter code path):

- AI lang: contrib/ai-lang/sol-emit-aigen's parse/prompt/extract/
  review pipeline, driven by the pinned model reply in
  parity/erc20/pinned/ailang_generation.txt instead of a live model
  call. The emitter is LLM-backed, so the reply is pinned: the runner
  still exercises the real prompt building, fence extraction, and
  review gate, and any change to that code that rejects or alters the
  output fails here.
- Skynet: skynet.web3.sol_emit_aigen.generate() with the pinned reply
  in parity/erc20/pinned/skynet_generation.txt as the generation
  function. Same rationale as AI lang.
- Reptilian: the minimal Solidity emitter in rept-contract
  (cargo run -p rept-contract --example emit_erc20). The
  rept-contract DSL cannot express an ERC-20 yet (i64 scalar state,
  no parameters, no mappings), so this is a dedicated emitter for the
  shared ERC-20 shape, not a general DSL-to-Solidity compiler.

Compilation mirrors tools/compile-solidity-templates.sh (same solc
flags, same OpenZeppelin resolution) but compiles only the three
parity outputs, so parity stays hermetic: an unrelated template
regression must not fail this runner.

What this verifies (and what it does not):

- (a) all three emitted contracts compile clean with solc 0.8.39.
- (b) all three expose exactly the same interface (ABI equality
      against golden/abi.json, including functions, events, errors,
      and the public state-variable getters).
- It does NOT verify behavioral equivalence (same calls, same
  results): there is no local EVM on the CIOS host. The shared
  behavior specification and the harness scenario list live in
  parity/erc20/behavior.md; the harness is follow-up work.

Diagnostics from failing steps are printed in the shared CIOS shape
(file:line:col: CODE: message); see parity/DIAGNOSTICS.md.
"""

from __future__ import annotations

import argparse
import difflib
import importlib.machinery
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
PARITY_DIR = Path(__file__).resolve().parent
ERC20_DIR = PARITY_DIR / "erc20"
GOLDEN_DIR = ERC20_DIR / "golden"
PINNED_DIR = ERC20_DIR / "pinned"

LANGS = ("ailang", "skynet", "reptilian")

# solc error text looks like:
#   Error: <message>
#    --> <file>:<line>:<col>:
#      |
#   12 | <source line>
#      | ^^^
_SOLC_LOC_RE = re.compile(r"^\s*-->\s*(.+):(\d+):(\d+):\s*$")
_SOLC_HEAD_RE = re.compile(r"^(Error|Warning):\s*(.*)$")


def fail(msg):
    print("FAIL " + msg)
    return False


def ok(msg):
    print("OK   " + msg)
    return True


def find_solc():
    solc = os.environ.get("SOLC", "solc")
    if shutil.which(solc) is None:
        print("error: solc not found (SOLC=%s). Install solc 0.8.39 or set SOLC."
              % solc, file=sys.stderr)
        return None
    return solc


def find_oz_node_modules():
    if os.environ.get("OZ_NODE_MODULES"):
        cand = Path(os.environ["OZ_NODE_MODULES"])
        if (cand / "@openzeppelin" / "contracts").is_dir():
            return cand
    for cand in (REPO_ROOT / "node_modules",
                 Path.home() / "cios" / "opt" / "openzeppelin" / "node_modules"):
        if (cand / "@openzeppelin" / "contracts").is_dir():
            return cand
    return None


def load_spec():
    with open(ERC20_DIR / "spec.json", encoding="utf-8") as fh:
        return json.load(fh)


def regenerate_ailang(spec):
    """Run the real sol-emit-aigen pipeline with the pinned reply."""
    script = REPO_ROOT / "contrib" / "ai-lang" / "sol-emit-aigen"
    # Extensionless script: give importlib an explicit source loader.
    loader = importlib.machinery.SourceFileLoader("sol_emit_aigen", str(script))
    mod_spec = importlib.util.spec_from_loader("sol_emit_aigen", loader)
    mod = importlib.util.module_from_spec(mod_spec)
    loader.exec_module(mod)
    dsl_text = (ERC20_DIR / "erc20.dsl").read_text(encoding="utf-8")
    parsed = mod.parse_dsl(dsl_text)
    if parsed["name"] == "Unknown":
        raise RuntimeError("sol-emit-aigen could not parse the contract name "
                           "from parity/erc20/erc20.dsl")
    prompt = mod.build_prompt(parsed, dsl_text)
    if spec["name"] not in prompt:
        raise RuntimeError("generated prompt does not mention the spec "
                           "contract name %s" % spec["name"])
    pinned = (PINNED_DIR / "ailang_generation.txt").read_text(encoding="utf-8")
    source = mod.extract_solidity(pinned)
    issues = mod.review(source, parsed["name"], str(ERC20_DIR / "erc20.dsl"))
    if issues:
        raise RuntimeError("sol-emit-aigen review failed:\n  - "
                           + "\n  - ".join(issues))
    return source


def _skynet_spec(spec):
    """Derive the sol_emit_aigen spec dict from the shared spec.json."""
    def params(ps):
        return ", ".join("%s %s" % (p["type"], p["name"]) for p in ps)

    functions = []
    for fn in spec["functions"]:
        functions.append({
            "name": fn["name"],
            "params": params(fn["params"]),
            "returns": ", ".join(r["type"] for r in fn.get("returns", [])),
            "visibility": "public",
        })
    return {
        "name": spec["name"],
        "description": spec["description"],
        "state_vars": [{"type": v["type"], "name": v["name"]}
                       for v in spec["state_vars"]],
        "functions": functions,
    }


def regenerate_skynet(spec):
    """Run the real sol_emit_aigen.generate() with the pinned reply."""
    sys.path.insert(0, str(REPO_ROOT / "lang" / "skynet"))
    from skynet.web3 import sol_emit_aigen as sky_emit

    pinned = (PINNED_DIR / "skynet_generation.txt").read_text(encoding="utf-8")

    def pinned_gen(prompt):
        return pinned

    result = sky_emit.generate(_skynet_spec(spec), pinned_gen)
    return result.source


def regenerate_reptilian(spec):
    """Run the rept-contract minimal Solidity emitter."""
    cargo = shutil.which("cargo")
    if cargo is None:
        raise RuntimeError("cargo not found; cannot run the Reptilian emitter")
    env = dict(os.environ)
    env.setdefault("CARGO_BUILD_JOBS", "1")
    proc = subprocess.run(
        [cargo, "run", "-q", "-p", "rept-contract",
         "--example", "emit_erc20", "--", spec["name"]],
        cwd=str(REPO_ROOT / "contrib" / "reptilian"),
        env=env, capture_output=True, text=True, timeout=1200)
    if proc.returncode != 0:
        raise RuntimeError("cargo run -p rept-contract --example emit_erc20 "
                           "failed:\n%s" % (proc.stderr.strip() or "(no stderr)"))
    if not proc.stdout.strip():
        raise RuntimeError("rept-contract emitter produced no output")
    return proc.stdout


REGENERATORS = {
    "ailang": regenerate_ailang,
    "skynet": regenerate_skynet,
    "reptilian": regenerate_reptilian,
}


def diff_text(golden, regenerated, label):
    """Unified diff of regenerated output vs golden; [] when identical."""
    if golden == regenerated:
        return []
    return list(difflib.unified_diff(
        golden.splitlines(keepends=True),
        regenerated.splitlines(keepends=True),
        fromfile="golden/%s.sol" % label,
        tofile="regenerated/%s.sol" % label))


def solc_diagnostics(stderr, display):
    """Render solc errors in the shared shape `file:line:col: SOLC: msg`.

    Falls back to the raw stderr lines when the output does not match
    solc's usual `Error: ... --> file:line:col:` layout.
    """
    lines = stderr.splitlines()
    out = []
    pending_msg = None
    for line in lines:
        head = _SOLC_HEAD_RE.match(line)
        if head:
            pending_msg = head.group(2).strip()
            continue
        loc = _SOLC_LOC_RE.match(line)
        if loc and pending_msg:
            out.append("%s:%s:%s: SOLC: %s"
                       % (display, loc.group(2), loc.group(3), pending_msg))
            pending_msg = None
            continue
        if line.startswith("Error: ") and pending_msg is None:
            out.append("%s: SOLC: %s" % (display, line[len("Error: "):].strip()))
    if not out:
        out = ["%s: SOLC: %s" % (display, line) for line in lines if line.strip()]
    return out


def compile_and_abi(solc, oz_node_modules, lang, source):
    """Compile one regenerated contract; return (abi, bin) or raise.

    Mirrors tools/compile-solidity-templates.sh: --base-path on a temp
    dir, --include-path for @openzeppelin/contracts.
    """
    display = "parity/erc20/golden/%s.sol" % lang
    with tempfile.TemporaryDirectory(prefix="parity-%s-" % lang) as tmp:
        src = Path(tmp) / ("%s.sol" % lang)
        src.write_text(source, encoding="utf-8")
        cmd = [solc, "--base-path", tmp, "--combined-json", "abi,bin",
               str(src)]
        if oz_node_modules is not None:
            cmd[3:3] = ["--include-path", str(oz_node_modules)]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        if proc.returncode != 0:
            detail = "\n".join(solc_diagnostics(proc.stderr, display))
            raise RuntimeError("solc failed for %s:\n%s" % (lang, detail))
        try:
            payload = json.loads(proc.stdout)
        except ValueError:
            raise RuntimeError("solc output for %s was not JSON:\n%s"
                               % (lang, proc.stdout[:500]))
    contracts = payload.get("contracts") or {}
    if len(contracts) != 1:
        raise RuntimeError("expected exactly one contract in %s output, got %d"
                           % (lang, len(contracts)))
    entry = next(iter(contracts.values()))
    abi = entry.get("abi")
    binary = entry.get("bin") or ""
    if abi is None:
        raise RuntimeError("no ABI in solc output for %s" % lang)
    if not binary:
        raise RuntimeError("empty bytecode in solc output for %s" % lang)
    return abi, binary


def normalize_abi(abi):
    """Canonical ABI: entries sorted by their canonical JSON rendering."""
    rendered = sorted(json.dumps(e, sort_keys=True) for e in abi)
    return [json.loads(r) for r in rendered]


def abi_diff(a, b):
    """Entry-level diff between two normalized ABIs; [] when identical."""
    set_a = {json.dumps(e, sort_keys=True) for e in a}
    set_b = {json.dumps(e, sort_keys=True) for e in b}
    diff = []
    for entry in sorted(set_a - set_b):
        diff.append("- %s" % entry)
    for entry in sorted(set_b - set_a):
        diff.append("+ %s" % entry)
    return diff


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="run_parity.py",
        description="Cross-language parity tests: regenerate each "
                    "language's ERC-20, diff against golden, compile "
                    "with solc, compare ABIs.")
    parser.add_argument(
        "--update-golden",
        action="store_true",
        help="rewrite golden/*.sol and golden/abi.json from the current "
             "regenerated outputs (only when all three compile and their "
             "ABIs agree). Use only for an intentional spec change; "
             "review the diff before committing.")
    args = parser.parse_args(argv)

    failures = 0
    spec = load_spec()
    print("parity: ERC-20 %s (spec.json)" % spec["name"])

    solc = find_solc()
    if solc is None:
        return 2
    oz = find_oz_node_modules()
    if oz is None:
        print("warning: @openzeppelin/contracts not found; compiling "
              "without --include-path (parity contracts are "
              "self-contained, but this differs from "
              "tools/compile-solidity-templates.sh)", file=sys.stderr)

    # 1. Regenerate each language's output and diff against golden.
    regenerated = {}
    for lang in LANGS:
        golden_path = GOLDEN_DIR / ("%s.sol" % lang)
        try:
            golden = golden_path.read_text(encoding="utf-8")
        except OSError as exc:
            failures += 1
            print("FAIL cannot read golden %s: %s" % (golden_path, exc))
            continue
        try:
            regenerated[lang] = REGENERATORS[lang](spec)
        except Exception as exc:  # noqa: BLE001 - runner reports and continues
            failures += 1
            print("FAIL regenerate %s: %s" % (lang, exc))
            continue
        diff = diff_text(golden, regenerated[lang], lang)
        if diff:
            if args.update_golden:
                print("UPDATE %s output differs from golden/%s.sol "
                      "(will rewrite)" % (lang, lang))
            else:
                failures += 1
                print("FAIL %s output drifted from golden/%s.sol:"
                      % (lang, lang))
                for line in diff:
                    print("  " + line, end="" if line.endswith("\n") else "\n")
        else:
            ok("regenerate %s matches golden/%s.sol" % (lang, lang))

    if len(regenerated) != len(LANGS):
        print("parity: FAILED (%d failure(s); regeneration incomplete)"
              % failures)
        return 1

    # 2. Compile all three with solc and extract ABIs.
    abis = {}
    for lang in LANGS:
        try:
            abi, _binary = compile_and_abi(solc, oz, lang, regenerated[lang])
        except Exception as exc:  # noqa: BLE001 - runner reports and continues
            failures += 1
            print("FAIL compile %s: %s" % (lang, exc))
            continue
        abis[lang] = normalize_abi(abi)
        ok("compile %s (solc, bytecode non-empty)" % lang)

    if len(abis) != len(LANGS):
        print("parity: FAILED (%d failure(s); compilation incomplete)"
              % failures)
        return 1

    # 3. The three ABIs must agree with each other.
    reference = abis[LANGS[0]]
    for lang in LANGS[1:]:
        diff = abi_diff(reference, abis[lang])
        if diff:
            failures += 1
            print("FAIL ABI mismatch: %s differs from %s:" % (lang, LANGS[0]))
            for line in diff:
                print("  " + line)
        else:
            ok("ABI %s == ABI %s" % (lang, LANGS[0]))

    # 4. The agreed ABI must match the golden ABI.
    golden_abi_path = GOLDEN_DIR / "abi.json"
    if args.update_golden:
        if failures:
            print("parity: --update-golden refused: %d failure(s) above; "
                  "fix them first" % failures)
            return 1
        for lang in LANGS:
            (GOLDEN_DIR / ("%s.sol" % lang)).write_text(
                regenerated[lang], encoding="utf-8")
        golden_abi_path.write_text(
            json.dumps(reference, indent=2, sort_keys=True) + "\n",
            encoding="utf-8")
        print("parity: golden files rewritten from current outputs "
              "(review the diff before committing)")
        return 0
    try:
        golden_abi = normalize_abi(
            json.loads(golden_abi_path.read_text(encoding="utf-8")))
    except (OSError, ValueError) as exc:
        failures += 1
        print("FAIL cannot read golden ABI %s: %s" % (golden_abi_path, exc))
        print("parity: FAILED (%d failure(s))" % failures)
        return 1
    diff = abi_diff(reference, golden_abi)
    if diff:
        failures += 1
        print("FAIL ABI differs from golden/abi.json:")
        for line in diff:
            print("  " + line)
    else:
        ok("ABI matches golden/abi.json (%d entries)" % len(reference))

    if failures:
        print("parity: FAILED (%d failure(s))" % failures)
        return 1
    print("parity: PASS (3 languages regenerated, compiled, ABI-identical)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
