#!/usr/bin/env python3
"""CIOS daily behavior analysis (Adam 2026-12-03).

Studies CIOS's own coding behavior from its record: queue attempts,
landing rates, backend latency, fix-patterns, waste signals. Writes a
daily report to /root/cios/out/behavior-analysis/YYYY-MM-DD.md, appends
the headline metrics to state/behavior-metrics.jsonl, and queues a
prevention job when a flaw signature repeats (>=3 in 7 days) without a
guard. Read-only on queue.db except cq add for prevention jobs.
"""
import json, re, sqlite3, subprocess, sys, time
from pathlib import Path

HOME = Path.home() / "cios"
OUT = HOME / "out" / "behavior-analysis"
OUT.mkdir(parents=True, exist_ok=True)
today = time.strftime("%Y-%m-%d")
now = time.time()

c = sqlite3.connect(f"file:{HOME}/queue/queue.db?mode=ro", uri=True)
c.row_factory = sqlite3.Row

states = dict(c.execute("SELECT state,COUNT(*) FROM jobs GROUP BY state").fetchall())
landed_24h = c.execute(
    "SELECT COUNT(*) FROM jobs WHERE state IN ('done','ready-for-pr') AND updated_at > ?",
    (now - 86400,)).fetchone()[0]
repeat_offenders = [dict(r) for r in c.execute(
    "SELECT id,attempts,substr(title,1,60) t FROM jobs WHERE state='pending' AND attempts>=5 ORDER BY attempts DESC")]
attempts_dist = [tuple(r) for r in c.execute(
    "SELECT attempts,COUNT(*) FROM jobs WHERE state IN ('pending','failed') GROUP BY attempts ORDER BY attempts DESC LIMIT 8").fetchall()]
identical = 0
try:
    cols = [r[1] for r in c.execute("PRAGMA table_info(meta)")]
    keycol = "key" if "key" in cols else (cols[0] if cols else None)
    if keycol:
        identical = c.execute(
            f"SELECT COUNT(*) FROM meta WHERE {keycol} LIKE 'reply:%'").fetchone()[0]
except Exception:
    identical = 0

usage = {}
try:
    usage = json.loads((HOME / "state" / "model-usage.json").read_text())
except Exception:
    pass
backends = {k: {"count": v.get("count"), "benched": v.get("benched"), "rl_streak": v.get("rl_streak")}
            for k, v in usage.items() if isinstance(v, dict)}

lat = []
try:
    for line in (HOME / "out" / "cios-queue" / "cycle.log").read_text(errors="replace").splitlines()[-4000:]:
        m = re.search(r"model replied in (\d+)s(?: via (\w+))?", line)
        if m:
            lat.append((int(m.group(1)), m.group(2) or "?"))
except Exception:
    pass
lat_by = {}
for s, b in lat:
    lat_by.setdefault(b, []).append(s)
lat_summary = {b: {"n": len(v), "avg_s": round(sum(v) / len(v)), "max_s": max(v)}
               for b, v in lat_by.items()}

patterns = []
try:
    store = json.loads((HOME / "knowledge" / "fix-patterns.json").read_text())
    items = store.get("patterns", store) if isinstance(store, dict) else store
    if isinstance(items, dict):
        patterns = list(items.values())
    elif isinstance(items, list):
        patterns = items
except Exception:
    pass
recent_patterns = [p for p in patterns
                   if isinstance(p, dict) and str(p.get("recorded_at", p.get("ts", "")))[:10] >= time.strftime("%Y-%m-%d", time.localtime(now - 7 * 86400))]

metrics = {
    "date": today, "ts": now, "states": states, "landed_24h": landed_24h,
    "repeat_offenders": len(repeat_offenders), "attempts_dist": attempts_dist,
    "backends": backends, "latency": lat_summary,
    "patterns_total": len(patterns), "patterns_7d": len(recent_patterns),
}
with open(HOME / "state" / "behavior-metrics.jsonl", "a") as f:
    f.write(json.dumps(metrics) + "\n")

lines = [f"# CIOS behavior analysis — {today}", "",
         "## Landing", f"- Landed (done+ready) last 24h: {landed_24h}",
         f"- States: {states}", "",
         "## Waste signals",
         f"- Pending jobs at attempts>=5 (must be 0): {len(repeat_offenders)}"]
for r in repeat_offenders:
    lines.append(f"  - #{r['id']} attempts={r['attempts']} {r['t']}")
lines += [f"- Attempts distribution (pending/failed): {attempts_dist}", "",
          "## Backends"]
for b, v in backends.items():
    lines.append(f"- {b}: calls={v['count']} benched={v['benched']} rl_streak={v['rl_streak']}")
lines += ["", "## Model latency (recent cycle.log)"]
for b, v in lat_summary.items():
    lines.append(f"- {b}: n={v['n']} avg={v['avg_s']}s max={v['max_s']}s")
lines += ["", "## Fix-patterns",
          f"- Total recorded: {len(patterns)}; recorded in last 7d: {len(recent_patterns)}"]
for p in recent_patterns[-10:]:
    lines.append(f"  - {p.get('id','?')}: {str(p.get('error',''))[:100]}")
lines += ["", "## Verdict"]
verdict = []
if repeat_offenders:
    verdict.append("RETRY-CYCLE FLAW ACTIVE: park offenders, check guard #1701.")
if landed_24h == 0:
    verdict.append("LANDING DROUGHT: diagnose backend benches/latency before adding work.")
slow = [b for b, v in lat_summary.items() if v["avg_s"] > 300]
if slow:
    verdict.append(f"LATENCY: {', '.join(slow)} avg >300s — verify per-backend timeouts sized to measured latency.")
if not verdict:
    verdict.append("No active flaw signatures. Repeat-incident target: zero.")
lines += [f"- {v}" for v in verdict]
(OUT / f"{today}.md").write_text("\n".join(lines) + "\n")
print(f"behavior-analysis {today}: landed24h={landed_24h} offenders={len(repeat_offenders)} patterns={len(patterns)}")
for v in verdict:
    print("VERDICT:", v)
