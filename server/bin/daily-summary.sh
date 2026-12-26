#!/bin/bash
# Nightly CIOS summary, 11:00 PM Eastern. Short markdown + additive Drive copy.
set -u
. /root/cios/bin/cios-admin-ubuntu.env
LOCK="$LOCKDIR/daily-summary.lock"
exec 9>"$LOCK"
flock -n 9 || { echo "$(date '+%Y-%m-%d %H:%M:%S %Z') skip: already running" >>"$ADMIN_LOG"; exit 0; }
disk_guard 85 daily-summary || exit 0

export CIOS BOT STATE OUT DRIVE_DAILY RCLONE ADMIN_LOG

# Queue is local on Ubuntu (live queue.db; EC2's copy is frozen since the
# Nov 25 06:04 cutover). No SSH fetch needed.
QUEUE_DB="$CIOS/queue/queue.db"
QUEUE_SRC="live Ubuntu queue (local)"
export QUEUE_DB QUEUE_SRC
python3 - << 'PY'
from __future__ import annotations
import json, os, re, sqlite3, time, glob, subprocess, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

CIOS = Path(os.environ["CIOS"])
BOT = Path(os.environ["BOT"])
STATE = Path(os.environ["STATE"])
OUT = Path(os.environ["OUT"])
day = datetime.now().strftime("%Y-%m-%d")
# Eastern day bounds in epoch
# Use local timezone (wrapper set TZ=America/New_York)
start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
end = start + timedelta(days=1)
t0, t1 = start.timestamp(), end.timestamp()
lines = []
def add(s=""):
    lines.append(s)

add("# CIOS daily summary — %s" % day)
add()
add("Written %s. Server is cios-worker-1 (Ubuntu)." % datetime.now().strftime("%Y-%m-%d %H:%M %Z"))
add()

# --- changes (last 24 h; same sources as the hourly digest) ---
try:
    sys.path.insert(0, str(CIOS / "bin"))
    import cios_changes as _cc
    _changes = _cc.recent_changes()
except Exception:
    _changes = []
if _changes:
    add("## Changes")
    for _t in _changes:
        add("- " + _t)
    add()

# --- paper ---
add("## Paper bot")
ps = BOT / "data" / "paper_state.json"
book = {}
if ps.exists():
    book = json.loads(ps.read_text())
cash = float(book.get("cash") or 0)
eq = cash + sum(float(p.get("qty") or 0) * float(p.get("mark") or p.get("entry") or 0)
                for p in (book.get("positions") or {}).values())
start_cash = float(book.get("start_cash") or 1000)
realized = float(book.get("realized") or 0)
fees = float(book.get("fees") or 0)
exits = []
journal = BOT / "data" / "journal.jsonl"
if journal.exists():
    with journal.open() as f:
        for line in f:
            try:
                ev = json.loads(line)
            except Exception:
                continue
            ts = float(ev.get("ts") or 0)
            if t0 <= ts < t1 and ev.get("event") == "PAPER_EXIT":
                exits.append(ev)
day_pnl = sum(float(e.get("pnl") or 0) for e in exits)
day_wins = sum(1 for e in exits if float(e.get("pnl") or 0) > 0)
add("- Book: cash $%.2f, equity $%.2f, realized $%+.2f, fees $%.2f, cumulative trades %s, wins %s, open %d." %
    (cash, eq, realized, fees, book.get("trades", 0), book.get("wins", 0), len(book.get("positions") or {})))
add("- Today: %d paper exits, %d wins, day realized P&L $%+.2f (vs start $%.0f, total equity change $%+.2f)." %
    (len(exits), day_wins, day_pnl, start_cash, eq - start_cash))
if exits:
    bits = []
    for e in exits[:8]:
        bits.append("%s %+0.2f" % (e.get("pair"), float(e.get("pnl") or 0)))
    add("- Exits: " + ", ".join(bits) + (" …" if len(exits) > 8 else ""))
add()

# --- evolve ---
add("## Evolve")
runs = []
for p in sorted(glob.glob(str(BOT / "data" / "evolve" / "runs" / "run-*.json"))):
    try:
        d = json.loads(Path(p).read_text())
    except Exception:
        continue
    started = float(d.get("started") or Path(p).stat().st_mtime)
    if t0 <= started < t1 or t0 <= Path(p).stat().st_mtime < t1:
        runs.append((started, Path(p).name, d))
