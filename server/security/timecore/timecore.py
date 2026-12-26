#!/usr/bin/env python3
"""TIME CORE — temporal defense collector (CIOS Time Core branch, est. 2026-12-11).

Time is defended terrain: clock integrity underwrites logs, certificates,
TOTP, ban expiries, and evidence chains. This collector verifies the local
clock against independent sources (SNTP x4, HTTPS trace/Date, mesh peer
clocks), detects drift and steps, runs timestamp forensics over CIOS
telemetry (future-dated / out-of-order records = tamper signal), and builds
temporal intel (attack timing patterns). Verdicts are computed by the Seal
program time_verdict.seal (siege-intel style); response steps come from the
Recon playbook clock_step_response.recon. State: /root/cios/state/timecore.json

Defensive only. No clock changes are ever made by this program: it observes,
verdicts, and alerts. Resync is a guarded human/playbook action.
"""
from __future__ import annotations

import json
import os
import re
import socket
import statistics
import struct
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE = Path("/root/cios/security/timecore")
STATE = Path("/root/cios/state/timecore.json")
HISTORY = Path("/root/cios/state/timecore-history.jsonl")
FACTS = BASE / "time_facts.txt"
RECON_DATA = BASE / "time_data.recon"
PLAYBOOK_OUT = Path("/root/cios/state/timecore-playbook.txt")
ALERTS_FILE = Path(os.environ.get("TIMECORE_ALERTS_FILE", "/root/cios/state/detect-alerts.jsonl"))
AUTH_LOG = Path(os.environ.get("TIMECORE_AUTH_LOG", "/var/log/auth.log"))
BANHITS = Path("/root/cios/security/ban-hits.jsonl")
SEALC = "/root/cios/repo/contrib/seal/sealc.py"
RECON = "/root/cios/languages/Recon/recon-0.6/recon.py"
TG = "/root/cios/bin/tg-notify"

NTP_SOURCES = ["time.cloudflare.com", "time.google.com", "pool.ntp.org", "ntp.ubuntu.com"]
STEP_THRESHOLD_S = 0.250
FUTURE_TOLERANCE_S = 120
SENTINEL = 999999999


def sntp_offset(host: str, samples: int = 3):
    """Return (median_offset_s, median_rtt_s, stratum) or None."""
    offs, rtts, stratum = [], [], None
    for _ in range(samples):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.settimeout(3)
            t0 = time.time()
            s.sendto(b"\x1b" + 47 * b"\0", (host, 123))
            d, _ = s.recvfrom(48)
            t1 = time.time()
            s.close()
            if len(d) < 48:
                continue
            stratum = d[1]
            sec, frac = struct.unpack("!II", d[40:48])
            srv = sec - 2208988800 + frac / 2**32
            offs.append(srv - (t0 + t1) / 2)
            rtts.append(t1 - t0)
        except Exception:
            continue
    if not offs:
        return None
    return statistics.median(offs), statistics.median(rtts), stratum


def https_trace_offset():
    """Cloudflare trace ts= (sub-second epoch) vs local clock."""
    try:
        t0 = time.time()
        req = urllib.request.Request("https://www.cloudflare.com/cdn-cgi/trace",
                                     headers={"User-Agent": "cios-timecore/1.0"})
        body = urllib.request.urlopen(req, timeout=8).read().decode()
        t1 = time.time()
        m = re.search(r"ts=([0-9.]+)", body)
        if not m:
            return None
        return float(m.group(1)) - (t0 + t1) / 2
    except Exception:
        return None


def https_date_offset():
    """Google Date header (1s resolution) — coarse step sanity."""
    try:
        t0 = time.time()
        req = urllib.request.Request("https://www.google.com", method="HEAD",
                                     headers={"User-Agent": "cios-timecore/1.0"})
        resp = urllib.request.urlopen(req, timeout=8)
        t1 = time.time()
        d = resp.headers.get("Date")
        if not d:
            return None
        srv = datetime.strptime(d, "%a, %d %b %Y %H:%M:%S GMT").replace(
            tzinfo=timezone.utc).timestamp() + 0.5
        return srv - (t0 + t1) / 2
    except Exception:
        return None


