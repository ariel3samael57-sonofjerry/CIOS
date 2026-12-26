#!/usr/bin/env python3
"""Synthetic tests for C2 backend rules (2026-12-26): bench, breaker,
pacing, quota ranking, speka rollover, attribution. Temp state only."""
import importlib.machinery, importlib.util, json, os, sys, tempfile, time
from pathlib import Path

TMP = Path(tempfile.mkdtemp(prefix="c2test-"))
os.environ["CIOS_MODEL_USAGE"] = str(TMP / "model-usage.json")
os.environ["HOME"] = "/root"

def load(name, path):
    loader = importlib.machinery.SourceFileLoader(name, path)
    spec = importlib.util.spec_from_loader(name, loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod

cm = load("cios_model_c2", "/root/cios/bin/cios-model")
cm.USAGE_PATH = TMP / "model-usage.json"
cm.LOCAL_BREAKER_PATH = TMP / "local-breaker.json"
cm.CFG_PATH = Path("/root/cios/queue/config.ini")
fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name, extra)
    if not cond:
        fails.append(name)

now = time.time()
# 429 first offense: min(Retry-After, 1h)
r = cm.record_attempt("openrouter", retry_after=120, backoff=True, reason="HTTP 429", is_429=True)
check("429#1 RA honored", 100 < r["backoff_until"] - now <= 121 and not r["benched"], str(r["backoff_until"] - now))
r = cm.record_attempt("openrouter", retry_after=99999, backoff=True, reason="HTTP 429", is_429=True)
check("429#2 capped 1h", r["backoff_until"] - time.time() <= 3601 and not r["benched"])
# 503 counts toward streak -> streak 3 benches 1h (not fixed 6h)
r = cm.record_attempt("openrouter", retry_after=60, backoff=True, reason="HTTP 503", is_429=True)
check("503 streak3 bench 1h", r["benched"] and 3500 < r["backoff_until"] - time.time() <= 3601,
      str(r["backoff_until"] - time.time()))
r = cm.record_attempt("openrouter", retry_after=60, backoff=True, reason="HTTP 429", is_429=True)
check("streak4 bench 2h escalate", r["benched"] and 7100 < r["backoff_until"] - time.time() <= 7201)
# success clears + counters
r = cm.record_attempt("openrouter", backoff=False)
check("success clears bench+succ counter", not r["benched"] and r["succ"] == 1 and r["fail"] == 4)
# 402 xai bench to Dec 28 UTC reset, not midnight
r = cm.record_attempt("xai", backoff=True, reason="HTTP 402", count_call=False, bench=True)
import datetime
exp = datetime.datetime(2026, 12, 28, tzinfo=datetime.timezone.utc).timestamp()
check("xai 402 bench to Dec28 reset", r["backoff_until"] == exp,
      datetime.datetime.fromtimestamp(r["backoff_until"], datetime.timezone.utc).isoformat())
# bench survives day roll; expiry sets ramp
rec, ch = cm._normalize_usage_rec("xai", {"day": "2026-12-27", "count": 5, "benched": True,
    "backoff_until": exp, "succ": 10, "fail": 4}, now=exp - 3600)
check("bench survives day roll + counter decay", rec["benched"] and rec["succ"] == 5 and rec["count"] == 0)
rec, ch = cm._normalize_usage_rec("xai", {"day": cm._day_key("xai"), "benched": True,
    "backoff_until": now - 10}, now=now)
check("unbench sets 1h ramp", not rec["benched"] and rec["ramp_until"] == now + 3600)
# Speka rollover clears exhausted
data = {"speka_budget": {"month": cm._month_key(), "usd": 0.0, "day": "2026-12-25",
                          "day_usd": 0.0, "exhausted": True}}
changed = cm._sweep_budget_speka(data)
check("speka day-roll clears exhausted", changed and data["speka_budget"]["exhausted"] is False)
# Cloudflare pacing: burned budget early -> paced left small; late day full
m = dict(cm.cfg())
(TMP / "model-usage.json").write_text(json.dumps(
    {"cloudflare_budget": {"day": cm._day_key("cloudflare"), "neurons": 1000.0, "exhausted": False}}))