if not runs:
    add("- No evolve runs recorded for this Eastern day.")
else:
    for started, name, d in runs:
        guard = d.get("guard") or {}
        promo = d.get("promoted")
        inc = d.get("incumbent_id") or "builtin"
        ev = d.get("evaluated")
        el = d.get("elapsed_s")
        add("- %s: evaluated %s in %ss, incumbent %s, promoted %s." %
            (name, ev, el, inc, promo if promo else "no"))
add()

# --- queue ---
add("## Queue")
db = Path(os.environ.get("QUEUE_DB") or str(CIOS / "queue" / "queue.db"))
if db.exists():
    c = sqlite3.connect(str(db), timeout=30)
    counts = dict(c.execute("SELECT state, COUNT(*) FROM jobs GROUP BY state"))
    done = counts.get("done", 0) + counts.get("merged", 0)
    blocked = sum(n for s, n in counts.items() if "block" in (s or ""))
    pending = counts.get("pending", 0)
    add("- All jobs: " + ", ".join("%s %d" % (s, n) for s, n in sorted(counts.items())) + ".")
    add("- Totals: done %d, blocked %d, pending %d." % (done, blocked, pending))
    add("- Source: %s." % os.environ.get("QUEUE_SRC", "EC2 queue.db"))
    today_done = list(c.execute(
        "SELECT id, title, state, pr_number, pr_url FROM jobs WHERE updated_at>=? AND updated_at<? AND state IN ('done','merged')",
        (t0, t1)))
    today_pr = list(c.execute(
        "SELECT id, title, pr_number, pr_url FROM jobs WHERE pr_number IS NOT NULL AND updated_at>=? AND updated_at<?",
        (t0, t1)))
    if today_done:
        add("- Finished today: " + "; ".join("#%s %s" % (r[0], r[1]) for r in today_done[:8]))
    if today_pr:
        add("- Queue PRs today: " + "; ".join("PR %s (#%s %s)" % (r[2], r[0], r[1]) for r in today_pr[:8]))
    else:
        add("- Queue PRs today: none.")
else:
    add("- queue.db not found.")
add()

# --- queue planner (written by ~/cios/bin/queue-planner) ---

# needs-review (auto-debug exhausted)
try:
    nrev = list(c.execute("SELECT id, title FROM jobs WHERE state='needs-review' ORDER BY updated_at DESC LIMIT 8"))
except Exception:
    nrev = []
if nrev:
    add("- Needs-review (auto-debug exhausted): " + "; ".join("#%s %s" % (r[0], r[1][:60]) for r in nrev))

pl = OUT / "cios-queue" / "planner-last.md"
if pl.exists() and (time.time() - pl.stat().st_mtime) < 36 * 3600:
    body = pl.read_text(errors="replace").strip()
    if body:
        add(body if body.startswith("- ") else "- " + body)


# repos Ariel must create (token cannot POST /user/repos)
try:
    import sys as _sys
    from pathlib import Path as _P
    _sys.path.insert(0, str(_P.home() / "cios" / "queue"))
    import repos_needed as _rn
    pend = _rn.pending()
except Exception:
    pend = []
if pend:
    add("- Repos needed (Ariel must create; API 403): " + "; ".join("%s — %s" % (r["name"], r["purpose"][:80]) for r in pend[:8]))

sch = OUT / "cios-queue" / "scheduler-last.md"
if sch.exists() and (time.time() - sch.stat().st_mtime) < 36 * 3600:
    body = sch.read_text(errors="replace").strip()
    if body:
        add(body if body.startswith("- ") else "- " + body)
add()

# --- lang-sync / PRs ---
add("## Lang-sync and PRs")
prs = []
for p in [CIOS / "out" / "lang_sync_last_run.md", CIOS / "out" / "lang-sync" / "cron.log"]:
    if not p.exists():
        continue
    if p.stat().st_mtime < t0 or p.stat().st_mtime >= t1 + 3600:
        # still scan last_run if it might mention today's PRs
        if p.name != "lang_sync_last_run.md":
            continue
    text = p.read_text(errors="replace")
    for m in re.finditer(r"https://github.com/[^/\s]+/[^/\s]+/pull/\d+", text):
        if m.group(0) not in prs:
            prs.append(m.group(0))