def sh(cmd, timeout=15):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.stdout.strip(), r.returncode
    except Exception:
        return "", 1


REMOTE_CLOCK_LOOP = ("python3 -u -c \"import sys,time; "
                     "[print(time.time(), flush=True) for _ in sys.stdin]\"")


def _ssh_peer_measure(ssh_cmd, timeout=30):
    """Measure peer clock offset by NTP-style ping-pong on one SSH channel.

    Each probe: local sends a line at t0; the peer replies with its wall
    time R on receipt; local receives at t3. offset = R - (t0+t3)/2.
    The exchange happens after channel setup, so SSH handshake latency
    cannot bias the estimate (a cold-SSH midpoint read +980ms/+1532ms
    false skew vs chrony ground truth <1ms, 2026-12-11; a one-way
    generation-embedded variant still carried a ~60ms channel floor).
    Best (min-RTT) of 7 probes wins. Returns (offset_s, rtt_s)."""
    try:
        p = subprocess.Popen(ssh_cmd, stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                             text=True, bufsize=1)
        best = None
        deadline = time.time() + timeout
        for _ in range(7):
            if time.time() > deadline:
                break
            t0 = time.time()
            p.stdin.write("x\n")
            p.stdin.flush()
            line = p.stdout.readline()
            t3 = time.time()
            if not line:
                break
            try:
                r_ts = float(line.strip())
            except Exception:
                continue
            cand = (r_ts - (t0 + t3) / 2, t3 - t0)
            if best is None or cand[1] < best[1]:
                best = cand
        p.kill()
        return best if best else (None, None)
    except Exception:
        return None, None


def peer_offset_ec2():
    return _ssh_peer_measure(
        ["ssh", "-i", "/root/.ssh/cios-board-mirror", "-o", "BatchMode=yes",
         "-o", "ConnectTimeout=8", "-o", "StrictHostKeyChecking=accept-new",
         "ec2-user@10.8.0.2", REMOTE_CLOCK_LOOP])


def peer_offset_kamatera():
    inner = ("ssh -i ~/.ssh/id_ubuntu_watchdog -o BatchMode=yes -o ConnectTimeout=6 "
             "-o StrictHostKeyChecking=accept-new -o IdentitiesOnly=yes "
             "root@10.8.0.4 '" + REMOTE_CLOCK_LOOP.replace("'", "'\\''") + "' 2>/dev/null")
    return _ssh_peer_measure(
        ["ssh", "-i", "/root/.ssh/cios-board-mirror", "-o", "BatchMode=yes",
         "-o", "ConnectTimeout=8", "-o", "StrictHostKeyChecking=accept-new",
         "ec2-user@10.8.0.2", inner], timeout=40)


def tail_bytes(path: Path, nbytes: int) -> bytes:
    try:
        size = path.stat().st_size
        with path.open("rb") as f:
            if size > nbytes:
                f.seek(size - nbytes)
            return f.read()
    except Exception:
        return b""


def forensics_jsonl(path: Path, now: float, nbytes=8 * 1024 * 1024):
    """Future-dated + out-of-order scan over ts-bearing JSONL."""
    res = {"file": str(path), "lines": 0, "future": 0, "regressions": 0,
           "max_regression_s": 0, "first_ts": None, "last_ts": None}
    raw = tail_bytes(path, nbytes)
    if not raw:
        return res, []
    stamps = []
    for line in raw.decode(errors="replace").splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            ts = json.loads(line).get("ts")
            if isinstance(ts, (int, float)):
                stamps.append(float(ts))
            elif isinstance(ts, str):
                dt = datetime.fromisoformat(ts)
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                stamps.append(dt.timestamp())
        except Exception:
            continue
    res["lines"] = len(stamps)
    if stamps:
        res["first_ts"] = stamps[0]
        res["last_ts"] = stamps[-1]
        res["future"] = sum(1 for t in stamps if t > now + FUTURE_TOLERANCE_S)
        for a, b in zip(stamps, stamps[1:]):
            if a - b > 60:
                res["regressions"] += 1
                res["max_regression_s"] = max(res["max_regression_s"], int(a - b))
    return res, stamps