early = datetime.datetime(2026, 12, 26, 1, 45, tzinfo=datetime.timezone.utc).timestamp()
late = datetime.datetime(2026, 12, 26, 23, 0, tzinfo=datetime.timezone.utc).timestamp()
check("cf pacing early allowance", cm.cf_paced_left_neurons(m, now=early) < 600,
      str(cm.cf_paced_left_neurons(m, now=early)))
check("cf pacing late full left", cm.cf_paced_left_neurons(m, now=late) == 7000.0)
# Local breaker: 5 consec fails trip; probe claim single; probe fail reopens 2h; probe ok closes
for i in range(5):
    st = cm.local_breaker_record(False, 200, now=now + i)
check("breaker trips at 5 consec", st["open_until"] > now + 3500)
ok, why, probe = cm.local_breaker_allow(now=now + 100)
check("breaker blocks while open", not ok)
ok, why, probe = cm.local_breaker_allow(now=st["open_until"] + 1)
check("half-open probe allowed", ok and probe)
ok2, why2, _ = cm.local_breaker_allow(now=st["open_until"] + 2)
check("second probe blocked", not ok2)
st = cm.local_breaker_record(False, 300, now=st["open_until"] + 10)
check("probe fail reopens escalated 2h", st["open_until"] - (now) > 3600 + 7000 - 100, str(st["open_count"]))
ok, why, probe = cm.local_breaker_allow(now=st["open_until"] + 1)
st = cm.local_breaker_record(True, 60, now=st["open_until"] + 5)
check("probe success closes", st["open_until"] == 0 and st["consecutive_fails"] == 0)
# rate trip: 10 outcomes 0% success but consec reset by interleaving? consec alone trips;
# use window rate path with succ early then fails below consec threshold via manual state
(TMP / "local-breaker.json").write_text(json.dumps(
    {"window": [{"ts": now, "ok": False, "secs": 1}] * 9, "consecutive_fails": 0, "open_until": 0}))
st = cm.local_breaker_record(False, 100, now=now)
check("breaker trips <10% over 10", st["open_until"] > now)
# quota ranking fraction x success: gemini 3/20 left vs groq 1887/2000
(TMP / "model-usage.json").write_text(json.dumps({
    "gemini": {"day": cm._day_key("gemini"), "count": 17, "succ": 9, "fail": 1},
    "groq": {"day": cm._day_key("groq"), "count": 113, "succ": 40, "fail": 10},
    "openrouter": {"day": cm._day_key("openrouter"), "count": 5,
                   "backoff_until": now + 3600, "benched": True}}))
ranked = cm.quota_ranked_remotes(m)
check("ranking groq before scarce gemini, benched excluded",
      ranked and ranked[0] == "groq" and "openrouter" not in ranked, str(ranked))
# attribution per-job file + ledger
per = TMP / "model-last-job-999.json"
os.environ["CIOS_MODEL_LAST_FILE"] = str(per)
cm.record_last("groq")
check("per-job attribution file", json.loads(per.read_text())["backend"] == "groq")
check("calls ledger appended", (TMP / "model-calls.jsonl").is_file())
# coord: constants + weighted order + remaining excludes benched
sys.path.insert(0, "/root/cios/queue")
coord = load("mesh_coord_c2", "/root/cios/bin/cios-mesh-coord")
check("coord remote ceiling 10 local 2", coord.LOAD_MAX_REMOTE == 10.0 and coord.LOAD_MAX_LOCAL == 2.0)
order = coord.weighted_order({"gemini": 3, "groq": 1887, "openrouter": 295})
# openrouter 295/300 frac .98 > groq 1887/2000 .94 > gemini 3/20 .15;
# benched exclusion happens in remaining() before weighted_order.
check("coord order fraction-first", order[-1] == "gemini", str(order))  # scarce last; groq/openrouter order varies with live counters
print("FAILURES:", fails or "none")
sys.exit(1 if fails else 0)