add("- Last lang-sync report: %s." % (
    datetime.fromtimestamp((CIOS / "out" / "lang_sync_last_run.md").stat().st_mtime).strftime("%Y-%m-%d %H:%M %Z")
    if (CIOS / "out" / "lang_sync_last_run.md").exists() else "none"))
if prs:
    add("- PRs mentioned: " + ", ".join(prs) + ".")
else:
    add("- No lang-sync PR URLs found in today's logs.")
add()

# --- health ---
add("## Health")
inc_path = STATE / "health-incidents.jsonl"
today_inc = []
if inc_path.exists():
    for line in inc_path.read_text().splitlines():
        try:
            rec = json.loads(line)
        except Exception:
            continue
        if t0 <= float(rec.get("ts") or 0) < t1:
            today_inc.append(rec)
if today_inc:
    for rec in today_inc[:15]:
        add("- %s: %s — %s" % (rec.get("when"), rec.get("kind"), rec.get("detail")))
    if len(today_inc) > 15:
        add("- … %d more" % (len(today_inc) - 15))
else:
    add("- No health incidents recorded today.")
health = {}
if (STATE / "health.json").exists():
    try:
        health = json.loads((STATE / "health.json").read_text())
    except Exception:
        pass
mem, disk, load, bot = health.get("memory") or {}, health.get("disk") or {}, health.get("load") or {}, health.get("bot") or {}
add("- Now: bot %s pid %s, disk %s%% (%.1fG free)%s, RAM avail %s MB, swap %s/%s MB, load %s, reboot_needed %s." %
    (bot.get("mode"), bot.get("pid"), disk.get("used_pct"), disk.get("avail_gb") or 0,
     " FLAGGED" if disk.get("flagged") else "",
     mem.get("ram_available_mb"), mem.get("swap_used_mb"), mem.get("swap_total_mb"),
     (load.get("avg1")), health.get("reboot_needed")))
if mem.get("pressure") or disk.get("flagged"):
    add("- Pressure flags: disk=%s memory=%s." % (disk.get("flagged"), mem.get("pressure")))
add()

# --- languages + smart contracts ---
add("## Languages")
def qcount(where, args=()):
    if not db.exists():
        return 0
    return c.execute("SELECT COUNT(*) FROM jobs WHERE " + where, args).fetchone()[0] if True else 0

# reuse connection if present
if db.exists():
    try:
        c
    except NameError:
        c = sqlite3.connect(str(db), timeout=30)
else:
    c = None

def lang_line(name, like):
    if c is None:
        add("### " + name); add("- Queue: (no queue.db)."); add("- Web3: n/a."); return
    total = qcount("title LIKE ?", (like,))
    done = qcount("title LIKE ? AND state IN ('done','merged')", (like,))
    left = total - done
    tiny = qcount("title LIKE ? AND spec LIKE '%tiny-ok%' AND state='pending'", (like,))
    add("### " + name)
    add("- Web3 / smart contracts: %d done, %d left (%d total); %d tiny-ok jobs currently pending." % (done, left, total, tiny))

lang_line("AI language", "%] AI lang:%")
lang_line("Skynet", "%] Skynet:%")
lang_line("Reptilian", "%] Reptilian:%")
add("- Other languages (one-liners): SEAL 3.5.0 hosted userland; Recon 0.6 lab playbooks (no live scans); empty Drive folders unchanged; Reptilian 1.6.2 is in the live tree and in the repo on ec2/local-main-dec1 (local only; GitHub push Dec 1). Main branch still shows 1.0.0 until Dec 1.")
add()

add("## Smart contracts")
if c is None:
    add("- Queue not available.")
