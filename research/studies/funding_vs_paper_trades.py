#!/usr/bin/env python3
"""Paper-only: krakenbot paper trade outcomes vs BTC perp funding at entry.

Reads the paper bot journal (JSONL with PAPER_POSITION / PAPER_EXIT events;
never written to) and Kraken Futures public hourly funding for PF_XBTUSD,
then groups closed paper trades by the funding-rate tercile at entry.
Usage:
  python3 research/studies/funding_vs_paper_trades.py JOURNAL FUNDING.json

JOURNAL may be a single .jsonl file or the bot's data directory. Given a
directory, every rotated journal-*.jsonl (oldest first, by the timestamp in
the name) and then the live journal.jsonl are read in order, so the study
keeps working after the bot rotates its journal at 100 MB.
"""

from __future__ import annotations

import bisect
import datetime as dt
import json
import statistics as st
import sys
from pathlib import Path


def load_funding(path):
    rows = json.loads(Path(path).read_text())["rates"]
    pts = sorted((dt.datetime.fromisoformat(r["timestamp"]).timestamp(),
                  float(r["relativeFundingRate"])) for r in rows)
    return [p[0] for p in pts], [p[1] for p in pts]


def funding_at(ts, times, vals):
    i = bisect.bisect_right(times, ts) - 1
    if i < 0 or ts - times[i] > 2 * 3600:
        return None
    return vals[i]


def journal_files(path) -> list[Path]:
    """Journal files to read, oldest first. A directory expands to its
    rotated journal-*.jsonl files (sorted by name, which embeds the UTC
    rotation time) followed by the live journal.jsonl."""
    p = Path(path)
    if not p.is_dir():
        return [p]
    files = sorted(p.glob("journal-*.jsonl"))
    if (p / "journal.jsonl").is_file():
        files.append(p / "journal.jsonl")
    if not files:
        raise SystemExit(f"no journal*.jsonl files in {p}")
    return files


def _lines(files):
    for fp in files:
        with open(fp) as f:
            yield from f


def trades(journal):
    open_pos = {}
    for line in _lines(journal_files(journal)):
        if '"PAPER_' not in line:
            continue
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        ev = e.get("event")
        if ev == "PAPER_POSITION":
            open_pos[e["pair"]] = (e["ts"], float(e.get("entry") or 0) * float(e.get("qty") or 0))
        elif ev == "PAPER_EXIT" and e["pair"] in open_pos:
            entry_ts, notional = open_pos.pop(e["pair"])
            yield {"pair": e["pair"], "entry_ts": entry_ts, "exit_ts": e["ts"],
                   "pnl": float(e.get("pnl", 0.0)), "reason": e.get("reason"),
                   "ret": float(e.get("pnl", 0.0)) / notional if notional else None}


def main(argv):
    journal, fpath = argv[1], argv[2]
    times, vals = load_funding(fpath)
    rows = []
    for t in trades(journal):
        f = funding_at(t["entry_ts"], times, vals)
        if f is not None and t["ret"] is not None:
            rows.append((f, t))
    if len(rows) < 9:
        raise SystemExit(f"too few matched trades: {len(rows)}")
    edges = st.quantiles([r[0] for r in rows], n=3, method="inclusive")
    groups = {"low": [], "mid": [], "high": []}
    for f, t in rows:
        k = "low" if f <= edges[0] else ("high" if f > edges[1] else "mid")
        groups[k].append(t)

    def summ(ts):
        return {"n": len(ts), "win_rate": sum(t["pnl"] > 0 for t in ts) / len(ts),
                "mean_ret": st.fmean(t["ret"] for t in ts),
                "total_pnl": sum(t["pnl"] for t in ts)}

    first = min(t["entry_ts"] for _, t in rows)
    last = max(t["exit_ts"] for _, t in rows)
    out = {
        "matched_trades": len(rows),
        "window_utc": [dt.datetime.fromtimestamp(first, dt.UTC).isoformat(timespec="minutes"),
                       dt.datetime.fromtimestamp(last, dt.UTC).isoformat(timespec="minutes")],
        "funding_tercile_edges": edges,
        "by_funding_tercile": {k: summ(v) for k, v in groups.items() if v},
        "all": summ([t for _, t in rows]),
        "pearson_funding_vs_trade_ret": st.correlation([r[0] for r in rows],
                                                       [r[1]["ret"] for r in rows]),
    }
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main(sys.argv)
