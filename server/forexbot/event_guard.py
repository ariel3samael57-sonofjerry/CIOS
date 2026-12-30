#!/usr/bin/env python3
"""January 2027 event entry-pause guard (paper forex, entry restrictions only).

Accepted Ideas 2026-12-30: central-bank windows (BoJ Jan 22 JST, BoC Jan 27
09:45 ET, Fed Jan 27 14:00 ET; ECB/BoE Feb 4 -> no Jan EUR/GBP-specific
window) + US data windows (jobs Jan 8, CPI Jan 13, both 08:30 ET).
Pair scope follows state/dec8-18-event-rules.json (single-currency bank ->
its USD pair; Fed/US data -> all 7 majors). No prior pause width existed
(Dec ran normal settings); fixed-time releases use +/-30 min. BoJ has no
fixed announcement time (statement ~midday JST Jan 22 = ~22:00 ET Jan 21,
press conference 15:30 JST = 01:30 ET Jan 22), so its window is
21:30 ET Jan 21 -> 02:30 ET Jan 22, USD_JPY only.
New entries only: exits/stops/management unaffected. PaperGuard, margin,
correlation and all hard guards untouched; no tuning, no gate change.
"""
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
MAJORS = ["EUR_USD", "USD_JPY", "GBP_USD", "USD_CHF",
          "AUD_USD", "USD_CAD", "NZD_USD"]

def _w(name, slug, center_et, pairs, before_min=30, after_min=30):
    c = datetime.fromisoformat(center_et).replace(tzinfo=ET)
    return {"name": name, "slug": slug, "center_et": c.isoformat(),
            "start_et": (c - timedelta(minutes=before_min)).isoformat(),
            "end_et": (c + timedelta(minutes=after_min)).isoformat(),
            "pairs": list(pairs)}

WINDOWS = [
    _w("US jobs report (Employment Situation)", "us_jobs_2027-01-08",
       "2027-01-08T08:30:00", MAJORS),
    _w("US CPI", "us_cpi_2027-01-13", "2027-01-13T08:30:00", MAJORS),
    # BoJ: center is nominal midday-JST statement time in ET; wide window
    # covers statement + 01:30 ET press conference + 1h.
    _w("Bank of Japan decision (Jan 22 JST, no fixed time)",
       "boj_2027-01-22", "2027-01-21T22:00:00", ["USD_JPY"],
       before_min=30, after_min=270),
    _w("Bank of Canada decision", "boc_2027-01-27",
       "2027-01-27T09:45:00", ["USD_CAD"]),
    _w("Federal Reserve FOMC decision", "fed_2027-01-27",
       "2027-01-27T14:00:00", MAJORS),
    # ECB and Bank of England decide Feb 4, 2027: deliberately NO January
    # EUR/GBP-specific window. EUR_USD/GBP_USD are paused only inside the
    # Fed/US-data windows above, as USD pairs.
]

def entry_paused(pair, when=None):
    """Return (True, window) if new entries for pair are paused at `when`
    (aware datetime; default now UTC), else (False, None)."""
    if when is None:
        when = datetime.now(timezone.utc)
    if when.tzinfo is None:
        when = when.replace(tzinfo=timezone.utc)
    for w in WINDOWS:
        if pair not in w["pairs"]:
            continue
        start = datetime.fromisoformat(w["start_et"])
        end = datetime.fromisoformat(w["end_et"])
        if start <= when < end:
            return True, w
    return False, None

if __name__ == "__main__":
    import json, sys
    if len(sys.argv) > 1:  # simulated clock: ISO time, optional pair
        when = datetime.fromisoformat(sys.argv[1])
        pair = sys.argv[2] if len(sys.argv) > 2 else "EUR_USD"
        paused, w = entry_paused(pair, when)
        print(json.dumps({"pair": pair, "at": sys.argv[1],
                          "paused": paused,
                          "window": w["slug"] if w else None}))
    else:
        print(json.dumps(WINDOWS, indent=1))
