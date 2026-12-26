"""SEAL-style sealed promotion, lineage and rollback.

A champion record is sealed with sha256(canonical record + previous seal),
so lineage.jsonl is a hash chain: editing any past entry breaks every seal
after it. champion.json is only written by promote()/rollback() after the
guard passes, and the paper bot refuses a champion whose seal or genome does
not verify (it falls back to the built-in 1.0.0 strategy).

Promotion and rollback events are also written as CIOS journal lines
("INF ..."/"WRN ...") using SEAL's contrib/seal/cios_journal.py formatter.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import time
from pathlib import Path

from .genome import complete_genome, validate_py

GENESIS = "0" * 64
CIOS_LOG = Path(os.environ.get("CIOS_EVOLVE_LOG", "/home/ec2-user/cios/out/evolve_cios.log"))
SEAL_JOURNAL = Path(os.environ.get("CIOS_SEAL_JOURNAL", "/home/ec2-user/cios/repo/contrib/seal/cios_journal.py"))


def _seal_formatter():
    try:
        spec = importlib.util.spec_from_file_location("cios_seal_journal", str(SEAL_JOURNAL))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.format_line, mod.INFO, mod.WARN
    except Exception:
        def fmt(level, msg):
            return ("WRN " if level == 1 else "INF ") + msg[:79] + "\n"
        return fmt, 0, 1


def cios_log(message: str, warn: bool = False, path: Path | None = None) -> str:
    fmt, info, wrn = _seal_formatter()
    line = fmt(wrn if warn else info, message)
    p = Path(path) if path else CIOS_LOG
    try:
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("a") as f:
            f.write(line)
    except OSError:
        pass
    return line


def canonical(rec: dict) -> str:
    body = {k: v for k, v in rec.items() if k != "seal"}
    return json.dumps(body, sort_keys=True, separators=(",", ":"), default=str)


def compute_seal(rec: dict) -> str:
    return hashlib.sha256((canonical(rec) + rec.get("prev_seal", GENESIS)).encode()).hexdigest()


class SealStore:
    def __init__(self, root):
        self.root = Path(root)
        self.champion_path = self.root / "champion.json"
        self.lineage_path = self.root / "lineage.jsonl"
        self.archive = self.root / "champions"

    # ---- reading -----------------------------------------------------
    def lineage(self) -> list:
        if not self.lineage_path.exists():
            return []
        out = []
        with self.lineage_path.open() as f:
            for line in f:
                line = line.strip()
                if line:
                    out.append(json.loads(line))
        return out

    def verify_chain(self) -> tuple[bool, str]:
        prev = GENESIS
        for i, rec in enumerate(self.lineage()):
            if rec.get("prev_seal") != prev:
                return False, "chain break at entry %d" % i
            if compute_seal(rec) != rec.get("seal"):
                return False, "bad seal at entry %d" % i
            prev = rec["seal"]
        return True, "ok"

    def head_seal(self) -> str:
        lin = self.lineage()
        return lin[-1]["seal"] if lin else GENESIS

    def current(self) -> dict | None:
        if not self.champion_path.exists():
            return None
        return json.loads(self.champion_path.read_text())

    def load_verified(self, fee: float) -> tuple[dict | None, str]:
        """Champion genome only if its seal, the chain and the genome all verify."""
        try:
            rec = self.current()
        except Exception as e:
            return None, "unreadable champion: " + type(e).__name__
        if rec is None:
            return None, "no champion"
        if compute_seal(rec) != rec.get("seal"):
            return None, "champion seal mismatch"
        ok, why = self.verify_chain()
        if not ok:
            return None, "lineage " + why
        if self.head_seal() != rec["seal"]:
            return None, "champion is not the lineage head"
        if rec.get("kind") == "baseline":
            return None, "baseline selected"
        genome = complete_genome(rec.get("genome"))
        ok, why = validate_py(genome, fee)
        if not ok:
            return None, "genome invalid: " + why
        out = dict(rec)
        out["genome"] = genome
        return out, "ok"

    def get(self, champion_id: str) -> dict | None:
        p = self.archive / (champion_id + ".json")
        if p.exists():
            return json.loads(p.read_text())
        for rec in self.lineage():
            if rec.get("id") == champion_id:
                return rec
        return None

    # ---- writing (guarded) -------------------------------------------
    def _commit(self, rec: dict) -> dict:
        ok, why = self.verify_chain()
        if not ok:
            raise RuntimeError("refusing to extend a broken lineage: " + why)
        rec = dict(rec)
        rec["prev_seal"] = self.head_seal()
        rec["seal"] = compute_seal(rec)
        self.root.mkdir(parents=True, exist_ok=True)
        self.archive.mkdir(parents=True, exist_ok=True)
        (self.archive / (rec["id"] + ".json")).write_text(json.dumps(rec, indent=1, sort_keys=True))
        with self.lineage_path.open("a") as f:
            f.write(json.dumps(rec, sort_keys=True) + "\n")
        tmp = self.champion_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(rec, indent=1, sort_keys=True))
        os.replace(tmp, self.champion_path)
        return rec

    def promote(self, genome: dict, metrics: dict, guard: dict, parent: str | None, fee: float,
                kind: str = "promotion", note: str = "") -> dict:
        """guard must show every check passed; anything else is refused."""
        required = ("python_validate", "skynet_validate", "oos_margin", "oos_positive",
                    "oos_trades", "oos_drawdown", "val_positive")
        if kind == "promotion":
            missing = [k for k in required if guard.get(k) is not True]
            if missing:
                raise RuntimeError("promotion refused; failed checks: " + ", ".join(missing))
        ok, why = validate_py(genome, fee)
        if not ok:
            raise RuntimeError("promotion refused: " + why)
        now = time.time()
        rec = {
            "id": "%s-%s" % (kind[:4], time.strftime("%Y%m%dT%H%M%SZ", time.gmtime(now))) + "-" +
                  hashlib.sha256(json.dumps(genome, sort_keys=True).encode()).hexdigest()[:8],
            "kind": kind, "created": now, "parent": parent, "genome": genome,
            "metrics": metrics, "guard": guard, "note": note,
        }
        rec = self._commit(rec)
        cios_log("evolve %s %s" % (kind, rec["id"]))
        return rec

    def rollback(self, target: str, fee: float, baseline_genome: dict | None = None) -> dict:
        """Make a prior champion (by id) current again, or 'baseline'."""
        if target == "baseline":
            g = baseline_genome
            kind = "baseline"
            note = "rollback to built-in 1.0.0 strategy"
        else:
            old = self.get(target)
            if old is None:
                raise KeyError("no champion with id " + target)
            g = old["genome"]
            kind = "rollback"
            note = "rollback to " + target
        rec = self.promote(g, {}, {"rollback": True}, parent=target, fee=fee, kind=kind, note=note)
        cios_log("evolve rollback -> %s" % target, warn=True)
        return rec