else:
    sc_total = qcount("milestone='SC' OR kind='smart-contract'")
    sc_done = qcount("(milestone='SC' OR kind='smart-contract') AND state IN ('done','merged')")
    sc_left = sc_total - sc_done
    sc_tiny_left = qcount("(milestone='SC' OR kind='smart-contract') AND state='pending' AND min_model='tiny'")
    sc_mid = qcount("(milestone='SC' OR kind='smart-contract') AND min_model='mid' AND state NOT IN ('done','merged')")
    sc_big = qcount("(milestone='SC' OR kind='smart-contract') AND min_model='large' AND state NOT IN ('done','merged')")
    sc_ask = qcount("(milestone='SC' OR kind='smart-contract') AND state='ask-Ariel'")
    # completion rate over the last 14 days; fall back to cycle math
    fortnight = t0 - 14*86400 if 't0' in dir() else time.time() - 14*86400
    recent = qcount("(milestone='SC' OR kind='smart-contract') AND state IN ('done','merged') AND updated_at>=?", (fortnight,))
    if recent > 0:
        rate = recent / 2.0  # jobs per week
        weeks = (sc_tiny_left / rate) if rate else None
        rate_note = "recent rate %.1f done/week (last 14 days)" % rate
    else:
        # theoretical: 1 job per 2-hour cycle = 84/week if every tiny job succeeded
        rate = 84.0
        weeks = sc_tiny_left / rate if rate else None
        rate_note = "no SC jobs completed yet; theoretical max is 1 job / 2-hour cycle (84/week) if every tiny job succeeded"
    add("- Progress: **%d done**, **%d left** (%d total). Tiny-ok still pending: %d. Mid waiting: %d. Bigger-model waiting: %d. Ask-Ariel: %d." %
        (sc_done, sc_left, sc_total, sc_tiny_left, sc_mid, sc_big, sc_ask))
    if weeks is not None:
        add("- Estimated weeks remaining for the *tiny-ok* backlog at the current rate: **%.1f weeks** (%s). Mid/large jobs stay blocked until a bigger model is configured; they are not in that estimate." % (weeks, rate_note))
    add("- Hard rules: no real wallets, no mainnet, no automated finance. Faucet funding is ask-Ariel.")
add()

# Research this week
add("## Research this week")
import glob as _glob
weeks = sorted(_glob.glob(str(OUT / "research" / "*.md")))
if weeks:
    latest = Path(weeks[-1])
    add("- Latest: `%s`." % latest.name)
    body = latest.read_text(errors="replace").splitlines()
    # first few idea lines
    ideas = [ln for ln in body if ln.startswith("- ") or ln.startswith("### ")][:8]
    for ln in ideas:
        add(ln if ln.startswith("-") else "- " + ln.lstrip("#").strip())
    web4 = [ln for ln in body if "web4" in ln.lower() or "Web4" in ln]
    if web4:
        add("- Web4 tracking: " + web4[0].lstrip("- ").strip())
    else:
        add("- Web4 is still undefined; the Sunday research job tracks it.")
else:
    add("- No weekly language-research file yet (`~/cios/out/research/`). Web4 stays undefined and is tracked once that job has run.")
add()


add("End of summary.")

outp = OUT / "daily" / ("%s.md" % day)
outp.parent.mkdir(parents=True, exist_ok=True)
outp.write_text("\n".join(lines) + "\n")
print(str(outp))
print(outp.read_text())
PY

SUMMARY="$(TZ=America/New_York date +%Y-%m-%d)"
FILE="$OUT/daily/${SUMMARY}.md"
if [ -f "$FILE" ]; then
  log "daily-summary wrote $FILE ($(wc -c < "$FILE") bytes)"
  # Also drop a dated copy on the board so Muse/Grok/Ariel can read it there.
  BOARD="$CIOS/collab/daily-summary-${SUMMARY}.md"
  if mkdir -p "$(dirname "$BOARD")" && cp -f "$FILE" "$BOARD"; then
    log "board copy $FILE -> $BOARD"
  else
    log "board copy failed for $BOARD (channel/Drive copies still attempted)"
  fi
  if [ -x "$RCLONE" ]; then
    if disk_guard 85 rclone-daily; then
      # Additive copy: never sync, never overwrite existing Drive files, never delete.
      if "$RCLONE" copy "$FILE" "$DRIVE_DAILY/" --ignore-existing --retries 3 2>>"$ADMIN_LOG"; then
        log "rclone copy $FILE -> $DRIVE_DAILY/ (ignore-existing)"
      else
        log "rclone copy failed for $FILE (local file kept)"
      fi
    fi
  else
    log "rclone missing; skipped Drive copy"
  fi
  if [ -x "$CIOS/bin/tg-notify" ]; then
    "$CIOS/bin/tg-notify" --kind daily < "$FILE" >/dev/null 2>&1 || true
  fi
else
  log "daily-summary failed to write $FILE"
  exit 1
fi
