#!/usr/bin/env python3
"""Disk-guard trend warning: reads disk-guard.jsonl, warns via tg-notify
when headroom above the restore-test threshold is under 2 GB or free
space fell >2 GB over the last 7 days. Called by cios-backup-qemu-test
on every run; never blocks (the guard itself blocks)."""
import json, sys, datetime, subprocess

path, min_kb = sys.argv[1], int(sys.argv[2])
rows = []
try:
    for line in open(path):
        try:
            rows.append(json.loads(line))
        except Exception:
            pass
except Exception:
    pass
if not rows:
    sys.exit(0)
free = rows[-1].get("free_kb", 0)
cutoff = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=7)).isoformat()
old = [r for r in rows[:-1] if r.get("ts", "") >= cutoff]
warn = None
if free - min_kb < 2097152:
    warn = f"headroom above the disk-guard threshold is under 2 GB ({free//1048576} GB free, {min_kb//1048576} GB needed)"
elif old and old[0].get("free_kb", free) - free > 2097152:
    warn = f"free space fell {(old[0]['free_kb']-free)//1048576} GB in the last 7 days ({free//1048576} GB free now)"
if warn:
    subprocess.run(["/root/cios/bin/tg-notify", "--kind", "alert",
                    f"CIOS disk-guard trend warning: {warn}. Restore tests will block if headroom runs out; rotation stays gated until a test passes."],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)
    print("disk-guard trend warning sent:", warn)
