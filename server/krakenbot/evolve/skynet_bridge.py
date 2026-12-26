"""Run the Skynet genome rules (genome_rules.sky) from Python.

Each batch writes one small driver .sky file that imports the rules, runs a
list of operations, and prints one line per result. The driver runs under
the CIOS Skynet launcher (nice 19, its own venv). No network, no secrets.
"""

from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path

from .effects import require
from .genome import SPEC

RULES = Path(__file__).with_name("genome_rules.sky")
LAUNCHER = os.environ.get("CIOS_SKYNET", "/home/ec2-user/cios/bin/skynet")
WORKDIR = os.environ.get("CIOS_EVOLVE_WORK", "/home/ec2-user/cios/evolve/work")


class SkynetUnavailable(RuntimeError):
    pass


def _lit(v) -> str:
    if type(v) is bool:
        return "true" if v else "false"
    if type(v) is int:
        return str(v)
    if type(v) is float:
        r = repr(v)
        if "inf" in r or "nan" in r:
            raise ValueError("non-finite gene")
        if "." not in r and "e" not in r:
            r += ".0"
        return r
    if type(v) is str:
        return '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'
    raise TypeError("unsupported gene type: " + type(v).__name__)


def _map(g: dict) -> str:
    return "{" + ", ".join(_lit(k) + ": " + _lit(v) for k, v in g.items()) + "}"


def decode(line: str) -> dict:
    out = {}
    for part in line.strip().split(";"):
        if not part:
            continue
        k, v = part.split("=", 1)
        kind = SPEC[k][0]
        out[k] = float(v) if kind == "float" else int(v)
    return out


def _run(body: str, timeout: int = 120) -> list:
    require("subprocess.skynet")
    if not Path(LAUNCHER).exists():
        raise SkynetUnavailable("Skynet launcher missing: " + LAUNCHER)
    Path(WORKDIR).mkdir(parents=True, exist_ok=True)
    src = 'import ' + _lit(str(RULES.resolve())) + ' as rules;\n' + body
    fd, path = tempfile.mkstemp(prefix="drv_", suffix=".sky", dir=WORKDIR)
    try:
        with os.fdopen(fd, "w") as f:
            f.write(src)
        p = subprocess.run([LAUNCHER, path], capture_output=True, text=True, timeout=timeout)
    finally:
        try:
            os.unlink(path)
        except OSError:
            pass
    if p.returncode != 0:
        raise SkynetUnavailable("Skynet fault: " + (p.stderr or "").strip()[:400])
    return [ln for ln in p.stdout.splitlines() if ln.strip()]


def run_ops(ops: list) -> list:
    """ops: ("mutate", g, seed, rate) | ("cross", a, b, seed) | ("validate", g, fee).

    Returns, per op, a genome dict (mutate/cross) or (ok, message) (validate).
    """
    lines = []
    for op in ops:
        if op[0] == "mutate":
            lines.append("print(\"G|\" + rules.encode(rules.mutate(%s, %d, %s)));"
                         % (_map(op[1]), int(op[2]), _lit(float(op[3]))))
        elif op[0] == "cross":
            lines.append("print(\"G|\" + rules.encode(rules.crossover(%s, %s, %d)));"
                         % (_map(op[1]), _map(op[2]), int(op[3])))
        elif op[0] == "validate":
            lines.append("{ let v = rules.validate(%s, %s); if is_ok(v) { print(\"V|ok\"); } else { print(\"V|err|\" + unwrap_err(v)); } }"
                         % (_map(op[1]), _lit(float(op[2]))))
        else:
            raise ValueError("unknown op " + str(op[0]))
    out = _run("\n".join(lines) + "\n")
    if len(out) != len(ops):
        raise SkynetUnavailable("Skynet returned %d lines for %d ops" % (len(out), len(ops)))
    res = []
    for ln in out:
        if ln.startswith("G|"):
            res.append(decode(ln[2:]))
        elif ln.startswith("V|ok"):
            res.append((True, "ok"))
        elif ln.startswith("V|err|"):
            res.append((False, ln[6:]))
        else:
            raise SkynetUnavailable("unexpected Skynet output: " + ln[:120])
    return res


def spec_from_skynet() -> dict:
    out = _run('print(rules.encode_spec());\n')
    spec = {}
    for part in out[0].split(";"):
        if not part:
            continue
        name, kind, rest = part.split(":", 2)
        if kind == "float":
            lo, hi, sig = rest.split(":")
            spec[name] = ("float", float(lo), float(hi), float(sig))
        else:
            opts = [int(x) for x in rest.strip("[]").split(",") if x.strip()]
            spec[name] = ("choice", opts)
    return spec