def forensics_authlog(path: Path, now: float, nbytes=4 * 1024 * 1024):
    res = {"file": str(path), "lines": 0, "future": 0, "backward_jumps": 0,
           "max_backward_s": 0}
    raw = tail_bytes(path, nbytes)
    if not raw:
        return res
    prev = None
    for line in raw.decode(errors="replace").splitlines():
        tok = line.split(" ", 1)[0] if line else ""
        try:
            dt = datetime.fromisoformat(tok)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            ts = dt.timestamp()
        except Exception:
            continue
        res["lines"] += 1
        if ts > now + FUTURE_TOLERANCE_S:
            res["future"] += 1
        if prev is not None and prev - ts > 300:
            res["backward_jumps"] += 1
            res["max_backward_s"] = max(res["max_backward_s"], int(prev - ts))
        prev = ts
    return res


def temporal_intel(stamps, now):
    week = [t for t in stamps if now - 7 * 86400 <= t <= now + FUTURE_TOLERANCE_S]
    hist = [0] * 24
    for t in week:
        hist[datetime.fromtimestamp(t, tz=timezone.utc).hour] += 1
    total = sum(hist)
    peak = max(range(24), key=lambda h: hist[h]) if total else None
    night = sum(hist[0:6])
    return {"window_days": 7, "alerts_in_window": total,
            "hour_histogram_utc": hist, "peak_hour_utc": peak,
            "night_share_00_06_utc": round(night / total, 3) if total else None,
            "store_first_ts": min(stamps) if stamps else None,
            "store_last_ts": max(stamps) if stamps else None,
            "store_span_s": int(max(stamps) - min(stamps)) if stamps else None}


def boot_id():
    try:
        return Path("/proc/sys/kernel/random/boot_id").read_text().strip()
    except Exception:
        return "unknown"


def local_sync():
    out, rc = sh(["timedatectl", "show", "-p", "NTPSynchronized", "--value"], timeout=5)
    sync = 1 if out.strip() == "yes" else 0
    rtc_delta = None
    out2, rc2 = sh(["hwclock", "--show"], timeout=5)
    if rc2 == 0 and out2:
        try:
            rtc = datetime.fromisoformat(out2.strip()).replace(tzinfo=timezone.utc).timestamp()
            rtc_delta = round(rtc - time.time(), 3)
        except Exception:
            pass
    return sync, rtc_delta


def us(x):
    return SENTINEL if x is None else int(round(x * 1_000_000))


def seal_verdict(facts: dict):
    """Run the Seal verdict program; fall back to mirrored logic on failure."""
    lines = [f"{k}={v}" for k, v in facts.items()]
    FACTS.write_text("\n".join(lines) + "\n")
    try:
        r = subprocess.run(["python3", SEALC, "run", str(BASE / "time_verdict.seal")],
                           capture_output=True, text=True, timeout=60, cwd=str(BASE))
        for line in r.stdout.splitlines():
            line = line.strip()
            if line.startswith("{") and '"timecore/v1"' in line:
                v = json.loads(line)
                v["seal_ok"] = True
                return v
        raise RuntimeError(f"no verdict line rc={r.returncode} err={r.stderr[:200]}")
    except Exception as e:
        return fallback_verdict(facts, str(e)[:200])


def fallback_verdict(f, err):
    med, spread, step = f["ntp_median_us"], f["ntp_spread_us"], f["step_us"]
    drift, peer = f["drift_ppm_x100"], f["peer_max_us"]
    fut, reg, sync = f["future_count"], f["max_regress_s"], f["sync_ok"]
    verdict, pen = "nominal", 0
    if fut > 0 or reg > 3600:
        verdict, pen = "tamper-signal", pen + 60
    elif abs(step) > 250000:
        verdict, pen = "step", pen + 40
    elif spread > 300000:
        verdict, pen = "source-disagreement", pen + 25
    elif abs(med) > 500000:
        verdict, pen = "offset-alert", pen + 20
    elif peer != SENTINEL and peer > 1000000:
        verdict, pen = "peer-skew", pen + 15
    elif abs(drift) > 10000:
        verdict, pen = "drift", pen + 10
    elif sync == 0:
        verdict, pen = "unsynchronized", pen + 15
    return {"schema": "timecore/v1", "verdict": verdict,
            "readiness": max(0, 100 - pen), "seal_ok": False, "seal_error": err}


def tg_alert(text, dedupe, force=False):
    if os.environ.get("TIMECORE_NO_TG") == "1":
        return 0
    cmd = [TG, "--kind", "alert", "--dedupe", dedupe]
    if force:
        cmd.append("--force")
    cmd.append(text[:3900])
    out, rc = sh(cmd, timeout=30)
    return rc


def main():
    now = time.time()
    mono = time.monotonic()
    bid = boot_id()

    ntp = {}
    for h in NTP_SOURCES:
        r = sntp_offset(h)
        if r:
            ntp[h] = {"offset_s": round(r[0], 6), "rtt_s": round(r[1], 6), "stratum": r[2]}
    offsets = [v["offset_s"] for v in ntp.values()]
    median_off = statistics.median(offsets) if offsets else None
    spread = (max(offsets) - min(offsets)) if len(offsets) >= 2 else None

    https_trace = https_trace_offset()
    https_date = https_date_offset()
    peer_ec2, peer_ec2_rtt = peer_offset_ec2()
    peer_kam, peer_kam_rtt = peer_offset_kamatera()
    sync_ok, rtc_delta = local_sync()

    prev = {}
    try:
        prev = json.loads(STATE.read_text())
    except Exception:
        pass
    step_s = None
    drift_ppm = None
    if prev.get("boot_id") == bid and "monotonic" in prev and "ts" in prev:
        step_s = (now - prev["ts"]) - (mono - prev["monotonic"])
        dt = now - prev["ts"]
        if (abs(step_s) <= STEP_THRESHOLD_S and dt >= 60
                and median_off is not None and prev.get("ntp_median_offset_s") is not None):
            drift_ppm = (median_off - prev["ntp_median_offset_s"]) / dt * 1e6

    alerts_f, stamps = forensics_jsonl(ALERTS_FILE, now)
    auth_f = forensics_authlog(AUTH_LOG, now)
    ban_f, _ = forensics_jsonl(BANHITS, now, nbytes=2 * 1024 * 1024)
    future_count = alerts_f["future"] + auth_f["future"] + ban_f["future"]
    max_regress = max(alerts_f["max_regression_s"], auth_f["max_backward_s"],
                      ban_f["max_regression_s"])
    intel = temporal_intel(stamps, now)

    peer_vals = [abs(p) for p in (peer_ec2, peer_kam) if p is not None]
    peer_max = max(peer_vals) if peer_vals else None

    facts = {
        "ntp_median_us": us(median_off),
        "ntp_spread_us": us(spread),
        "step_us": us(step_s) if step_s is not None else 0,
        "drift_ppm_x100": int(round(drift_ppm * 100)) if drift_ppm is not None else 0,
        "peer_max_us": us(peer_max),
        "future_count": future_count,
        "max_regress_s": int(max_regress),
        "sync_ok": sync_ok,
        "sources_ok": len(offsets),
    }
    verdict = seal_verdict(facts)

    state = {
        "schema": "timecore/v1",
        "ts": now,
        "iso": datetime.fromtimestamp(now, tz=timezone.utc).isoformat(),
        "boot_id": bid,
        "monotonic": mono,
        "ntp_sources": ntp,
        "ntp_median_offset_s": median_off,
        "ntp_spread_s": spread,
        "https_trace_offset_s": https_trace,
        "https_date_offset_s": https_date,
        "peer_ec2_offset_s": peer_ec2,
        "peer_ec2_rtt_s": peer_ec2_rtt,
        "peer_kamatera_offset_s": peer_kam,
        "peer_kamatera_rtt_s": peer_kam_rtt,
        "sync_ok": bool(sync_ok),
        "rtc_delta_s": rtc_delta,
        "step_s": step_s,
        "drift_ppm": drift_ppm,
        "forensics": {"detect_alerts": alerts_f, "auth_log": auth_f, "ban_hits": ban_f},
        "temporal_intel": intel,
        "verdict": verdict,
    }
    STATE.write_text(json.dumps(state, indent=1))
    try:
        if HISTORY.exists() and HISTORY.stat().st_size > 2 * 1024 * 1024:
            HISTORY.write_text("")
        with HISTORY.open("a") as f:
            f.write(json.dumps({k: state[k] for k in
                                ("ts", "ntp_median_offset_s", "ntp_spread_s", "step_s",
                                 "drift_ppm", "peer_ec2_offset_s", "peer_kamatera_offset_s")}) + "\n")
    except Exception:
        pass

    # Recon playbook (response procedure) — regenerated every run.
    recon_lines = [
        "# generated by timecore.py — do not edit",
        f'let VERDICT = "{verdict["verdict"]}"',
        f'let READINESS = {verdict["readiness"]}',
        f'let OFFSET_MS = {int(round((median_off or 0) * 1000))}',
        f'let STEP_MS = {int(round((step_s or 0) * 1000))}',
        f'let FUTURE_COUNT = {future_count}',
        f'let PEER_MAX_MS = {int(round((peer_max or 0) * 1000))}',
        f'let SYNC_OK = {sync_ok}',
        f'let SOURCES_OK = {len(offsets)}',
        f'let DRIFT_PPM_X100 = {facts["drift_ppm_x100"]}',
    ]
    RECON_DATA.write_text("\n".join(recon_lines) + "\n")
    playbook_actions = []
    try:
        r = subprocess.run(["python3", RECON, "run", str(BASE / "clock_step_response.recon")],
                           capture_output=True, text=True, timeout=60, cwd=str(BASE))
        PLAYBOOK_OUT.write_text(r.stdout)
        playbook_actions = [ln for ln in r.stdout.splitlines() if ln.startswith("ACTION")][:6]
    except Exception as e:
        PLAYBOOK_OUT.write_text(f"playbook failed: {e}\n")

    # Alerting (deduped by tg-notify; step/tamper break the rest shield).
    v = verdict["verdict"]
    med_ms = (median_off or 0) * 1000
    if v == "tamper-signal":
        tg_alert(f"[TIME CORE] TAMPER SIGNAL: future-dated telemetry={future_count} "
                 f"max_regression={int(max_regress)}s. Evidence preservation playbook armed. "
                 + " | ".join(playbook_actions[:3]), "timecore-tamper", force=True)
    elif v == "step":
        tg_alert(f"[TIME CORE] CLOCK STEP detected: step={round((step_s or 0)*1000)}ms "
                 f"median_offset={round(med_ms,1)}ms sources={len(offsets)}. "
                 + " | ".join(playbook_actions[:3]), "timecore-step", force=True)
    elif v == "source-disagreement":
        tg_alert(f"[TIME CORE] NTP source disagreement: spread={round((spread or 0)*1000)}ms "
                 f"median_offset={round(med_ms,1)}ms. Holding resync; sources under watch.",
                 "timecore-disagree")
    elif v == "offset-alert":
        tg_alert(f"[TIME CORE] Clock offset {round(med_ms,1)}ms exceeds 500ms threshold "
                 f"(sources={len(offsets)}, sync_ok={bool(sync_ok)}).", "timecore-offset")
    elif v == "peer-skew":
        tg_alert(f"[TIME CORE] Mesh peer clock skew {round((peer_max or 0)*1000)}ms "
                 f"(ec2={peer_ec2}, kamatera={peer_kam}).", "timecore-peer")
    elif v == "drift":
        tg_alert(f"[TIME CORE] Clock drift {round(drift_ppm or 0,1)} ppm exceeds 100 ppm. "
                 f"chrony/NTS evaluation queued (TC2).", "timecore-drift")
    elif v == "unsynchronized":
        tg_alert("[TIME CORE] Local clock reports NOT synchronized (timesyncd). "
                 "Offsets still measured against external sources.", "timecore-unsync")

    print(json.dumps({"verdict": v, "readiness": verdict["readiness"],
                      "median_offset_ms": round(med_ms, 3),
                      "spread_ms": round((spread or 0) * 1000, 3),
                      "step_ms": round((step_s or 0) * 1000, 3),
                      "drift_ppm": drift_ppm, "sources": len(offsets),
                      "seal_ok": verdict.get("seal_ok")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
